"""Folha de quadros: tira quadros de um vídeo (lido direto do Drive, sem copiar) e junta numa imagem só.

Uso:
  python folha_quadros.py VIDEO SAIDA.jpg --tempos 1.5 3.2 8 [--largura 270] [--colunas 6] [--recorte x,y,l,a]
  python folha_quadros.py VIDEO SAIDA.jpg --planos PLANOS.csv [--por-plano 3]   (início, meio e fim de cada plano)

O recorte usa frações do quadro (0 a 1), por exemplo 0.25,0.2,0.5,0.5 para o centro.
Cada quadro leva o número e o tempo escritos embaixo. Só a folha fica no disco.
"""
import argparse
import csv
import subprocess

import cv2
import numpy as np


def quadro(video, t, largura, recorte=None):
    vf = []
    if recorte:
        x, y, l, a = recorte
        vf.append(f'crop=iw*{l}:ih*{a}:iw*{x}:ih*{y}')
    vf.append(f'scale={largura}:-2:flags=area')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1',
                        '-vf', ','.join(vf), '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    if not r.stdout:
        return None
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def folha(video, saida, tempos, largura=270, colunas=6, recorte=None, rotulos=None):
    imgs = []
    for k, t in enumerate(tempos):
        im = quadro(video, t, largura, recorte)
        if im is None:
            continue
        faixa = np.full((22, im.shape[1], 3), 255, np.uint8)
        txt = rotulos[k] if rotulos else f'{t:.2f}s'
        cv2.putText(faixa, txt, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
        imgs.append(np.vstack([im, faixa]))
    if not imgs:
        raise SystemExit('nenhum quadro lido')
    h = max(i.shape[0] for i in imgs)
    w = max(i.shape[1] for i in imgs)
    imgs = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, w - i.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
            for i in imgs]
    while len(imgs) % colunas:
        imgs.append(np.full_like(imgs[0], 255))
    linhas = [np.hstack(imgs[i:i + colunas]) for i in range(0, len(imgs), colunas)]
    ok, buf = cv2.imencode('.jpg', np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 85])
    open(saida, 'wb').write(buf.tobytes())
    print(f'{len(tempos)} quadros -> {saida}')


def tempos_dos_planos(planos, por_plano):
    ts, rot = [], []
    with open(planos, encoding='utf-8') as f:
        for k, p in enumerate(csv.DictReader(f), 1):
            ini = float(p['t_ini'])
            fim = ini + float(p['dur'])
            for j in range(por_plano):
                t = ini + (fim - ini) * (j + 0.5) / por_plano
                ts.append(t)
                rot.append(f'p{k} {t:.2f}s')
    return ts, rot


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('saida')
    p.add_argument('--tempos', type=float, nargs='*')
    p.add_argument('--planos')
    p.add_argument('--por-plano', type=int, default=1)
    p.add_argument('--largura', type=int, default=270)
    p.add_argument('--colunas', type=int, default=6)
    p.add_argument('--recorte')
    a = p.parse_args()
    rec = tuple(float(v) for v in a.recorte.split(',')) if a.recorte else None
    if a.planos:
        ts, rot = tempos_dos_planos(a.planos, a.por_plano)
    else:
        ts, rot = a.tempos, None
    folha(a.video, a.saida, ts, a.largura, a.colunas, rec, rot)
