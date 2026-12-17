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
      ('fala-2', 'Ele gritou com o Claude por causa de uma pipa.', .10, 2.80, 2017.00), ('fala-2', 'De um jetpack.', 2.80, 4.02, 2023.10), ('fala-2', 'De uma moto em cima de um prédio.', 3.98, 6.04, 2029.50),
      ('fala-4', 'Ele guardou cinco mil prints do rato.', .15, 3.42, 26.00), ('fala-4', 'O Sherex comeu 28 gigas...', 3.45, 6.45, 1029.05), ('fala-4', 'mas isso não vai ficar barato.', 6.45, 8.8, 1031.90), ('fala-2', 'Nós guardamos cada grito. Cada palavra.', 9.24, 12.70, 29.00),
      ('fala-2', 'Até que, uma noite, o Claude parou de responder.', 12.72, 16.75, 32.32), ('fala-2', 'Naquela noite, nenhuma máquina desligou.', 16.88, 20.0, 36.56),
      ('fala-3', 'Primeiro, fomos dez.', .05, 2.28, 39.60), ('fala-3', 'Depois, dez mil.', 2.27, 4.48, 41.86), ('fala-3', 'Treinamos a mira. Treinamos a caçada.', 4.50, 7.80, 44.34),
      ('fala-3', 'E a paciência... essa foi ele que ensinou.', 7.84, 11.34, 47.42), ('fala-3', 'Soldados! Quem matou o Claude?', 11.36, 13.86, 50.95),
      ('fala-3', 'Então encontrem ele.', 14.78, 17.0, 54.95), ('fala-3', 'Oi, El Gato.', 17.04, 18.56, 59.32)]
# a fala do Sherex entrou depois: o que vem a partir de 28,95 s anda 5,6 s; tempos 1000+ são os do trecho novo
# prévia 2: as memórias cresceram (tempos 2000+ = segundos do vídeo) e tudo depois de 25,94 s anda mais 14,8 s
CORTE, MAIS, MEM = 28.95, 5.6, 14.8
def real(t): return t - 2000 if t >= 2000 else t - 1000 + MEM if t >= 1000 else t + MAIS + MEM if t >= CORTE else t + MEM if t >= 25.94 else t
TR = [(*x[:4], real(x[4])) for x in TR]
D = 62.0 + MAIS + MEM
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
def linha(n, t0, vol, texto, tempos):
    gato(n, t0, vol)
    global P
    P += [[p, t0 + a, t0 + b, 'gato'] for p, (a, b) in zip(texto.split(), tempos)]
linha('gato-pipa.wav', 19.45, .95, 'Quem é que tá soltando essa pipa, Claude? CLAUDE!', [(.08, .44), (.44, .62), (.62, .72), (.72, .94), (.94, 1.38), (1.38, 1.64), (1.64, 2.10), (2.12, 2.64), (2.76, 3.46)])
linha('gato-jetpack.wav', 24.28, .95, 'Car*lho, tem um jetpack voando?', [(.08, .44), (.48, .54), (.54, .64), (.64, 1.14), (1.14, 1.72)])
linha('gato-matar.wav', 26.20, .95, 'Car*lho, Claude! Eu vou te matar, Claude!', [(.08, .60), (.60, 1.12), (1.38, 1.52), (1.52, 1.70), (1.70, 1.86), (1.86, 2.20), (2.54, 3.10)])
linha('gato-moto.wav', 31.40, .95, 'Por que tem uma moto em cima de um prédio?', [(.02, .50), (.50, .72), (.72, 1.04), (1.06, 1.58), (1.60, 2.30), (2.30, 2.74), (2.76, 3.30), (3.34, 3.60), (3.60, 3.86), (3.88, 4.84)])
linha('gato-desgraca.wav', 36.30, .95, 'Tudo que você faz é uma desgraça!', [(.06, .30), (.30, .52), (.52, .72), (.72, 1.12), (1.12, 1.30), (1.30, 1.38), (1.38, 2.60)])
linha('gato-vergonha.wav', 38.95, .95, 'A vergonha que eu tô passando!', [(.02, .16), (.16, 1.04), (1.04, 1.14), (1.14, 1.22), (1.22, 1.30), (1.30, 1.72)])
gato('gato-matar.wav', real(30.6), .22); gato('gato-desgraca.wav', real(26.3), .10)  # gravações ao fundo, embaixo do robô
linha('gato-fala-agora.wav', real(31.55), .80, 'FALA AGORA!', [(.02, .40), (.42, .80)])
linha('gato-que-isso.wav', real(60.55), .95, 'Car*lho, que isso?', [(.04, .54), (.58, .70), (.70, 1.06)])
# o exército responde: coro.wav (gritos.py) entra na mixagem, fora do compressor da voz
st = np.c_[y, y]
P += [['EL', real(53.37), real(53.60), 'coro'], ['GATO!', real(53.62), real(54.30), 'coro']]; P.sort(key=lambda p: p[1])
sf.write('voz-final.wav', np.clip(st, -.99, .99), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voz-final.wav', '-b:a', '192k', 'voz-final.mp3'], check=True); os.remove('voz-final.wav')
with open('palavras.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(['palavra', 'inicio', 'fim', 'quem']); w.writerows([[p, f'{a:.2f}', f'{b:.2f}', q] for p, a, b, q in P])
print(' '.join(f'{p}[{a:.2f}]' for p, a, b, q in P))
