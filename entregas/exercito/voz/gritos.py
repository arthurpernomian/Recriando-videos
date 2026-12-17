"""Recorta os gritos originais do El Gato (voz já separada pelo Demucs) e monta o coro robótico do exército.
python -X utf8 -I gritos.py PASTA_HTDEMUCS PASTA_RECURSOS_EXERCITO"""
import os, subprocess, sys
import librosa, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; DEM, REC = sys.argv[1:3]; AQ = os.path.dirname(os.path.abspath(__file__))
BASH = r'C:\Program Files\Git\bin\bash.exe'
# nome: (vídeo, [(de, até)...], velocidade)
G = {'pipa': (4, [(13.30, 15.98), (17.10, 17.98)], 1), 'jetpack': (3, [(7.14, 8.95)], 1), 'matar': (3, [(11.70, 14.92)], 1),
     'moto': (4, [(18.40, 19.60), (20.05, 20.68), (20.84, 22.17), (22.31, 23.29), (23.70, 24.06), (25.08, 26.18)], 1.15),
     'desgraca': (2, [(78.20, 80.92)], 1), 'vergonha': (3, [(21.84, 23.66)], 1), 'fala-agora': (1, [(2.68, 3.60)], 1), 'que-isso': (3, [(3.60, 4.78)], 1)}
for n, (v, cs, vel) in G.items():
    a, _ = librosa.load(f'{DEM}/o{v}/vocals.wav', sr=SR); out = []
    for x, y in cs:
        t = a[int(x * SR):int(y * SR)].copy(); k = 400
        t[:k] *= np.linspace(0, 1, k); t[-k:] *= np.linspace(1, 0, k); out.append(t)
    y = np.concatenate(out); y = librosa.effects.time_stretch(y, rate=vel) if vel != 1 else y
    sf.write('t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 't.wav', '-af', 'highpass=f=95,loudnorm=I=-14:TP=-1.5', '-ar', str(SR), f'{REC}/gato-{n}.wav'], check=True)
    print(n, round(len(y) / SR, 2), 's')
# coro: "EL GATO!" curto e junto, como a tropa respondendo ao superior
GA = [.488, .520, .760, .721, .560, .480]   # segundo em que começa o "GA" em cada gravação
EL = [.168, .240, .480, .401, .160, .240]
r = np.random.default_rng(5); n = int(1.15 * SR); C = np.zeros((int(3.0 * SR), 2)); LID = np.zeros(int(3.0 * SR))
for i in range(6):
    subprocess.run([BASH, os.path.join(AQ, '..', 'voz-robo.sh').replace('\\', '/'), f'{AQ}/coro-{i + 1}.mp3'.replace('\\', '/'), 't.mp3'], check=True)
    a, _ = librosa.load('t.mp3', sr=SR); e, g = EL[i] / 1.12, GA[i] / 1.12
    el, ga = a[int((e - .02) * SR):int((g - .01) * SR)], a[int((g - .01) * SR):]
    el = librosa.effects.time_stretch(el, rate=max(.6, len(el) / SR / .25))[:int(.25 * SR)]
    ga = librosa.effects.time_stretch(ga, rate=len(ga) / SR / .66)[:int(.66 * SR)]; ga[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))
    x = np.concatenate([np.pad(el, (0, int(.25 * SR) - len(el))), ga]); x /= np.sqrt((x ** 2).mean()) + 1e-9
    if i in (0, 1, 4): LID[:len(x)] += x
    for s in (-4, -2, 0, 1.5):
        y = librosa.effects.pitch_shift(x, sr=SR, n_steps=s + float(r.uniform(-.4, .4))); d = int(abs(r.normal(0, .009)) * SR); p = float(r.uniform(.05, .95))
        C[d:d + len(y), 0] += y * np.sqrt(p); C[d:d + len(y), 1] += y * np.sqrt(1 - p)
C /= np.abs(C).max(); LID /= np.abs(LID).max(); LID = LID + .5 * sosfilt(butter(2, (1500, 4800), 'band', fs=SR, output='sos'), LID)
m = C * .75 + (LID / np.abs(LID).max())[:, None] * .75; seco = np.tanh(2.6 * m / np.abs(m).max())
for dt, g in ((.19, .22), (.37, .11)):   # bate na parede do pátio e volta
    k = int(dt * SR); m2 = np.zeros_like(seco); m2[k:] = seco[:-k][:, ::-1]; seco = seco + g * sosfilt(butter(2, 2600, fs=SR, output='sos'), m2, axis=0)
L = int(1.3 * SR); ir = r.normal(0, 1, (L, 2)) * np.exp(-np.arange(L) / SR / .28)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
rv = np.c_[fftconvolve(seco[:, 0], ir[:, 0]), fftconvolve(seco[:, 1], ir[:, 1])][:len(seco)]
y = seco + .16 * rv; sf.write(f'{REC}/coro.wav', .97 * y / np.abs(y).max(), SR)
for f in ('t.wav', 't.mp3'): os.remove(f)
