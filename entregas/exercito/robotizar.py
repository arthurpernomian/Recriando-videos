"""Voz de robô: pausas curtas, ritmo firme, tom quase reto e timbre de metal.
Uso: python -I robotizar.py ENTRADA.mp3 SAIDA.wav [--tom 84] [--ritmo 1.0] [--libs PASTA_DO_PARSELMOUTH]"""
import argparse
import sys

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

p = argparse.ArgumentParser()
p.add_argument('entrada'); p.add_argument('saida')
p.add_argument('--tom', type=float, default=84); p.add_argument('--ritmo', type=float, default=1.0)
p.add_argument('--pausa', type=float, default=.20); p.add_argument('--libs')
A = p.parse_args()
if A.libs:
    sys.path.insert(0, A.libs)
import parselmouth  # noqa: E402
from parselmouth.praat import call  # noqa: E402

SR = 44100
a, _ = librosa.load(A.entrada, sr=SR, mono=True)
# 1. corta respiração e encurta as pausas
partes = librosa.effects.split(a, top_db=34, frame_length=2048, hop_length=256)
out = []
for i, (x, y) in enumerate(partes):
    t = a[max(0, x - 400):y + 900].copy()
    n = min(300, len(t) // 4); t[:n] *= np.linspace(0, 1, n); t[-n:] *= np.linspace(1, 0, n)
    if i:
        out.append(np.zeros(int(min((x - partes[i - 1][1]) / SR, A.pausa) * SR)))
    out.append(t)
a = np.concatenate(out)
# 2. tom quase reto (sobra 25% da melodia) no grave pedido, e o ritmo
s = parselmouth.Sound(a.astype(float), SR)
m = call(s, 'To Manipulation', .01, 45, 300)
tier = call(m, 'Extract pitch tier')
med = call(s.to_pitch(None, 45, 300), 'Get quantile', 0, 0, .5, 'Hertz')
call(tier, 'Formula', f'{A.tom} * (self / {med}) ^ 0.25')
call([tier, m], 'Replace pitch tier')
d = call('Create DurationTier', 'd', 0, s.duration); call(d, 'Add point', 0, 1 / A.ritmo); call([d, m], 'Replace duration tier')
v = call(m, 'Get resynthesis (overlap-add)').values[0]
# 3. timbre: corpo uma oitava abaixo, metal (ecos de milésimos) e um zumbido que segue a voz
call(tier, 'Formula', 'self / 2'); call([tier, m], 'Replace pitch tier')
baixo = call(m, 'Get resynthesis (overlap-add)').values[0]
n = min(len(v), len(baixo)); v, baixo = v[:n], baixo[:n]
t = np.arange(n) / SR
alto = sosfilt(butter(2, 500, 'high', fs=SR, output='sos'), v)
metal = np.zeros(n)
for ms, g in ((2.9, .7), (4.7, -.55), (7.3, .45), (11.9, -.3)):
    k = int(ms / 1000 * SR); metal[k:] += g * alto[:-k]
anel = alto * np.sign(np.sin(2 * np.pi * A.tom * t)) * .5
r = v + .55 * baixo + .42 * metal + .30 * anel
r = np.tanh(2.2 * r / np.abs(r).max()) / np.tanh(2.2)
r = sosfilt(butter(2, 45, 'high', fs=SR, output='sos'), r)
r = r - .35 * sosfilt(butter(2, 7500, 'high', fs=SR, output='sos'), r)
sf.write(A.saida, .89 * r / np.abs(r).max(), SR)
