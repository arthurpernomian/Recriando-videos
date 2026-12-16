"""Som do El Gato: trilha própria + efeitos (Mixkit) + voz, tudo preso ao tempo da história.
Uso: python -X utf8 som.py PASTA_DOS_EFEITOS SAIDA.wav [--faixas PASTA]"""
import os
import subprocess
import sys

import numpy as np
from scipy import signal

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'som'))
from instrumentos import *  # noqa: E402, F403

SFX, SAI = sys.argv[1:3]
D = 62.5
B = 60 / 144  # 144 por minuto, sentida em meio tempo
MUS, SECO, GRAVE, EFE, VOZ = (Faixa(D) for _ in range(5))  # MUS passa pela sala; SECO não
EFE_SALA = Faixa(D)

# =============================================================== MÚSICA
TEMA = ['D5', None, 'A5', None, 'Bb5', 'A5', 'F5', None, 'E5', None, 'F5', 'E5', 'C#5', None, 'D5', None]
FUNDO = ['D1', 'D1', 'F1', 'E1']


def oitava(n, k):
    return n[:-1] + str(int(n[-1]) + k)


def compasso(t, i, forca=1.0, cheio=True, rolo=False, fim=99):
    """Um compasso de trap em meio tempo: bumbo, caixa no 3, chimbal com rolo, 808 que escorrega."""
    r = FUNDO[i % 4]
    for b in ((0, 1.5, 2.75) if i % 2 else (0, .75, 2.5)):
        if t + b * B < fim:
            SECO.poe(bumbo(), t + b * B, .85 * forca)
    if t + 2 * B < fim:
        SECO.poe(caixa(), t + 2 * B, 1.05 * forca)
        MUS.poe(caixa(), t + 2 * B, .16 * forca)
    for b, d, esc in ((0, 1.35 * B, None), (1.5, 1.0 * B, None), (2.5, 1.55 * B, (oitava(r, 1), .30) if i % 2 else None)):
        if t + b * B < fim:
            GRAVE.poe(grave808(r, min(d, fim - t - b * B), esc), t + b * B, .80 * forca)
    if cheio:
        k = 0
        while k < 4:
            p = .125 if (rolo and 3 <= k) or (i % 4 == 3 and 1.5 <= k < 2) else .25 if i % 2 and 2.5 <= k < 3 else .5
            if t + k * B < fim:
                SECO.poe(chimbal(False, .55 + .35 * (k % 1 == 0), .25 if int(k * 2) % 2 else -.2), t + k * B, .95 * forca)
            k += p
        if t + 3.5 * B < fim:
            SECO.poe(chimbal(True), t + 3.5 * B, .75 * forca)


def tema(t0, som, passo=.5, ate=99, g=1.0, oit=0, eco=True, notas=TEMA):
    for i, n in enumerate(notas):
        t = t0 + i * passo * B
        if n and t < ate:
            y = som(oitava(n, oit))
            MUS.poe(y, t, g)
            SECO.poe(y, t, g * .7)
            if eco:
                MUS.poe(y[:, ::-1], t + .75 * B, g * .35)


def ostinato(t0, t1, raiz=('D4', 'D4', 'F4', 'D4', 'E4', 'D4', 'C#4', 'D4'), g=.5, cresce=0.0):
    t, i = t0, 0
    while t < t1 - .02:
        u = (t - t0) / (t1 - t0)
        MUS.poe(cordas_curtas(raiz[i % len(raiz)], .15, 1 + .35 * (i % 4 == 0)), t, g * (1 + cresce * u))
        SECO.poe(cordas_curtas(raiz[i % len(raiz)], .15, 1), t, g * .5 * (1 + cresce * u))
        t += B / 2
        i += 1


# A. 0–5,42: a cara do robô. Pancada, rosnado do metal, e o drop na hora do zoom out
MUS.poe(braam('D1', 2.2), .20, .95)
GRAVE.poe(grave808('D1', 1.15), .20, 1.0)
SECO.poe(tambor('D2'), .20, .9)
SECO.poe(tambor('A1'), .46, .9)
MUS.poe(subida(.9, 'D3', 'D5'), .50, .55)
t = 1.42
for i in range(3):
    compasso(t + i * 4 * B, i, 1.0, True, i == 1, 5.36)
tema(1.42, lambda n: cowbell(n, .30), .5, 4.5, .50)
ostinato(1.42, 5.3, g=.34, cresce=.5)
MUS.poe(braam('D1', 1.6), 4.64, .9)
SECO.poe(tambor('D2'), 4.64, 1.0)

# B. 5,42–11,44: escola. Só o tema no sino, passos de gato e um pulso grave
MUS.poe(coro(('D3', 'A3', 'F4'), 6.2, 1.2), 5.35, .22)
tema(5.62, lambda n: sino(n, 1.9), .5, 11.2, .42, 0)
tema(5.62 + 8 * B, lambda n: sino(n, 1.9), .5, 11.2, .42, 0)
for k in range(13):
    t = 5.62 + k * B
    if t < 11.2:
        SECO.poe(est(filtro(rng.normal(size=int(.05 * SR)), (1700, 4200), 'band') * np.exp(-t_(.05) / .010), .3 if k % 2 else -.3), t, .45 if k % 2 else .0)
        if k % 2 == 0:
            GRAVE.poe(grave808(('D2', 'D2', 'F2', 'E2', 'D2', 'D2', 'Bb1')[k // 2], .34, None, 1.5), t, .42)
for t, n in ((7.92, 'C#5'), (7.92, 'D5'), (9.39, 'C#4'), (9.39, 'G4')):
    MUS.poe(sino(n, 2.4, 1, 0, True), t, .5)

# C. 11,44–18,14: festa. Batida leve que vai enchendo
g0 = 11.48
for i in range(4):
    t = g0 + i * 4 * B
    compasso(t, i, .62 + .08 * i, i > 0, i == 3, 18.1)
tema(g0, lambda n: cordas_curtas(n, .20, 1.1), .5, 18.0, .50, -1)
tema(g0 + 8 * B, lambda n: cordas_curtas(n, .20, 1.1), .5, 18.0, .55, -1)
tema(g0 + 8 * B, lambda n: cowbell(n, .22), .5, 18.0, .26)
MUS.poe(braam('F1', 1.5), 14.95, .55)
MUS.poe(braam('D1', 1.6), 15.90, .7)

# D. 18,14–20,45: ele ri, e tudo sobe até faltar chão
MUS.poe(subida(2.12, 'D3', 'D6'), 18.14, .95)
ostinato(18.14, 20.24, ('D4', 'F4', 'A4', 'C#5'), .5, .9)
t, p = 18.14, B
while t < 20.24:
    u = (t - 18.14) / 2.1
    SECO.poe(caixa(.5 + .5 * u, .2), t, .34 + .30 * u)
    if u < .5:
        SECO.poe(tambor('D2'), t, .6)
    p = B / (1 if u < .30 else 2 if u < .62 else 4)
    t += p
# silêncio de 20,45 a 20,72: o ar some antes do grito
GRAVE.poe(desce(.95), 20.72, .55)
SECO.poe(tambor('D2', 1.0, .5), 20.72, .55)
MUS.poe(tambor('D2', 1.0, 1.6), 21.68, .6)

# E. 21,66–23,74: a luz pisca. A música morre; fica um fio
MUS.poe(serras('C#5', 2.3, 4, .004, 2200, .5, .4) + serras('D5', 2.3, 4, .004, 2200, .5, .4), 21.62, .16)
GRAVE.poe(desce(1.8), 21.66, .8)

# F. 23,74–28,26: um celular, mais um, mais um
MUS.poe(serras('D2', 4.5, 6, .012, 260, .3, .1, 7), 23.74, .75)
k = 0
t = 23.74
while t < 28.1:
    GRAVE.poe(grave808('D1' if k % 8 < 6 else 'Eb1', .19, None, 2.2), t, .42 + .34 * (t - 23.74) / 4.4)
    t += B / 2
    k += 1
for i, t in enumerate((24.5, 24.85, 25.2, 25.55, 25.9, 26.1, 26.35)):
    MUS.poe(sino(('D5', 'F5', 'A5', 'Bb5', 'C#6', 'D6', 'F6')[i], 1.2, 1, -.6 + .2 * i), t, .40)
MUS.poe(braam('Bb1', 1.5), 26.86, .85)
MUS.poe(subida(.85, 'D4', 'D6'), 27.38, .6)

# G. 28,26–31,60: passos. Cada pé é um tambor, e o coro cresce
for k in range(8):
    t = 28.26 + k * .33
    SECO.poe(tambor('D2' if k % 2 == 0 else 'A1', 1, 1.4), t, .55 + .085 * k)
    MUS.poe(tambor('D2', 1, 1.2), t, .18 + .05 * k)
    GRAVE.poe(desce(.30), t, .34 + .06 * k)
MUS.poe(coro(('D3', 'F3', 'A3', 'D4'), 3.3, 2.6), 28.3, .85)
MUS.poe(braam('D1', 1.7), 29.50, .75)
MUS.poe(subida(.72, 'D4', 'D6'), 30.84, .75)

# H. 31,68–38,35: a porta voa. O drop maior até aqui
g0 = 31.68
MUS.poe(braam('D1', 2.8), g0, 1.0)
for i in range(4):
    compasso(g0 + i * 4 * B, i, (1.12, 1.12, .80, .90)[i], True, i in (1, 3), 38.28)
MUS.poe(coro(('D4', 'A4', 'D5', 'F5'), 3.2, .05), g0, .62)
ostinato(g0, 34.8, g=.62)
tema(g0, lambda n: cowbell(n, .32), .5, 34.9, .62)
tema(g0 + 8 * B, lambda n: sino(n, 1.5), .5, 38.2, .40)
ostinato(34.95, 38.2, ('D4', 'A3', 'D4', 'F4'), .28, .7)
MUS.poe(subida(.95, 'D3', 'D6'), 37.38, .8)

# I. 38,92–43,12: o covil. Coro baixo, sino escuro, grave respirando
MUS.poe(coro(('D3', 'A3', 'C#4', 'F4'), 4.5, 1.0), 38.75, .50)
MUS.poe(serras('D1', 4.4, 6, .010, 180, .6, .1, 4) + serras('D2', 4.4, 6, .012, 170, .6, .1, 4), 38.9, .75)
tema(39.18, lambda n: sino(n, 2.4, 1, 0, True), .75, 42.6, .55, -1)
for t in (38.95, 40.2, 41.32, 42.36):
    GRAVE.poe(grave808('D1', .95), t, .70)
MUS.poe(braam('F1', 1.6), 40.18, .60)
MUS.poe(subida(.62, 'D4', 'C#6'), 42.46, .70)
SECO.poe(tambor('D2', 1, 1.7), 43.12, 1.15)
MUS.poe(tambor('D2', 1, 1.7), 43.12, .7)
GRAVE.poe(desce(1.0), 43.13, 1.0)

# J. 44,18–55,22: o mundo inteiro atrás dele. Drop, e depois o drop do drop
g0 = 44.18
MUS.poe(braam('D1', 2.6), g0, .95)
MUS.poe(coro(('D4', 'A4', 'D5'), 6.0, .1), g0, .50)
for i in range(4):
    compasso(g0 + i * 4 * B, i, 1.0, True, i == 3, 50.1)
ostinato(g0, 50.1, g=.50, cresce=.4)
tema(g0, lambda n: cowbell(n, .30), .5, 47.5, .54)
MUS.poe(subida(1.05, 'D3', 'D6'), 49.10, .85)
g1 = 50.34
MUS.poe(braam('D1', 2.8), g1, 1.05)
MUS.poe(braam('Bb1', 2.0), g1 + 8 * B, .7)
for i in range(3):
    compasso(g1 + i * 4 * B, i, 1.15, True, True, 55.1)
ostinato(g1, 55.1, ('D4', 'D5', 'A4', 'D5', 'Bb4', 'D5', 'A4', 'F4'), .60, .3)
tema(g1, lambda n: cowbell(n, .32), .5, 55.0, .66)
tema(g1, lambda n: coro((n,), .42, .02), .5, 55.0, .62)
tema(g1 + 8 * B, lambda n: cowbell(n, .32), .5, 55.0, .62)

# K. 55,22–62,5: dentro do carro. O tema sozinho, coração, e três palmas
MUS.poe(serras('D2', 5.6, 6, .012, 190, .4, .3, 5), 55.1, .60)
tema(55.5, lambda n: sino(n, 2.2, 1, 0, True), .75, 59.8, .48, -1)
for t in (57.24, 57.66):
    GRAVE.poe(grave808('D1', .6), t, .62)
MUS.poe(coro(('D3', 'F3', 'A3', 'C#4'), 3.2, 2.2), 57.6, .70)
MUS.poe(subida(1.05, 'D3', 'D6'), 59.62, .85)
for i, t in enumerate((60.72, 61.08, 61.44)):  # tung, tung, tung
    SECO.poe(tambor('D2', 1, 1.5), t, 1.15 + .12 * i)
    MUS.poe(tambor('D2', 1, 1.5), t, .55 + .1 * i)
    GRAVE.poe(grave808('D1', .32 if i < 2 else .55), t, .95)
    MUS.poe(braam('D1', .5 if i < 2 else 1.0), t, .55 + .12 * i)

# =============================================================== EFEITOS
_c = {}


def amostra(i, semi=0):
    if (i, semi) not in _c:
        x = np.load(os.path.join(SFX, f'{i}.npy')).astype(np.float64)
        if semi:
            x = signal.resample_poly(x, 1000, int(round(1000 * 2 ** (semi / 12))), axis=0)
        _c[i, semi] = x / (np.abs(x).max() + 1e-9)
    return _c[i, semi]


def fx(i, t, db=-6, pan=0.0, ref='pico', de=0.0, ate=None, semi=0, some=.06, entra=0.0, corte=None, sala_=0.0, rev=False):
    """Põe o efeito i com o pico (ou o começo) no segundo t. de/ate: recorte em segundos do arquivo."""
    x = amostra(i, semi)
    x = x[int(de * SR):int(ate * SR) if ate else None].copy()
    if rev:
        x = x[::-1].copy()
    m = np.abs(x).max(1)
    a = np.argmax(m) if ref == 'pico' else np.argmax(m > m.max() * .08) if ref == 'ini' else len(x) if ref == 'fim' else 0
    n = int(some * SR)
    if n and len(x) > n:
        x[-n:] *= np.linspace(1, 0, n)[:, None]
    if entra:
        n = min(int(entra * SR), len(x))
        x[:n] *= np.linspace(0, 1, n)[:, None]
    if corte:
        x = filtro(x, corte)
    if pan:
        x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)])
    g = 10 ** (db / 20)
    EFE.poe(x, t - a / SR, g)
    if sala_:
        EFE_SALA.poe(x, t - a / SR, g * sala_)


def chao(t0, t1, cortes, db, semente=1):
    """Som de fundo do lugar (room tone)."""
    n = int((t1 - t0) * SR)
    r = np.random.default_rng(semente).normal(size=(n, 2))
    y = filtro(r, cortes, 'band') if isinstance(cortes, tuple) else filtro(r, cortes)
    y /= np.sqrt((y ** 2).mean())
    e = np.minimum(np.arange(n) / SR / .25, 1) * np.clip((n - np.arange(n)) / SR / .25, 0, 1)
    EFE.poe(y * e[:, None], t0, 10 ** (db / 20))


# 1. a cara do robô
chao(0, 5.5, (180, 900), -44)
fx(783, .0, -5, ref='ini', ate=2.2, some=.8, sala_=.3)
fx(3180, .02, -7, ref='ini', ate=1.0, semi=-3)
fx(1455, .10, -6, ref='ini', ate=.45)
fx(2602, .20, -3, ate=.9, some=.4)
fx(1428, .46, -5, semi=-3)
fx(2980, .46, -2, semi=-4, sala_=.4)
fx(1424, .78, -5, semi=-5)
fx(1400, 1.02, -3, semi=-7, ate=1.4)
fx(1492, 1.62, -1)
fx(1143, 2.02, -3, ate=2.6, some=.8)
for k in range(4):
    fx(1061, 2.50 + k * .5, -3, pan=-.4 if k % 2 else .4, semi=-2, sala_=.3)
fx(1424, 4.62, -3, semi=-3)
fx(2980, 4.70, -1, semi=-2, sala_=.5)
fx(2908, 4.74, -5, de=.5, ate=2.6, some=1.0)
# 2. escola
fx(1489, 5.45, -5)
chao(5.4, 11.5, (250, 1400), -43, 2)
fx(427, 5.7, -20, ref='seco', de=0, ate=6.0, some=1.2, entra=.6, corte=1600, sala_=.8)
fx(2630, 6.95, -13, de=.9, ate=2.2, semi=3)
fx(456, 8.0, 2, ref='seco', de=15.2, ate=17.0, entra=.1, some=.4)
fx(176, 9.05, -2, pan=-.3)
fx(2182, 9.39, -8, semi=-5, sala_=.5)
fx(171, 10.05, -14, semi=5)
fx(2600 if os.path.exists(os.path.join(SFX, '2600.npy')) else 1469, 11.25, -9)
# 3. festa
fx(1474, 11.5, -6)
chao(11.4, 28.2, (120, 600), -46, 3)
for k, t in enumerate((11.62, 11.92, 12.26, 12.66, 13.14, 13.74, 14.46)):
    fx(1490, t, -15 + .6 * k, pan=(-1) ** k * .5, semi=-3 - k, ate=1.2)
fx(427, 12.95, -10, ref='seco', de=6.9, ate=8.6, some=.4, entra=.05)
fx(525, 15.0, -4, sala_=.4)
fx(2980, 14.98, -13, semi=4)
for k, t in enumerate((16.80, 17.14, 17.48, 17.82)):
    fx(490, t, -4 + k)
fx(427, 18.35, -9, ref='seco', de=6.9, ate=8.5, some=.3, entra=.05)
# 4. o grito
fx(1495, 20.70, -8, ref='fim', ate=1.1, some=.01)
fx(2155, 20.72, -9)
fx(1143, 21.70, -8, de=.35, ate=2.0, some=.8)
# 5. a luz pisca
fx(2942, 21.68, -4)
fx(1061, 21.80, 0, semi=-3, sala_=.6)
for t in (22.45, 22.62, 22.80, 23.10, 23.40):
    fx(2597, t, -4, ref='ini', ate=.22, some=.08, pan=.2)
    fx(2585, t, -6, ref='ini', ate=.2)
    fx(2300, t, -16, ate=2.3)
for t in (22.05, 22.30, 22.98, 23.24):
    fx(490, t, -3)
fx(3112, 23.5, -14, ate=1.6, some=.5)
# 6. celulares
fx(1061, 23.80, 0, semi=-3, sala_=.6)
for k, t in enumerate((24.5, 24.85, 25.2, 25.55, 25.9, 26.1, 26.35)):
    fx(2354, t, 5, pan=(-.6, .5, -.2, .7, -.5, .3, 0)[k], semi=k, sala_=.3)
    fx(2594, t + .02, -7, ref='ini', ate=.2, pan=(-.6, .5, -.2, .7, -.5, .3, 0)[k])
fx(2951, 26.88, -4)
fx(2564, 26.88, -2, ref='seco', de=3.2, ate=4.9, entra=.02, some=.2)
fx(1004, 27.3, -13, ate=1.6, corte=2500)
# 7. passos de metal
fx(1061, 28.30, 0, semi=-3, sala_=.6)
chao(28.2, 31.7, (60, 260), -34, 4)
fx(190, 28.75, -6, de=1.6, ate=3.2, sala_=.5)
for k in range(8):
    t = 28.26 + k * .33
    fx(1417, t, -9 + 1.1 * k, pan=-.25 if k % 2 else .25, semi=-4 - k % 2, de=.5, ate=1.4, sala_=.9 - .08 * k)
    fx(1975, t, -13 + 1.1 * k, ate=.9, some=.4, sala_=.4)
    if k % 2:
        fx(1424, t + .16, -16 + k, semi=-2, pan=.3)
# 8. a porta voa
fx(1061, 30.86, 0, semi=-3, sala_=.6)
for k in range(8):
    fx(2182, 30.93 + k * .09, -8 + .7 * k, semi=-6 + (k * 3) % 4, pan=.25)
    fx(176, 30.96 + k * .09, -10, pan=.25)
fx(788, 31.66, -5, ref='fim', de=2.1, ate=2.9, rev=True, some=.01, entra=.3)
fx(1687, 31.68, 0, some=1.5, sala_=.4)
fx(2958, 31.72, -4, ate=3.2, some=1.2)
fx(3141, 31.80, -2, semi=-3, pan=-.2)
fx(788, 31.70, -3, de=2.0, ate=5.0, some=2.0)
fx(1490, 32.08, -3, pan=-.4)
fx(3141, 32.42, -4, pan=-.5)
fx(2182, 32.88, -1, semi=-7, pan=-.5, sala_=.4)
fx(1428, 32.92, -5, semi=-2)
for k in range(7):
    fx(1417, 33.10 + k * .25, -6, pan=.3 if k % 2 else -.2, semi=-3 + k % 2, de=.5, ate=1.2)
fx(1400, 33.75, -9, semi=-3)
fx(1469, 34.62, -3, pan=.2)
# 9. o carro
fx(1564, 34.86, 0, sala_=.2)
fx(1566, 35.05, -4, ref='ini')
fx(1538, 36.1, -4, pan=.1)
chao(35.2, 38.5, (45, 190), -26, 5)
fx(1474, 37.2, -10, pan=-.4)
fx(1424, 38.0, -5, semi=-5)
fx(2602, 38.36, -4, ate=.8, some=.3)
fx(1467, 38.82, -1)
# 10. o covil
fx(1143, 39.02, -3, ate=2.6, some=.9)
chao(38.9, 44.2, (90, 420), -32, 6)
fx(2531, 39.3, -6, ref='seco', de=.2, ate=3.4, some=.3)
fx(1042, 39.6, -20, ref='seco', de=4.4, ate=7.4, entra=.3, some=.5)
for k in range(13):  # mãos de madeira se esfregando
    d = .24
    y = filtro(np.random.default_rng(40 + k).normal(size=(int(d * SR), 2)), (900 + 260 * (k % 2), 3600), 'band') * np.sin(np.pi * t_(d) / d)[:, None] ** 2
    EFE.poe(y, 38.64 + k * .3, .085)
    fx(176, 38.75 + k * .3, -10, semi=4 + k % 3)
fx(2291, 40.2, -11, ate=2.2, some=1.0)
fx(1495, 42.72, -4, pan=-.2)
fx(176, 42.6, -4)
fx(2603, 43.0, -5, ref='seco', de=6.45, ate=6.95, some=.1)
fx(2167, 43.12, 2, sala_=.6)
fx(2182, 43.12, 0, semi=-2, sala_=.6)
fx(2601, 43.16, -5, de=2.3, ate=3.6, some=.5)
fx(2942, 43.30, -2, semi=-3)
fx(1400, 43.42, -7, semi=-9)
# 11. o planeta
fx(2901, 44.22, -3, de=.6, ate=3.6, some=1.2)
fx(1721 if os.path.exists(os.path.join(SFX, '1721.npy')) else 1489, 44.15, -7)
for k, t in enumerate((44.75, 46.05, 47.35, 48.6)):
    fx(1583, t, 1, pan=(-.5, .5, -.3, .3)[k], semi=-17, sala_=.6)
fx(2733, 46.3, -3, pan=-.6)
fx(2733, 48.0, -3, pan=.6, semi=3)
for k in range(5):
    fx(1424, 49.12 + k * .3, 0, pan=(-1) ** k * .6, semi=-2 + k)
# 12. as ondas na cidade
fx(2907, 50.38, -3, some=1.5)
fx(2596, 50.5, 2)
for k in range(13):
    t = 50.5 + k * .36
    fx(1467, t, -6, pan=((k * 5) % 7 - 3) / 4, semi=(k * 3) % 8 - 2)
    fx(3182, t + .16, -8, pan=((k * 3) % 7 - 3) / 4, semi=2 + k % 5)
fx(2719, 54.2, -13, de=3.5, ate=7.0, some=.3)
fx(1004, 54.36, -7, de=.5, ate=1.5)
fx(2980, 54.38, -3, semi=-3, sala_=.5)
# 13. dentro do carro
fx(1492, 55.22, -4)
chao(55.1, 62.4, (45, 170), -24, 7)
for k in range(8):
    fx(1061, 55.7 + k * .62, -9, semi=5 if k % 2 else 2, pan=-.3)
for t in (56.6, 56.88, 58.3, 58.56, 59.5, 59.74):
    fx(490, t, -5)
fx(1424, 57.66, -2, pan=-.5, semi=-2)
fx(1424, 57.72, -2, pan=.5, semi=-4)
fx(2980, 57.76, -4, semi=-5, sala_=.4)
fx(3142, 59.95, -10, ate=.9, semi=-4)
fx(1495, 60.45, -5)
for k, t in enumerate((60.72, 61.08, 61.44)):
    fx(2167, t, 2, sala_=.8)
    fx(2182, t, 2, semi=-4 - k, sala_=.8)
    fx(2300, t, -9, de=1.9, ate=2.9)
fx(1467, 62.0, -2, sala_=.6)
fx(2602, 62.48, -6, ref='fim', ate=.8, rev=True, some=.01)

# =============================================================== VOZ E MIXAGEM
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(AQUI, '../../entregas/el-gato/voz/el-gato-voz-final.mp3'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
v = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
v = filtro(v, 85, 'high')
v = v + filtro(v, (2400, 6200), 'band') * .38 - filtro(v, (220, 420), 'band') * .16
v = compressor(v / np.sqrt((v ** 2)[np.abs(v).max(1) > .02].mean()) * 10 ** (-19 / 20), -22, 3.2, .004, .09, ganho=4.5)
# "E grita." vem 0,40 s antes, para o grito caber no corte da imagem
i0, i1, anda_ = int(20.66 * SR), int(21.36 * SR), int(.40 * SR)
pedaco = v[i0:i1].copy()
v[i0:i1] = 0
v[i0 - anda_:i1 - anda_] += pedaco
VOZ.poe(v, 0)
# o Léo grita "El Gato!" (ElevenLabs, voz Leo): sem o buraco entre as palavras e um pouco mais rápido
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(AQUI, '../../entregas/el-gato/voz/grito-2.mp3'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
g = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
a, b_ = g[int(.10 * SR):int(.385 * SR)].copy(), g[int(.415 * SR):int(1.62 * SR)].copy()
k = int(.012 * SR)
a[-k:] *= np.linspace(1, 0, k)[:, None]
b_[:k] *= np.linspace(0, 1, k)[:, None]
g = np.vstack([a, b_])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'rubberband=tempo=1.22:formant=preserved', '-f', 'f32le', SAI + '.g'], input=g.astype(np.float32).tobytes(), check=True)
g = np.fromfile(SAI + '.g', np.float32).reshape(-1, 2).astype(np.float64)
os.remove(SAI + '.g')
k = int(.22 * SR)
g[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
g = compressor(filtro(g, 180, 'high') / np.abs(g).max(), -16, 3, .003, .08)
g = g + filtro(g, (1800, 5200), 'band') * .55  # articulação à frente
g = np.tanh(g * 1.8) * .80
VOZ.poe(g, 20.735)
EFE_SALA.poe(g, 20.735, .55)
for k_, (dt, q) in enumerate(((.21, .30), (.42, .17), (.63, .09))):  # eco
    EFE.poe(filtro(g, 2600) * (np.array([1, .35]) if k_ % 2 else np.array([.35, 1])), 20.735 + dt, q * 1.1)
print('grito', round(len(g) / SR, 2), 's, até', round(20.735 + len(g) / SR, 2))
n = int(D * SR)
voz = VOZ.x[:n]


def corte(x):
    return np.vstack([x, np.zeros((max(0, n - len(x)), 2))])[:n]


mus = corte(sala(MUS.x, 2.3, .30)) * .62 + corte(SECO.x) * .80
# onde a música some de vez (silêncios da história)
porta = curva(n, [(0, 0), (20.22, 0), (20.28, -60), (20.70, -60), (20.72, 0), (31.58, 0), (31.60, -50), (31.67, -50), (31.68, 0), (43.02, 0), (43.04, -60), (43.115, -60), (43.12, 0), (43.75, -3), (44.10, -40), (44.17, -40),
                  (44.18, 0), (50.20, 0), (50.23, -50), (50.33, -50), (50.34, 0), (60.62, 0), (60.64, -50), (60.71, -50), (60.72, 0), (62.0, 0), (62.12, -30), (62.5, -60)])[:, None]
mus *= porta
# pratos: abrem os momentos grandes
for t, g in ((1.42, .8), (31.68, 1.3), (44.18, 1.1), (50.34, 1.4), (50.34 + 8 * B, .9)):
    d = 2.6
    y = filtro(rng.normal(size=(int(d * SR), 2)), 4200, 'high') * np.exp(-t_(d) / .62)[:, None] * g * .30
    i = int(t * SR)
    mus[i:i + len(y)] += y[:max(0, n - i)]
mus *= curva(n, [(0, 1), (5.3, 1), (5.5, -2), (11.3, -2), (11.5, -1), (31.6, -1), (31.68, 2), (34.7, 2), (35, -1), (44.1, -1), (44.18, .5), (50.3, .5), (50.34, 2), (55.1, 2), (55.3, -1), (60.6, 0), (62.5, 1)])[:, None]
gra = corte(GRAVE.x) * porta
efe = corte(EFE.x) + corte(sala(EFE_SALA.x, 1.9, .30)) * .55
# a voz abre espaço: a música recua inteira um pouco e, no meio (onde moram as palavras), mais
chave = np.abs(voz).max(1)
meio = filtro(filtro(mus, 500, 'high'), 5200)
mus = compressor(mus - meio, -34, 1.35, .012, .20, chave) + compressor(meio, -36, 1.9, .010, .16, chave)
gra = compressor(gra, -34, 1.22, .015, .18, chave)
m2 = filtro(filtro(efe, 900, 'high'), 5200)
efe = compressor(efe - m2, -34, 1.2, .010, .14, chave) + compressor(m2, -36, 1.75, .006, .10, chave)
# bumbo e 808 não brigam: o grave é mono embaixo de 120 Hz
b = filtro(gra, 120)
gra = gra - b + b.mean(1, keepdims=True)
nivel = dict(mus=.27, gra=.30, efe=.42, voz=1.0)
partes = dict(mus=mus * nivel['mus'], gra=gra * nivel['gra'], efe=efe * nivel['efe'], voz=voz * nivel['voz'])
tot = sum(partes.values())
tot = np.tanh(tot * 1.15) / 1.15 * .98 if np.abs(tot).max() > 1 else tot
import soundfile as sf  # noqa: E402

if '--faixas' in sys.argv:
    p = sys.argv[sys.argv.index('--faixas') + 1]
    os.makedirs(p, exist_ok=True)
    for k, x in partes.items():
        sf.write(os.path.join(p, k + '.wav'), np.clip(x, -1, 1), SR)
sf.write(SAI + '.bruto.wav', np.clip(tot, -1.5, 1.5) / 1.5, SR, subtype='FLOAT')
# intensidade final: −12 LUFS, pico −1 dB
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', SAI + '.bruto.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr
i = float(m.rsplit('I:', 1)[1].split('LUFS')[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SAI + '.bruto.wav', '-af', f'volume={-11.4 - i:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=0', '-ar', '48000', SAI], check=True)
os.remove(SAI + '.bruto.wav')
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
print('nivel das faixas (dB):', {k: round(db(x), 1) for k, x in partes.items()}, 'LUFS bruto', i)
