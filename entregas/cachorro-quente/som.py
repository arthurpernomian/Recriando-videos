"""Som do cachorro-quente: trilha própria (suspense engraçado), efeitos do Mixkit e vozes, presos ao tempo da história.
Uso: python -X utf8 som.py PASTA_DOS_EFEITOS SAIDA.wav [--faixas PASTA]"""
import os
import subprocess
import sys

import numpy as np
from scipy import signal

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '3d', 'som'))
from instrumentos import *  # noqa: E402, F403

SFX, SAI = sys.argv[1:3]
D = 50.2
B = 60 / 144
MUS, SECO, GRAVE, EFE, EFE_SALA, VOZ = (Faixa(D) for _ in range(6))

# =============================================================== MÚSICA: um tema que anda na ponta dos pés, em Ré menor
TEMA = ['D4', None, 'F4', None, 'A4', 'G#4', 'A4', None, 'F4', None, 'D4', None, 'C#4', 'E4', 'D4', None]
TEMA_B = ['D4', None, 'F4', None, 'A4', 'G#4', 'A4', 'D5', 'C5', None, 'A4', 'G#4', 'A4', 'E4', 'F4', None]
FUNDO = ['D1', 'D1', 'Bb1', 'A1']


def oit(n, k):
    return n[:-1] + str(int(n[-1]) + k)


def pizz(n, f=1.0, pan=0.0):
    """Corda beliscada: curta e seca, o som de quem apronta."""
    d = .34
    t = t_(d)
    h = hz(n)
    x = sum(np.sin(2 * np.pi * h * k * t) * np.exp(-t * (9 + 7 * k)) / k for k in (1, 2, 3, 4, 5)) + filtro(rng.normal(size=t.size), (900, 3800), 'band') * np.exp(-t / .006) * .5
    return est(np.tanh(x * 1.3) * .62 * f, pan)


def tuba(n, d=.26, f=1.0):
    t = t_(d)
    x = filtro(saw(hz(n) * (1 - .05 * np.exp(-t / .03)), t), 520) + .6 * np.sin(2 * np.pi * hz(n) * t)
    return est(np.tanh(x * 1.5) * ads(t, .012, .16, .25, .05) * .75 * f)


def tema(t0, som, passo=.5, ate=99, g=1.0, k=0, eco=.28, notas=TEMA):
    for i, n in enumerate(notas):
        t = t0 + i * passo * B
        if n and t < ate:
            y = som(oit(n, k))
            MUS.poe(y, t, g)
            SECO.poe(y, t, g * .75)
            if eco:
                MUS.poe(y[:, ::-1], t + .75 * B, g * eco)


def oompa(t0, t1, g=.6, raiz=('D2', 'A2', 'D2', 'A2', 'Bb1', 'F2', 'A1', 'E2')):
    """Tuba no tempo e corda no contratempo: passo de desenho animado."""
    i, t = 0, t0
    while t < t1 - .05:
        SECO.poe(tuba(raiz[i % len(raiz)]), t, g)
        if t + B / 2 < t1:
            for n in (('F4', 'A4'), ('F4', 'A4'), ('F4', 'Bb4'), ('E4', 'G4'))[(i // 2) % 4]:
                SECO.poe(pizz(n, .5, .3), t + B / 2, g * .55)
        t += B
        i += 1


def compasso(t, i, f=1.0, fim=99, rolo=False):
    r = FUNDO[i % 4]
    for b in ((0, 1.5, 2.75) if i % 2 else (0, .75, 2.5)):
        if t + b * B < fim:
            SECO.poe(bumbo(), t + b * B, .85 * f)
    if t + 2 * B < fim:
        SECO.poe(caixa(), t + 2 * B, 1.0 * f)
        MUS.poe(caixa(), t + 2 * B, .15 * f)
    for b, d, esc in ((0, 1.35 * B, None), (1.5, 1.0 * B, None), (2.5, 1.5 * B, (oit(r, 1), .28) if i % 2 else None)):
        if t + b * B < fim:
            GRAVE.poe(grave808(r, max(.12, min(d, fim - t - b * B)), esc), t + b * B, .80 * f)
    k = 0.0
    while k < 4:
        if t + k * B < fim:
            SECO.poe(chimbal(False, .55 + .35 * (k % 1 == 0), .25 if int(k * 2) % 2 else -.2), t + k * B, .9 * f)
        k += .125 if rolo and 3 <= k else .25 if i % 2 and 2.5 <= k < 3 else .5
    if t + 3.5 * B < fim:
        SECO.poe(chimbal(True), t + 3.5 * B, .7 * f)


def bate(t, g=1.0, nota='D1', d=2.0):
    """Pancada de virada."""
    MUS.poe(braam(nota, d), t, .9 * g)
    SECO.poe(tambor('D2'), t, 1.0 * g)
    GRAVE.poe(desce(min(1.0, d * .5)), t, .7 * g)


cb = lambda n: cowbell(n, .28)  # noqa: E731
sn = lambda n: sino(n, 1.7)  # noqa: E731
ct = lambda n: cordas_curtas(n, .18, 1.1)  # noqa: E731

# A. 0–4,22: ele morde feliz; a borracha aparece em 2,40 e a música cai de cabeça
SECO.poe(tambor('D2'), .02, .9)
MUS.poe(braam('D1', 1.0), .02, .55)
GRAVE.poe(grave808('D1', .7), .02, .8)
oompa(.36, 2.12, .75)
tema(.36, pizz, .5, 2.1, 1.0, 1)
MUS.poe(subida(.42, 'D4', 'D6'), 1.82, .55)
bate(2.40, 1.05)
for i in range(2):
    compasso(2.40 + i * 4 * B, i, 1.0, 4.16, i == 1)
tema(2.40, cb, .5, 4.1, .62, 1)
# B. 4,22–8,18: o crítico de comida; cada suspeito ganha uma espetada
oompa(4.24, 6.1, .62)
tema(4.24, pizz, .5, 6.1, .85, 1, notas=TEMA_B)
MUS.poe(coro(('D3', 'A3'), 2.0, .5), 4.2, .28)
for t, n in ((6.22, ('D4', 'G#4', 'D5')), (7.42, ('Eb4', 'A4', 'Eb5'))):
    for x in n:
        MUS.poe(cordas_curtas(x, .5, 1.3), t, .62)
        SECO.poe(cordas_curtas(x, .3, 1.2), t, .40)
    SECO.poe(tambor('D2', 1, 1.2), t, .85)
    GRAVE.poe(grave808('D1', .7), t, .75)
tema(6.65, pizz, .5, 7.3, .8, 1)
tema(7.80, pizz, .5, 8.15, .8, 1)
# C. 8,18–13,0: e foi o que ele fez. Cada puxada sobe um degrau
compasso(8.18, 0, .72, 9.70)
tema(8.18, ct, .5, 9.6, .60, 0)
oompa(9.95, 10.75, .6)
for t, f0, f1, d in ((10.85, 'D3', 'A4', .95), (11.85, 'A3', 'D6', .90)):
    MUS.poe(subida(d, f0, f1), t, .85)
t, k = 10.85, 0
while t < 12.70:
    u = (t - 10.85) / 1.85
    SECO.poe(pizz(('D4', 'F4', 'A4', 'C#5', 'D5', 'F5', 'A5', 'C#6')[min(7, int(u * 8))], .8 + .5 * u, (-1) ** k * .4), t, .9)
    SECO.poe(caixa(.4 + .5 * u, .15), t, .22 + .3 * u)
    t += B / (2 if u < .5 else 4)
    k += 1
# 12,72–12,86: some tudo; a borracha volta
bate(12.88, .75, 'D1', 1.0)
# D. 13,0–20,3: quem jura. Batida média; em 16,30 cala para o Marcão gritar
compasso(13.02, 0, .68, 14.9)
tema(13.02, pizz, .5, 14.9, .85, 1)
oompa(13.02, 14.85, .40)
compasso(14.98, 2, .80, 16.28)
tema(14.98, cb, .5, 16.2, .50, 0)
MUS.poe(subida(.75, 'D3', 'D5'), 15.52, .7)
MUS.poe(tambor('D2', 1, 1.5), 16.47, .7)
GRAVE.poe(desce(.9), 16.47, .55)
bate(17.64, .9)
for i in range(2):
    compasso(17.64 + i * 4 * B, i, .95, 20.22, i == 1)
tema(17.64, cb, .5, 19.4, .58, 1)
tema(17.64 + 8 * B * .5 + .02, pizz, .5, 20.2, .70, 1, notas=TEMA_B[8:])
# E. 20,3–24,74: investigação. Sino escuro e coração; engole; silêncio; plof
MUS.poe(serras('D2', 3.2, 6, .012, 240, .3, .1, 4), 20.3, .55)
tema(20.34, lambda n: sino(n, 2.0, 1, 0, True), .75, 22.9, .60, 0)
for k in range(8):
    SECO.poe(pizz(('D3', 'A2')[k % 2], .9), 20.34 + k * B, .75)
    GRAVE.poe(grave808('D1', .22, None, 1.5), 20.34 + k * B, .38)
MUS.poe(subida(.55, 'D4', 'C#6'), 22.48, .6)
bate(23.06, .95, 'D1', .7)
for k, n in enumerate(('A4', 'G#4', 'G4', 'F#4', 'F4', 'E4', 'Eb4', 'D4')):  # a bolinha descendo
    SECO.poe(pizz(n, 1.1), 23.74 + k * .075, .95)
GRAVE.poe(desce(.45), 24.31, .8)
# F. 24,74–28,40: maternidade. Caixinha de música com o mesmo tema, e o susto dos gêmeos
MUS.poe(coro(('D4', 'F4', 'A4'), 3.0, .8), 24.74, .34)
tema(24.9, lambda n: sino(n, 1.5, .8), .5, 27.6, .50, 1)
oompa(24.9, 27.55, .36)
MUS.poe(subida(.45, 'D4', 'D6'), 27.36, .55)
bate(27.82, 1.0, 'Bb1', .9)
for x in ('D5', 'F5', 'G#5', 'B5'):
    MUS.poe(serras(x, .55, 4, .012, 3600, .005, .2), 27.82, .30)
# G. 28,40–34,80: a gravidez. Batida que anda com o calendário
for i in range(3):
    compasso(28.42 + i * 4 * B, i, (.70, .85, .60)[i], 32.75)
tema(28.42, pizz, .5, 30.1, .85, 1)
tema(30.22, cb, .5, 31.1, .48, 0)
bate(31.14, .9, 'D1', .9)
MUS.poe(subida(.62, 'D3', 'A4'), 31.62, .6)
for k, n in enumerate(('D4', 'C#4', 'C4', 'B3')):  # desistiu: trombone caindo
    MUS.poe(serras(n, .20 if k < 3 else .6, 4, .010, 900, .02, .06), 32.36 + k * .17 - .02, .40)
tema(33.0, lambda n: sino(n, 2.0, 1, 0, True), .75, 34.2, .42, 0)
MUS.poe(serras('D2', 1.9, 5, .012, 300, .4, .1, 5), 32.9, .42)
MUS.poe(subida(.50, 'D4', 'D6'), 34.32, .70)
# o cachorro-quente desce do céu: coro em Ré maior
MUS.poe(coro(('D4', 'F#4', 'A4', 'D5'), 1.75, .05, 1.0), 34.85, 1.0)
MUS.poe(coro(('D5', 'F#5', 'A5'), 1.6, .10, 1.0), 34.88, .55)
GRAVE.poe(grave808('D1', 1.2), 34.85, .70)
for k, n in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A5', 'D6')):
    MUS.poe(sino(n, 1.6, .7, (-1) ** k * .5), 34.86 + k * .105, .34)
# H. 36,22–41,26: nasceram. O tema inteiro na caixinha, com a batida entrando em cada bebê
bate(36.24, .7, 'D1', 1.2)
tema(36.36, lambda n: sino(n, 1.3, .9), .5, 37.5, .55, 1)
oompa(36.36, 37.45, .40)
compasso(37.60, 0, .80, 39.15)
tema(37.60, ct, .5, 39.1, .50, 0)
compasso(39.46, 1, .88, 41.20, True)
tema(39.46, cb, .5, 41.2, .55, 1, notas=TEMA_B)
# I. 41,26–43,20: era dos dois
bate(41.28, .9, 'D1', 1.1)
MUS.poe(serras('D2', 1.2, 6, .012, 260, .1, .1, 5), 41.28, .5)
MUS.poe(subida(.95, 'D3', 'D6'), 41.43, .75)
for x in ('D5', 'G#5', 'C#6'):
    MUS.poe(cordas_curtas(x, .5, 1.3), 42.42, .5)
SECO.poe(tambor('D2', 1, 1.4), 42.42, .9)
# J. 43,20–50,2: aprendeu a lição... e o pastel esticou
for i in range(3):
    compasso(43.24 + i * 4 * B, i, (.72, .80, .62)[i], 47.98)
tema(43.24, pizz, .5, 46.5, .85, 1, notas=TEMA + TEMA_B)
oompa(43.24, 46.5, .38)
tema(46.6, lambda n: sino(n, 1.8, 1, 0, True), .75, 47.95, .50, 0)
MUS.poe(subida(.95, 'D3', 'D6'), 47.02, .75)
bate(48.26, 1.15, 'D1', 1.6)
compasso(48.26, 0, 1.05, 50.0, True)
tema(48.26, cb, .5, 50.0, .70, 1)
tema(48.26, lambda n: coro((n,), .40, .02), .5, 50.0, .45, 0)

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
    """Efeito i com o pico (ou o começo) no segundo t. de/ate: recorte em segundos do arquivo."""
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
    n = int((t1 - t0) * SR)
    y = filtro(np.random.default_rng(semente).normal(size=(n, 2)), cortes, 'band')
    y /= np.sqrt((y ** 2).mean())
    e = np.minimum(np.arange(n) / SR / .2, 1) * np.clip((n - np.arange(n)) / SR / .2, 0, 1)
    EFE.poe(y * e[:, None], t0, 10 ** (db / 20))


def estica(t0, d, f0, f1, g=.5, pan=0.0):
    """Borracha esticando: rangido que sobe de tom."""
    t = t_(d)
    u = t / d
    f = f0 * (f1 / f0) ** (u ** 1.3) * (1 + .035 * np.sin(2 * np.pi * np.cumsum(17 + 26 * u) / SR))
    x = np.tanh(saw(f, t) * (1.2 + np.sin(2 * np.pi * np.cumsum(f * .5) / SR))) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(38 + 60 * u) / SR)))
    x = filtro(x, (500, 4200), 'band') * np.minimum(t / .03, 1) * np.clip((d - t) / .03, 0, 1) * (.5 + .5 * u)
    EFE.poe(est(x, pan), t0, g)
    EFE_SALA.poe(est(x, pan), t0, g * .25)


def mastiga(t, db=-10, pan=0.0):
    fx(2246, t, db, pan, de=1.6, ate=2.05, some=.1, entra=.02)


# fundos: grilos e chapa na barraca, sala no resto
for a, b in ((0, 24.74), (43.2, 50.2)):
    chao(a, b, (160, 900), -46, 3)
    t = a
    while t < b - .5:
        fx(1788, t, -23, ref='seco', de=1, ate=1 + min(16, b - t), some=.4, entra=.3)
        t += 15.5
for a, b, g in ((.0, 4.2, -25), (4.2, 6.1, -24), (6.1, 8.18, -13), (8.18, 12.9, -22), (12.95, 20.3, -14), (20.3, 24.7, -23), (43.2, 50.1, -23)):  # salsicha na chapa: perto quando a câmera está lá dentro
    fx(121, a, g, .25, ref='seco', de=4 + a % 5, ate=4 + a % 5 + b - a, some=.12, entra=.08)
# 1. a primeira mordida
fx(117, .38, 1)
fx(2654, .37, -10, semi=-4)
for t in (.72, 1.02, 1.30, 1.55):
    mastiga(t, -7)
fx(528, 1.88, -7, semi=-5)
fx(1018, 2.14, -9, semi=-3)
estica(2.40, .50, 260, 620, .50, .15)
fx(736, 2.42, -4, pan=.2)
fx(2294 if os.path.exists(os.path.join(SFX, '2294.npy')) else 1474, 2.62, -8)
estica(2.95, .55, 420, 980, .52, .25)
fx(1474, 2.50, -6)
fx(2894, 3.50, -9, semi=3, pan=.3)
# 2. o crítico
fx(1489, 4.22, -8)
for t in (4.45, 4.75, 5.05, 5.60, 5.90):
    mastiga(t, -9)
fx(2358, 5.18, -5, semi=4)
fx(1474, 6.16, -2, pan=-.3)
fx(676, 6.22, -14, ate=1.0, some=.3)
fx(1010, 6.52, -10)
fx(1474, 7.36, -2, pan=.3, semi=-2)
fx(1010, 7.62, -10, semi=-5)
# 3. e foi o que ele fez
fx(1492, 8.18, -5)
fx(117, 9.78, 1)
fx(2654, 9.77, -9, semi=-4)
for t in (10.08, 10.36, 10.60):
    mastiga(t, -8)
estica(10.85, .42, 240, 520, .52, .1)
fx(736, 10.87, -5)
estica(11.27, .50, 420, 800, .52, .25)
fx(1009, 11.95, -10, de=.1, ate=1.1, semi=2, pan=.3)
estica(12.08, .70, 620, 1650, .62, .4)
fx(2167, 12.87, -1, sala_=.4)  # a borracha volta
fx(2894, 12.89, 1, sala_=.3)
fx(736, 12.92, -5, semi=4)
# 4. quem jura
fx(1474, 13.02, -7)
fx(2151 if os.path.exists(os.path.join(SFX, '2151.npy')) else 2654, 13.62, -11)
for k in range(3):
    fx(1018, 14.08 + k * .17, -15, semi=k * 2)
fx(1474, 15.06, -4, pan=.3)
fx(2654, 15.54, -7, semi=-5)
fx(1492, 16.44, -5)
for k in range(3):  # panelas e potes tremendo com o grito
    fx((1815, 1842, 2177)[k], 16.56 + k * .24, -10, pan=(-1) ** k * .5, sala_=.4)
fx(1797, 17.48, -11, pan=.5)
fx(1474, 17.64, -4, pan=-.3)
fx(2880, 18.90, -14, ate=.8, some=.2)
fx(1018, 19.50, -13, semi=-4)
# 5. engoliu
fx(1489, 20.30, -8)
for t in (20.36, 20.62, 21.36, 21.62, 22.0, 22.26):
    fx(490, t, -8)
fx(2358, 21.78, -8, semi=2)
fx(2894, 23.08, -7, semi=-5)
fx(1010, 23.12, -6, semi=-2)
fx(1307, 23.74, -2, de=.1, ate=.75, semi=-5)  # glup
fx(395, 23.95, -15, de=.2, ate=1.2, semi=5, some=.2)
fx(2890, 24.32, -1, semi=-3, sala_=.3)
fx(732 if os.path.exists(os.path.join(SFX, '732.npy')) else 2359, 24.46, -9, ate=.5)
# 6. maternidade
fx(1474, 24.74, -5, pan=-.3)
chao(24.7, 28.4, (200, 1200), -45, 5)
for k in range(8):
    fx(2868, 24.86 + k * .46, -21, ate=.16, some=.05, semi=2, pan=-.4)
fx(1469, 25.45, -8)
fx(2342, 27.24, -12, some=.8, sala_=.4)
for k in range(2):
    fx(2358, 27.80 + k * .11, -1, semi=k * 4, pan=-.3 + .6 * k)
fx(1010, 27.95, -6, semi=-3)
# 7. calendário e enjoo
fx(1105, 28.50, -2, pan=-.3)
fx(1474, 28.92, -6, pan=.2)
for t, s in ((29.15, -4), (29.55, -6), (29.85, -8)):  # a barriga reclamando
    fx(1042, t, -16, ref='seco', de=4.6, ate=5.0, semi=s, some=.1, entra=.03)
fx(2221, 29.78, -7, semi=3)
fx(2889, 30.06, -6, semi=-6)
# 8. entalado na porta
for k in range(4):
    fx(1105, 30.24 + k * .1, -5, pan=(-1) ** k * .5, semi=k)
for k in range(4):
    fx(171 if k % 2 else 176, 30.40 + k * .20, -8, semi=-4)
fx(2187, 31.14, -10, ate=.9, some=.4, semi=2)
fx(194, 31.15, -2, semi=-3, sala_=.4)
fx(2894, 31.17, -7, semi=-8)
fx(195, 31.40, -5, de=.1, ate=1.2, semi=3)
fx(1009, 31.80, -9, de=.1, ate=.9, semi=-7)
fx(190, 31.75, -9, de=1.4, ate=2.4, semi=5)
for k in range(9):
    fx(176, 31.36 + k * .13 + .04 * (k % 3), -15, pan=(-1) ** k * .4, semi=3 + k % 4)
fx(1020, 32.42, -8, ref='seco', de=.3, ate=.75, semi=-4)
# 9. o desejo
for k in range(3):
    fx(1105, 32.66 + k * .12, -6, pan=(-1) ** k * .5, semi=2)
fx(1474, 32.80, -8)
fx(1495, 34.60, -7)
fx(869, 34.88, -7, some=1.2, sala_=.4)
fx(2350, 34.90, -8, some=.8, sala_=.4)
fx(431, 35.35, -14, ate=1.0)
# 10. nasceram
fx(1469, 36.22, -5)
fx(638, 36.28, -9, de=1.2, ate=2.6, some=.5)
fx(2, 36.45, -11, ate=1.0, semi=7, pan=-.35, some=.2)
fx(474, 36.62, -10, ate=1.1, semi=5, pan=.4)
fx(1474, 37.52, -5, pan=-.3)
for t, g in ((37.98, -1), (38.52, 0)):  # a espátula batendo
    fx(2177, t, g, semi=3, sala_=.3)
    fx(1842, t, g - 7, semi=5)
fx(2795 if os.path.exists(os.path.join(SFX, '2795.npy')) else 1112, 38.92, -13, semi=4)
fx(1474, 39.40, -4, pan=.3)
fx(431, 39.62, -10, semi=3)
fx(871, 40.10, -4, sala_=.4)
fx(2358, 40.46, -7, semi=5)
# 11. os pais
fx(195, 41.26, -10, de=0, ate=.6, pan=.3)
fx(1492, 41.28, -5)
fx(1010, 42.40, -5)
fx(1010, 42.46, -7, semi=-6, pan=.3)
fx(395, 42.80, -10, de=.55, ate=1.1, some=.1)
fx(2159, 43.10, -2, semi=-4, pan=-.2)
fx(2187, 43.14, -9, ate=.7, some=.3, semi=3)
# 12. o pastel
fx(1489, 43.24, -7)
fx(2358, 43.84, -10, semi=3)
fx(431, 44.0, -16, semi=4, pan=-.5)
fx(117, 46.04, 0, semi=3)
fx(2244 if os.path.exists(os.path.join(SFX, '2244.npy')) else 117, 46.06, -4, semi=5)
for t in (46.42, 46.72, 47.05, 47.36, 47.66):
    mastiga(t, -8)
fx(1495, 48.18, -8, ref='fim', ate=1.0, some=.01)
estica(48.26, .42, 260, 640, .58, .1)
fx(736, 48.28, -3)
estica(48.64, .60, 520, 1500, .60, .3)
fx(1010, 48.66, -7)
fx(2894, 49.25, -8, semi=2)
fx(431, 49.35, -11, semi=3, pan=-.5)
fx(2602, 50.18, -9, ref='fim', ate=.7, rev=True, some=.01)

# =============================================================== VOZES E MIXAGEM


def ler(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(AQUI, 'voz', p), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)


v = filtro(ler('voz-final.mp3'), 85, 'high')
v = v + filtro(v, (2400, 6200), 'band') * .38 - filtro(v, (220, 420), 'band') * .16
v = compressor(v / np.sqrt((v ** 2)[np.abs(v).max(1) > .02].mean()) * 10 ** (-19 / 20), -22, 3.2, .004, .09, ganho=4.5)
VOZ.poe(v, 0)
# o Marcão: "Não fui eu!" (voz escolhida e gravada pelo usuário)
g = ler('marcao-adam.mp3')
m = np.abs(g).max(1)
i0 = max(0, int(np.argmax(m > m.max() * .06)) - 300)
g = g[i0:i0 + int(1.18 * SR)].copy()
k = int(.10 * SR)
g[-k:] *= np.linspace(1, 0, k)[:, None]
g = compressor(filtro(g, 95, 'high') / np.abs(g).max(), -16, 3, .003, .08)
g = np.tanh((g + filtro(g, (1500, 4800), 'band') * .40) * 1.7) * .82
VOZ.poe(g, 16.47)
EFE_SALA.poe(g, 16.47, .50)
for j, (dt, q) in enumerate(((.20, .24), (.40, .13))):
    EFE.poe(filtro(g, 2600) * (np.array([1, .35]) if j % 2 else np.array([.35, 1])), 16.47 + dt, q)
n = int(D * SR)
voz = VOZ.x[:n]


def corte(x):
    return np.vstack([x, np.zeros((max(0, n - len(x)), 2))])[:n]


mus = corte(sala(MUS.x, 1.9, .28)) * .62 + corte(SECO.x) * .86
SIL = [(2.20, 2.39), (9.66, 9.73), (12.72, 12.87), (16.30, 16.46), (23.52, 23.72), (27.74, 27.81), (41.20, 41.27), (48.02, 48.25)]  # silêncios curtos antes das pancadas
p = [(0, 0)]
for a, b in SIL:
    p += [(a - .03, 0), (a, -55), (b - .005, -55), (b + .01, 0)]
porta = curva(n, p + [(49.9, 0), (50.2, -45)])[:, None]
grito = curva(n, [(0, 0), (16.45, 0), (16.5, -7), (17.5, -7), (17.62, 0), (51, 0)])[:, None]
mus *= porta * grito
for t, q in ((2.40, 1.1), (17.64, 1.0), (36.24, .7), (48.26, 1.3)):
    d = 2.2
    y = filtro(rng.normal(size=(int(d * SR), 2)), 4200, 'high') * np.exp(-t_(d) / .5)[:, None] * q * .28
    i = int(t * SR)
    mus[i:i + len(y)] += y[:max(0, n - i)]
gra = corte(GRAVE.x) * porta * grito
efe = corte(EFE.x) + corte(sala(EFE_SALA.x, 1.5, .28)) * .5
chave = np.abs(voz).max(1)
meio = filtro(filtro(mus, 500, 'high'), 5200)
mus = compressor(mus - meio, -34, 1.35, .012, .20, chave) + compressor(meio, -36, 1.9, .010, .16, chave)
gra = compressor(gra, -34, 1.22, .015, .18, chave)
m2 = filtro(filtro(efe, 900, 'high'), 5200)
efe = compressor(efe - m2, -34, 1.2, .010, .14, chave) + compressor(m2, -36, 1.75, .006, .10, chave)
b = filtro(gra, 120)
gra = gra - b + b.mean(1, keepdims=True)
nivel = dict(mus=.165, gra=.165, efe=.27, voz=1.0)  # o usuário pediu o narrador mais alto (16/12)
partes = dict(mus=mus * nivel['mus'], gra=gra * nivel['gra'], efe=efe * nivel['efe'], voz=voz * nivel['voz'])
tot = sum(partes.values())
tot = np.tanh(tot * 1.15) / 1.15 * .98 if np.abs(tot).max() > 1 else tot
import soundfile as sf  # noqa: E402

if '--faixas' in sys.argv:
    q = sys.argv[sys.argv.index('--faixas') + 1]
    os.makedirs(q, exist_ok=True)
    for k, x in partes.items():
        sf.write(os.path.join(q, k + '.wav'), np.clip(x, -1, 1), SR)
sf.write(SAI + '.bruto.wav', np.clip(tot, -1.5, 1.5) / 1.5, SR, subtype='FLOAT')
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', SAI + '.bruto.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr
i = float(m.rsplit('I:', 1)[1].split('LUFS')[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SAI + '.bruto.wav', '-af', f'volume={-11.4 - i:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=0', '-ar', '48000', SAI], check=True)
os.remove(SAI + '.bruto.wav')
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
print('faixas (dB):', {k: round(db(x), 1) for k, x in partes.items()}, 'fundo x voz', round(db(partes['mus'] + partes['gra'] + partes['efe']) - db(partes['voz']), 1))
for a in range(0, 50, 4):
    s = slice(a * SR, (a + 4) * SR)
    print(a, {k: round(db(x[s])) for k, x in partes.items()})
