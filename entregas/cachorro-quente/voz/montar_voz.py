"""Voz final: tomada 2 (Jarnathan) 8% mais rápida, com 3 pausas para as ações: a mordida, o grito do Marcão e o engolir. Escreve palavras.csv.
python montar_voz.py"""
import csv
import subprocess

import librosa
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

SR, TEMPO = 44100, 1.08
a, _ = librosa.load('tomada-2.mp3', sr=SR)
# (onde corta, silêncio que entra): meio dos respiros da gravação
PAUSAS = [(11.25, .30), (17.55, 1.25), (24.54, .45), (48.28, .15)]
m = WhisperModel('large-v3-turbo', device='cuda', compute_type='int8_float16')
s, _ = m.transcribe(librosa.resample(a, orig_sr=SR, target_sr=16000), language='pt', word_timestamps=True)
W = [[w.word.strip(), w.start, w.end] for x in s for w in x.words]
out, ant = [], 0
for c, d in PAUSAS:
    i = int(c * SR)
    # o ponto mais calado perto do corte
    j = max(0, i - 4000) + int(np.argmin(np.convolve(np.abs(a[max(0, i - 4000):i + 4000]), np.ones(600), 'same')))
    out += [a[ant:j], np.zeros(int(d * SR))]
    ant = j
out.append(a[ant:])
y = np.concatenate(out)
sf.write('t.wav', y, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 't.wav', '-af', f'rubberband=tempo={TEMPO}:formant=preserved', '-ar', str(SR), '-b:a', '192k', 'voz-final.mp3'], check=True)
import os
os.remove('t.wav')
certo = open('../roteiro.txt', encoding='utf-8').read().replace('-', ' - ').replace(' - ', '-').split()
L = []
for w, i, f in W:
    k = sum(d for c, d in PAUSAS if i >= c - .08)
    L.append([w, round((i + k) / TEMPO, 2), round((f + k) / TEMPO, 2)])
# junta "cachorro quente" e põe o texto do roteiro
J = []
for x in L:
    if J and J[-1][0].lower().strip('.,') == 'cachorro' and x[0].lower().startswith('quente'):
        J[-1] = ['cachorro-quente', J[-1][1], x[2]]
    else:
        J.append(x)
print(len(J), len(certo))
if len(J) == len(certo):
    for x, c in zip(J, certo):
        x[0] = c
with open('palavras.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(['palavra', 'inicio', 'fim'])
    w.writerows([[p, f'{i:.2f}', f'{q:.2f}'] for p, i, q in J])
print(round(len(y) / SR / TEMPO, 2), 's')
print(' '.join(f'{p}[{i:.2f}]' for p, i, q in J))
