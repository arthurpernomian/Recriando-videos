"""Áudio de uma referência em faixas, no mesmo eixo dos quadros (Bíblia, Estudo A item 8 e Estudo B).

1. Separa voz, bateria, baixo e "resto" (música e efeitos) com o Demucs (htdemucs, na placa de vídeo).
2. Mede o volume de cada faixa em dB a cada quadro do vídeo (mesma taxa do levantamento visual).
3. Lista os eventos (ataques) da faixa sem voz: efeitos e batidas, com o quadro de início.
4. Estima o andamento (BPM) e a grade de batidas da música, em quadros.
5. Transcreve a voz com o tempo de cada palavra (faster-whisper large-v3-turbo).

Uso:  python audio_faixas.py VIDEO.mp4 PASTA_SAIDA [--idioma en] [--sem-voz]
Saída na pasta: faixas/*.wav (fora do git), volume_por_quadro.csv, eventos.csv, batidas.csv, palavras.csv, resumo.txt
"""
import argparse
import csv
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf


def qps_do_video(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                          '-of', 'json', video], capture_output=True, text=True, encoding='utf-8').stdout
    n, d = json.loads(out)['streams'][0]['r_frame_rate'].split('/')
    return float(n) / float(d)


def separar(video, pasta):
    wav = os.path.join(pasta, 'mix.wav')
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-vn', '-ac', '2', '-ar', '44100', wav], check=True)
    faixas = os.path.join(pasta, 'faixas')
    alvo = os.path.join(faixas, 'htdemucs', 'mix')
    if not os.path.exists(os.path.join(alvo, 'vocals.wav')):
        subprocess.run([sys.executable, '-m', 'demucs', '-n', 'htdemucs', '-d', 'cuda', '-o', faixas, wav], check=True)
    return wav, {k: os.path.join(alvo, f'{k}.wav') for k in ('vocals', 'drums', 'bass', 'other')}


def mono(arq):
    x, sr = sf.read(arq, always_2d=True)
    return x.mean(axis=1), sr


def db_por_quadro(x, sr, qps):
    passo = sr / qps
    n = int(len(x) / passo)
    out = np.empty(n)
    for i in range(n):
        s = x[int(i * passo):int((i + 1) * passo)]
        out[i] = 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('pasta')
    p.add_argument('--idioma', default=None)
    p.add_argument('--sem-voz', action='store_true', help='pula a transcrição')
    p.add_argument('--manter-wav', action='store_true', help='não apaga as faixas separadas no fim')
    a = p.parse_args()
    os.makedirs(a.pasta, exist_ok=True)
    qps = qps_do_video(a.video)
    wav, faixas = separar(a.video, a.pasta)
    sinais = {'mix': mono(wav)}
    for k, arq in faixas.items():
        sinais[k] = mono(arq)
    sr = sinais['mix'][1]
    musica = sinais['drums'][0] + sinais['bass'][0] + sinais['other'][0]
    sinais['sem_voz'] = (musica, sr)
    dbs = {k: db_por_quadro(x, sr, qps) for k, (x, sr) in sinais.items()}
    n = min(len(v) for v in dbs.values())
    with open(os.path.join(a.pasta, 'volume_por_quadro.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        ordem = ['mix', 'vocals', 'drums', 'bass', 'other', 'sem_voz']
        w.writerow(['quadro', 't'] + [f'db_{k}' for k in ordem])
        for i in range(n):
            w.writerow([i + 1, round(i / qps, 4)] + [round(float(dbs[k][i]), 2) for k in ordem])
    import librosa
    y = librosa.resample(musica.astype(np.float32), orig_sr=sr, target_sr=22050)
    on = librosa.onset.onset_detect(y=y, sr=22050, units='time', backtrack=True)
    forca = librosa.onset.onset_strength(y=y, sr=22050)
    tempos = librosa.times_like(forca, sr=22050)
    with open(os.path.join(a.pasta, 'eventos.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['quadro', 't', 'forca', 'db_sem_voz', 'db_voz'])
        for t in on:
            q = int(t * qps)
            f = float(forca[min(len(forca) - 1, np.searchsorted(tempos, t))])
            w.writerow([q + 1, round(float(t), 3), round(f, 2), round(float(dbs['sem_voz'][min(q, n - 1)]), 1),
                        round(float(dbs['vocals'][min(q, n - 1)]), 1)])
    bpm, bat = librosa.beat.beat_track(y=y, sr=22050, units='time')
    bpm = float(np.atleast_1d(bpm)[0])
    with open(os.path.join(a.pasta, 'batidas.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['quadro', 't'])
        for t in bat:
            w.writerow([int(t * qps) + 1, round(float(t), 3)])
    palavras = 0
    if not a.sem_voz:
        import torch  # as DLLs da CUDA 12 (cublas, cudnn) que o faster-whisper procura vêm com o PyTorch
        os.environ['PATH'] = os.path.join(os.path.dirname(torch.__file__), 'lib') + os.pathsep + os.environ['PATH']
        from faster_whisper import WhisperModel
        modelo = WhisperModel('large-v3-turbo', device='cuda', compute_type='float16')
        voz16 = librosa.resample(sinais['vocals'][0].astype(np.float32), orig_sr=sr, target_sr=16000)
        segs, info = modelo.transcribe(voz16, language=a.idioma, word_timestamps=True, vad_filter=True)
        with open(os.path.join(a.pasta, 'palavras.csv'), 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh)
            w.writerow(['q_ini', 'q_fim', 't_ini', 't_fim', 'palavra', 'confianca'])
            for s in segs:
                for p_ in s.words or []:
                    w.writerow([int(p_.start * qps) + 1, int(p_.end * qps) + 1, round(p_.start, 3), round(p_.end, 3),
                                p_.word.strip(), round(p_.probability, 3)])
                    palavras += 1
    dur = len(sinais['mix'][0]) / sr

    def med(k):
        v = dbs[k][dbs[k] > -60]
        return round(float(np.median(v)), 1) if len(v) else None
    resumo = {'duracao_s': round(dur, 2), 'qps': qps, 'bpm': round(bpm, 1), 'eventos': len(on),
              'eventos_por_min': round(len(on) / dur * 60, 1), 'palavras': palavras,
              'palavras_por_min': round(palavras / dur * 60, 1) if palavras else None,
              'db_mediano': {k: med(k) for k in ('mix', 'vocals', 'sem_voz', 'drums', 'bass', 'other')},
              'voz_menos_musica_db': (round(med('vocals') - med('sem_voz'), 1) if med('vocals') and med('sem_voz') else None)}
    loud = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', wav, '-af', 'ebur128', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    for linha in loud.splitlines()[::-1]:
        if linha.strip().startswith('I:'):
            resumo['lufs_integrado'] = float(linha.split()[1])
            break
    with open(os.path.join(a.pasta, 'resumo.json'), 'w', encoding='utf-8') as fh:
        json.dump(resumo, fh, ensure_ascii=False, indent=1)
    print(json.dumps(resumo, ensure_ascii=False))
    if not a.manter_wav:  # o usuário não quer encher o disco: ficam só as tabelas (15/12/2026)
        import shutil
        shutil.rmtree(os.path.join(a.pasta, 'faixas'), ignore_errors=True)
        os.remove(wav)


if __name__ == '__main__':
    main()
