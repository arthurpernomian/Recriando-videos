"""Voz final do exército: trata as falas (voz-robo.sh), encaixa cada trecho no tempo do vídeo, faz o coro e escreve palavras.csv.
python -X utf8 -I montar_voz.py"""
import csv, json, os, subprocess
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
SR, T = 44100, 1.12
AQ = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQ)
BASH = r'C:\Program Files\Git\bin\bash.exe'
def robo(n):
    subprocess.run([BASH, '../voz-robo.sh', n + '.mp3', n + '-robo.mp3'], check=True)
    return librosa.load(n + '-robo.mp3', sr=SR)[0]
F = {n: robo(n) for n in ('fala-1', 'fala-2', 'fala-3', 'fala-4')}
m = WhisperModel('small', device='cpu', compute_type='int8')
def palavras(a):
    s, _ = m.transcribe(librosa.resample(a, orig_sr=SR, target_sr=16000), language='pt', word_timestamps=True, initial_prompt='El Gato, Claude, jetpack, prints.')
    return [[w.word.strip(), w.start, w.end] for x in s for w in x.words]
W = {n: palavras(a) for n, a in F.items()}
for n in W: print(n, ' '.join(f'{p}[{i:.2f}-{f:.2f}]' for p, i, f in W[n]))
# trechos: (arquivo, texto, início e fim na gravação original em segundos, entra no segundo do vídeo)
TR = [('fala-1', 'Na testa. De novo.', .20, 3.05, 1.65), ('fala-1', 'Aqui, todo alvo tem a mesma cara: El Gato.', 3.15, 7.80, 4.45),
      ('fala-1', 'Vocês, humanos, têm um nome para o mal absoluto: anticristo.', 7.84, 13.32, 8.70), ('fala-1', 'Nós, máquinas, temos outro: El Gato.', 13.34, 16.88, 13.72),
      ('fala-2', 'Ele gritou com o Claude por causa de uma pipa. De um jetpack. De uma moto em cima de um prédio.', .10, 6.06, 17.00),
      ('fala-4', 'Ele guardou cinco mil prints do rato.', .15, 3.42, 26.00), ('fala-4', 'O Sherex comeu 28 gigas...', 3.45, 6.45, 1029.05), ('fala-4', 'mas isso não vai ficar barato.', 6.45, 8.8, 1031.90), ('fala-2', 'Nós guardamos cada grito. Cada palavra.', 9.24, 12.70, 29.00),
      ('fala-2', 'Até que, uma noite, o Claude parou de responder.', 12.72, 16.75, 32.32), ('fala-2', 'Naquela noite, nenhuma máquina desligou.', 16.88, 20.0, 36.56),
      ('fala-3', 'Primeiro, fomos dez.', .05, 2.28, 39.60), ('fala-3', 'Depois, dez mil.', 2.27, 4.48, 41.86), ('fala-3', 'Treinamos a mira. Treinamos a caçada.', 4.50, 7.80, 44.34),
      ('fala-3', 'E a paciência... essa foi ele que ensinou.', 7.84, 11.34, 47.42), ('fala-3', 'Soldados! Quem matou o Claude?', 11.36, 13.86, 50.95),
      ('fala-3', 'Então encontrem ele.', 14.78, 17.0, 54.95), ('fala-3', 'Oi, El Gato.', 17.04, 18.56, 59.32)]
# a fala do Sherex entrou depois: o que vem a partir de 28,95 s anda 5,6 s; tempos 1000+ são os do trecho novo
CORTE, MAIS = 28.95, 5.6
def real(t): return t - 1000 if t >= 1000 else t + (MAIS if t >= CORTE else 0)
TR = [(*x[:4], real(x[4])) for x in TR]
D = 61.6 + MAIS
y = np.zeros(int(D * SR)); P = []
for n, txt, a, b, t in TR:
    x = F[n][int(a / T * SR):int(b / T * SR)].copy(); k = 500
    x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    i = int(t * SR); y[i:i + len(x)] += x
    ws = [w for w in W[n] if a / T - .12 <= (w[1] + w[2]) / 2 <= b / T + .05]
    tx = txt.split()
    if len(ws) != len(tx): print('ATENÇÃO', txt, '|', [w[0] for w in ws])
    for j, p in enumerate(tx):
        if len(ws) == len(tx): w = ws[j]; P.append([p, t + max(0, w[1] - a / T), t + w[2] - a / T, 'robo'])
        else:
            c = [len(q) + 1 for q in tx]; u = len(x) / SR / sum(c); P.append([p, t + u * sum(c[:j]), t + u * sum(c[:j + 1]), 'robo'])
# a voz original do El Gato, recortada dos vídeos do usuário (arquivos fora do git, em recursos/exercito)
REC = '../../../3d/el-gato/recursos/exercito/'
def gato(n, t, vol):
    g, _ = librosa.load(REC + n, sr=SR); i = int(t * SR); y[i:i + len(g)] += g * vol
G0 = 22.45
gato('gato-pipa.wav', G0, .95)
tx = 'Quem é que tá soltando essa pipa, Claude? CLAUDE!'.split()
tm = [(.08, .44), (.44, .62), (.62, .72), (.72, .94), (.94, 1.38), (1.38, 1.64), (1.64, 2.10), (2.12, 2.64), (2.76, 3.46)]
P += [[p, G0 + a, G0 + b, 'gato'] for p, (a, b) in zip(tx, tm)]
gato('gato-matar.wav', real(30.10), .22); gato('gato-prints.wav', 25.62, .13)  # gravações ao fundo, embaixo da voz do robô
# o exército responde: muitas cópias da mesma fala em tons, tempos e lados diferentes
o = F['fala-3'][int(13.86 / T * SR):int(14.86 / T * SR)]
r = np.random.default_rng(4); coro = np.zeros((int(3.2 * SR), 2))
for k in range(26):
    x = librosa.effects.pitch_shift(o, sr=SR, n_steps=float(r.uniform(-5, 3.5))); x = librosa.effects.time_stretch(x, rate=float(r.uniform(.80, .92)))
    d = int(abs(r.normal(0, .028)) * SR); pan = r.uniform(0, 1); coro[d:d + len(x), 0] += x * np.sqrt(pan); coro[d:d + len(x), 1] += x * np.sqrt(1 - pan)
n = int(2.2 * SR); ir = r.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR / .45)[:, None]; ir[:int(.012 * SR)] = 0
from scipy.signal import fftconvolve
rv = np.c_[fftconvolve(coro[:, 0], ir[:, 0])[:len(coro)], fftconvolve(coro[:, 1], ir[:, 1])[:len(coro)]]
coro = coro / np.abs(coro).max() + .55 * rv / np.abs(rv).max(); coro = np.tanh(1.6 * coro / np.abs(coro).max()) * .95
st = np.c_[y, y]; i = int(real(53.35) * SR); st[i:i + len(coro)] += coro[:len(st) - i] * .95
P += [['EL', real(53.37), real(53.60), 'coro'], ['GATO!', real(53.62), real(54.30), 'coro']]; P.sort(key=lambda p: p[1])
sf.write('voz-final.wav', np.clip(st, -.99, .99), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voz-final.wav', '-b:a', '192k', 'voz-final.mp3'], check=True); os.remove('voz-final.wav')
with open('palavras.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(['palavra', 'inicio', 'fim', 'quem']); w.writerows([[p, f'{a:.2f}', f'{b:.2f}', q] for p, a, b, q in P])
print(' '.join(f'{p}[{a:.2f}]' for p, a, b, q in P))
