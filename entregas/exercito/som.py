"""Som do exército das IAs, em duas versões com os mesmos efeitos e a mesma voz (segundos reais do vídeo).
Uso: python -X utf8 som.py original|akatsuki SAIDA.wav [--faixas PASTA]
original = trilha própria, composta por código. akatsuki = o tema enviado pelo usuário (recursos/exercito/tema-akatsuki.wav, fora do git)."""
import os
import subprocess
import sys

import numpy as np
from scipy import signal

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '3d', 'som'))
from instrumentos import *  # noqa: E402, F403

REC = os.path.join(AQUI, '..', '..', '3d', 'el-gato', 'recursos')
SFX = os.path.join(REC, 'sfx')
MODO, SAI = sys.argv[1:3]
D = 82.4
MEM = 14.8  # prévia 2: as memórias cresceram. Tempos daqui: os da prévia 1; 2000+ = segundo do vídeo


def Z(t):
    return t - 2000 if t >= 2000 else t + MEM if t >= 25.93 else t


_Base = Faixa


class Faixa2(_Base):
    def poe(s, y, t, g=1.0):
        _Base.poe(s, y, Z(t), g)


Faixa = Faixa2
B = 60 / 108
MUS, SECO, GRAVE, EFE, EFE_SALA, VOZ = (Faixa(D) for _ in range(6))


def oit(n, k):
    return n[:-1] + str(int(n[-1]) + k)


# =============================================================== TRILHA ORIGINAL: marcha de máquina em Ré menor
TEMA = ['D3', None, 'D3', 'Eb3', None, 'D3', 'A2', None, 'D3', None, 'F3', 'Eb3', None, 'D3', 'C#3', None]
FUNDO = ['D1', 'D1', 'Bb1', 'A1']


def metal(nota, d=.5, f=1.0):
    """Trompa grave e áspera: a voz do exército."""
    x = serras(nota, d, 6, .012, 1500, .025, .12) + serras(oit(nota, 1), d, 4, .010, 2300, .03, .12) * .45
    return np.tanh(x * 1.8) * np.exp(-t_(d) / (d * .8))[:, None] * f


def bigorna(f=1.0, pan=0.0):
    t = t_(.9)
    x = sum(np.sin(2 * np.pi * h * t + k) * np.exp(-t / c) for k, (h, c) in enumerate(((523, .30), (1187, .22), (1871, .16), (2963, .10), (4211, .06))))
    return est((x * .3 + filtro(rng.normal(size=t.size), 2500, 'high') * np.exp(-t / .012) * .6) * f, pan)


def tema(t0, som, ate, g=1.0, k=0, passo=.5, notas=TEMA, eco=0):
    i = 0
    while t0 + i * passo * B < ate:
        n = notas[i % len(notas)]
        if n:
            y = som(oit(n, k))
            MUS.poe(y, t0 + i * passo * B, g)
            if eco:
                MUS.poe(y[:, ::-1], t0 + (i * passo + .75) * B, g * eco)
        i += 1


def marcha(t0, ate, f=1.0, cheia=True):
    """Pé esquerdo, pé direito: tambor no tempo, bigorna no contratempo, caixa rufando na virada."""
    i = 0
    while t0 + i * B < ate - .02:
        t = t0 + i * B
        SECO.poe(tambor('D2' if i % 2 == 0 else 'A1'), t, .95 * f)
        if cheia:
            SECO.poe(bumbo(), t, .75 * f)
            if i % 2:
                SECO.poe(bigorna(.55, .3), t, .55 * f)
                SECO.poe(caixa(), t, .65 * f)
            for q in (0, .25, .5, .75) if i % 8 < 7 else (0, .125, .25, .375, .5, .625, .75, .875):
                if t + q * B < ate:
                    SECO.poe(caixa(.35 + .12 * (q == 0), .12), t + q * B, .30 * f)
            if i % 2 == 0:
                r = FUNDO[(i // 4) % 4]
                GRAVE.poe(grave808(r, min(1.7 * B, ate - t)), t, .85 * f)
        i += 1


def bate(t, g=1.0, nota='D1', d=2.4):
    MUS.poe(braam(nota, d), t, .95 * g)
    SECO.poe(tambor('D2', 1, 1.5), t, 1.1 * g)
    SECO.poe(bigorna(1.0), t, .5 * g)
    GRAVE.poe(desce(min(1.2, d * .5)), t, .8 * g)


def coracao(t0, ate, g=.6, passo=1.0):
    t = t0
    while t < ate:
        GRAVE.poe(grave808('D1', .22, None, 1.5), t, g)
        GRAVE.poe(grave808('D1', .18, None, 1.5), t + .20, g * .6)
        t += passo


escuro = lambda n: sino(n, 2.4, 1, 0, True)  # noqa: E731
cx = lambda n: sino(n, 1.5, .8)  # noqa: E731
ct = lambda n: cordas_curtas(n, .17, 1.1)  # noqa: E731
mt = lambda n: metal(n, .55)  # noqa: E731
if MODO == 'original':
    # A. 0 a 4,6: mira; silêncio; o dardo crava
    MUS.poe(braam('D1', 1.0), .0, .75)
    SECO.poe(tambor('D2'), .0, 1.0)
    MUS.poe(subida(.46, 'D4', 'D6'), .72, .65)
    bate(1.26, 1.15, 'D1', 2.2)
    coracao(2.3, 4.4, .55, .56)
    tema(2.6, escuro, 4.5, .5, 1)
    MUS.poe(subida(.5, 'D3', 'D5'), 4.08, .5)
    # B. 4,6 a 8,6: o estande. A marcha nasce
    marcha(4.62, 7.40, .72)
    tema(4.62, ct, 7.4, .60, 0)
    bate(7.54, .9, 'Bb1', 1.0)
    # C. 8,6 a 16,9: a sala. Quase nada, só ameaça
    MUS.poe(serras('D2', 8.0, 6, .012, 220, .6, .5, 5), 8.6, .55)
    MUS.poe(serras('A2', 7.6, 5, .012, 180, 1.2, .5, 4), 9.0, .32)
    coracao(8.7, 12.0, .55, .95)
    tema(8.9, escuro, 11.8, .42, 1, .75)
    MUS.poe(subida(.85, 'D3', 'D5'), 11.22, .55)
    bate(12.30, 1.05, 'D1', 1.6)
    MUS.poe(coro(('D3', 'A3', 'D4'), 1.5, .05), 12.30, .65)
    coracao(13.8, 15.6, .6, .62)
    MUS.poe(subida(.75, 'A3', 'D6'), 15.08, .6)
    bate(15.88, .95, 'Bb1', 1.1)
    MUS.poe(coro(('D3', 'F3', 'Bb3'), 1.0, .05), 15.88, .55)
    # D/E. 16,9 a 40,75: memórias; a música cala quando ele grita e volta no robô
    for a_, b_ in ((2016.95, 2019.4), (2023.05, 2024.2), (2029.45, 2031.3)):
        tema(a_, cx, b_, .62, 2, .5, eco=.3)
        marcha(a_, b_, .34, False)
    for t in (2019.45, 2023.05, 2024.25, 2026.15, 2029.45, 2031.35, 2036.25, 2038.95):
        bate(t, .55, 'D1', .7)
    for a_, b_ in ((2019.5, 2022.9), (2024.3, 2029.3), (2031.4, 2036.2), (2036.3, 2040.7)):
        t = a_
        while t < b_:
            SECO.poe(tambor('A1', .7), t, .55)
            t += .44
    MUS.poe(subida(1.2, 'D3', 'D6'), 2039.5, .65)
    # F. 25,95 a 34,5: prints, Sherex, soco
    marcha(25.98, 28.75, .62)
    tema(25.98, lambda n: cowbell(n, .28), 28.8, .42, 1)
    MUS.poe(subida(1.65, 'D2', 'D5'), 29.15, .70)
    for k, t in enumerate((30.0, 30.25, 30.5, 30.75)):
        SECO.poe(tambor(('D2', 'F2', 'A2', 'D3')[k], 1), t, .75)
    bate(30.77, .85, 'D1', 1.1)
    coracao(31.85, 33.0, .6, .45)
    MUS.poe(serras('D2', 1.4, 5, .012, 260, .2, .05, 6), 31.8, .5)
    bate(33.36, 1.15, 'D1', 1.3)
    # G. 34,55 a 37,8: cada grito guardado. Coro subindo
    MUS.poe(coro(('D3', 'A3'), 3.3, .7), 34.5, .60)
    MUS.poe(coro(('D4', 'F4', 'A4'), 2.2, 1.0), 35.6, .55)
    marcha(34.58, 37.5, .45, False)
    tema(34.58, ct, 37.5, .42, 0)
    MUS.poe(subida(.6, 'D4', 'D5'), 37.15, .4)
    # H. 37,8 a 42: o Claude apaga. A caixinha desacelera e morre
    t = 37.95
    for k, n in enumerate(('D5', 'A4', 'F4', 'Eb4', 'D4', 'A3', 'D4', 'C#4')):
        MUS.poe(sino(n, 2.0, .9), t, .62 * (1 - .07 * k))
        t += .27 + .045 * k
    MUS.poe(serras('D3', 2.9, 5, .010, 420, .8, .5), 37.9, .30)
    # 41,16 a 42,0: silêncio de verdade
    # I. 42 a 47,2: nenhuma máquina desligou
    for k, t in enumerate((42.55, 43.35, 44.10, 45.22, 45.95)):
        SECO.poe(tambor('D2', 1, 1.3), t, .70 + .09 * k)
        MUS.poe(metal(('D2', 'D2', 'F2', 'A2', 'Bb2')[k], 1.0), t, .50 + .06 * k)
        GRAVE.poe(grave808('D1', .6), t, .6)
    MUS.poe(serras('D2', 4.5, 6, .012, 240, 1.0, .1, 7), 42.1, .45)
    MUS.poe(subida(1.6, 'D2', 'D6'), 45.0, .85)
    bate(46.80, .9, 'D1', .5)
    # J. 47,2 a 53: o exército. Tudo aberto
    bate(47.22, 1.25, 'D1', 2.8)
    MUS.poe(coro(('D3', 'A3', 'D4', 'F4'), 2.6, .05), 47.22, .95)
    marcha(47.22, 52.95, 1.0)
    tema(47.22, mt, 52.9, .80, 0)
    tema(47.22, ct, 52.9, .42, 1)
    MUS.poe(coro(('Bb2', 'F3', 'Bb3', 'D4'), 3.0, .2), 49.8, .70)
    # K. 53 a 56,6: paciência
    coracao(53.1, 56.2, .6, .62)
    MUS.poe(coro(('D3', 'A3'), 3.3, .6), 53.0, .42)
    tema(53.1, escuro, 56.2, .50, 1, .75)
    # L. 56,6: "Soldados!"; rufo; silêncio; o exército responde
    bate(56.72, .9, 'D1', 1.0)
    t, k = 57.2, 0
    while t < 58.72:
        u = (t - 57.2) / 1.52
        SECO.poe(caixa(.35 + .6 * u, .13), t, .30 + .40 * u)
        t += .125
    MUS.poe(subida(1.5, 'D3', 'D6'), 57.24, .70)
    bate(58.97, 1.2, 'D1', .5)
    bate(59.22, 1.35, 'D1', 2.2)
    MUS.poe(coro(('D3', 'A3', 'D4', 'A4'), 1.4, .03), 59.22, .95)
    # M. 60,55 a 62,8: "Então encontrem ele"
    marcha(60.58, 62.75, .85)
    tema(60.58, mt, 62.7, .68, 0)
    # N. 62,8 a 67,2: o quarto; a tela vermelha; volta para o dardo
    MUS.poe(serras('D4', 1.5, 3, .006, 900, .3, .1), 62.9, .16)
    bate(64.46, 1.15, 'D1', 1.6)
    MUS.poe(serras('D2', 2.6, 6, .012, 260, .1, .05, 8), 64.5, .55)
    coracao(64.9, 66.6, .65, .42)
    MUS.poe(subida(1.1, 'D3', 'D6'), 66.08, .85)
else:
    import soundfile as _sf
    aka, _r = _sf.read(os.path.join(REC, 'exercito', 'tema-akatsuki.wav'))

    def trecho(t0, t1, de, g=1.0, entra=.02, sai=.08, corte=None):
        x = aka[int(de * SR):int((de + Z(t1) - Z(t0)) * SR)].copy()
        a, b = max(1, int(entra * SR)), max(1, int(sai * SR))
        x[:a] *= np.linspace(0, 1, a)[:, None]
        x[-b:] *= np.linspace(1, 0, b)[:, None]
        SECO.poe(filtro(x, corte) if corte else x, t0, g)
    trecho(0, 1.17, 4.35, 2.4, .01, .02)          # a mira, já com o tema
    trecho(1.26, 23.05, .96, 2.4, .01, .35)       # do dardo até a pausa natural do tema
    trecho(2023.05, 2040.75, 24.0, 2.6, .3, .05)  # as memórias
    trecho(25.95, 33.20, 40.7, 2.2, .01, .02)    # prints e Sherex; cala antes do soco
    trecho(33.37, 41.15, 75.0, 1.7, .01, 2.6)    # desmancha enquanto o Claude apaga
    trecho(42.00, 46.62, 46.63, 1.7, .6, .02)     # a fábrica
    trecho(46.80, 58.80, 51.45, 2.1, .01, .02)    # o exército: a parte cheia
    trecho(58.97, 62.80, 63.62, 2.3, .01, .25)    # a resposta e a ordem
    trecho(62.80, 64.40, 67.45, .9, .05, .02, 700)  # abafado, como se saísse do fone dele
    trecho(64.46, 67.60, 69.11, 2.1, .01, .03)
    for t, g in ((1.26, .8), (12.30, .6), (33.36, .9), (47.22, .7), (59.95, 1.0), (64.46, .9)):  # peso só nas viradas
        SECO.poe(tambor('D2', 1, 1.5), t, .9 * g)
        GRAVE.poe(desce(1.0), t, .8 * g)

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




def zumbe(t, d=.28, f0=180, f1=420, g=.2, pan=0.0):
    """Servo do robô."""
    x = t_(d)
    f = f0 + (f1 - f0) * np.sin(np.pi * x / d * .5)
    y = filtro(saw(f, x) * .5 + saw(f * 2.02, x) * .3, (300, 3800), 'band') * np.minimum(x / .02, 1) * np.clip((d - x) / .05, 0, 1)
    EFE.poe(est(y, pan), t, g)
    EFE_SALA.poe(est(y, pan), t, g * .3)


def crava(t, g=1.0, pan=0.0):
    """Ponta entrando na madeira: estalo, corpo e o cabo vibrando."""
    x = t_(.55)
    n = rng.normal(size=x.size)
    y = filtro(n, 1800, 'high') * np.exp(-x / .004) * 1.1 + np.tanh(3 * np.sin(2 * np.pi * np.cumsum(120 + 260 * np.exp(-x / .012)) / SR)) * np.exp(-x / .05) + .30 * np.sin(2 * np.pi * 212 * x) * np.sign(np.sin(2 * np.pi * 27 * x)) * np.exp(-x / .14)
    EFE.poe(est(y, pan), t, g)
    EFE_SALA.poe(est(y, pan), t, g * .45)


def tecla(t, g=.25):
    x = t_(.05)
    EFE.poe(est(filtro(rng.normal(size=x.size), (1500, 6500), 'band') * np.exp(-x / .007) + .4 * np.sin(2 * np.pi * rng.uniform(260, 340) * x) * np.exp(-x / .012), rng.uniform(-.3, .3)), t, g)


def bip(t, f=1200, d=.07, g=.2, pan=0.0):
    x = t_(d)
    EFE.poe(est(np.sign(np.sin(2 * np.pi * f * x)) * .4 * np.clip((d - x) / .01, 0, 1), pan), t, g)


def passo_tropa(t, g=1.0):
    """Milhares de pés de metal batendo quase juntos."""
    r = np.random.default_rng(int(t * 100))
    for k in range(16):
        fx(1417, t + abs(r.normal(0, .022)), -13 + r.uniform(-3, 2) + 20 * np.log10(g), pan=r.uniform(-.8, .8), semi=int(r.integers(-8, 0)), de=.5, ate=1.2, sala_=.35)
    SECO.poe(tambor('A1', 1, .9), t, .55 * g)
    fx(1061, t, -9 + 20 * np.log10(g), semi=-3, sala_=.5)


# fundos
for a, b, c, g in ((0, 8.6, (70, 500), -38), (8.6, 16.9, (60, 320), -40), (16.9, 22.45, (300, 2600), -40), (22.45, 25.95, (90, 700), -42), (25.95, 37.8, (80, 420), -38), (37.8, 41.1, (90, 500), -44), (42.0, 47.2, (50, 380), -33), (47.2, 62.8, (80, 900), -32), (62.8, 67.2, (90, 600), -42)):
    chao(a, b, c, g, int(a) + 1)
# 1. o dardo
zumbe(.02, .42, 140, 320, .30, .3)
fx(1424, .06, -8, semi=-4, pan=.3)
zumbe(.46, .22, 320, 640, .34, .3)
fx(1474, .72, -2, pan=.2)
fx(1495, 1.20, -6, ref='fim', ate=.5, some=.01)
crava(1.25, 1.15)
fx(2182, 1.25, -3, semi=-4, sala_=.4)
fx(190, 1.42, -13, de=1.4, ate=2.2, semi=4)
fx(1492, 2.16, -7)
for k, t in enumerate((2.55, 3.4)):  # os olhos do boneco
    fx(171, t, -15, semi=6 + k)
fx(1489, 4.55, -5)
# 2. o estande: os outros lançando
for t, p in ((5.25, -.6), (5.72, .5), (6.19, -.4), (6.66, .6), (7.25, -.5), (7.72, .4), (8.19, -.3)):
    zumbe(t - .12, .16, 300, 560, .14, p)
    crava(t + .42, .34, p)
fx(1474, 7.2, -6)
# 3. a sala
fx(2602, 8.62, -8, ate=.5, some=.2)
fx(1428, 8.64, -10, semi=-3)
fx(1400, 8.7, -10, semi=-9)
for t in (9.6, 10.4, 11.2, 13.9, 14.9, 15.9):
    zumbe(t - .1, .22, 120, 230, .13, .1)
for t in (10.70, 10.9):  # dedo na mesa
    fx(2182, t, -11, semi=2, pan=.2)
fx(1492, 12.18, -5)
fx(783, 12.28, -9, ate=1.6, some=.6, sala_=.3)
fx(1474, 13.65, -8)
fx(1489, 15.2, -6)
fx(176, 16.3, -9)
# 4. memórias: chiado de gravação velha e um clique em cada troca
t = 2016.92
while t < 2040.7:
    fx(2602, t, -27, ate=.35, some=.1, semi=int(rng.integers(-5, 5)), pan=float(rng.uniform(-.6, .6)))
    t += .55
for t in (2016.9, 2019.45, 2023.05, 2024.25, 2026.15, 2029.45, 2031.35, 2036.25, 2038.95, 2040.75):
    fx(1428, t, -9, semi=2)
    fx(176, t + .01, -10, semi=5)
for k in range(9):  # o pano da pipa batendo
    fx(1105, 2017.05 + k * .27, -17 + (k % 3), pan=.4, semi=2 + k % 3)
fx(1143, 2023.0, -2, ate=3.0, some=.6, semi=-2)  # jetpack
fx(1495, 2023.4, 0, semi=-5)
fx(788, 2023.3, -7, de=2.0, ate=4.0, some=.3)
fx(1489, 2026.0, -3, semi=2)
for k in range(10):  # a moto balançando lá em cima
    fx(190, 2029.6 + k * .42, -15, de=1.5, ate=1.8, semi=3 - k % 4)
for t in (2026.4, 2026.85, 2028.74, 2037.75, 2038.6):  # soco na mesa
    fx(2182, t, -4, semi=-3, sala_=.3)
    fx(1105, t + .01, -9)
# 6. telas, prints e o medidor
for k in range(9):
    fx(2602, 25.98 + k * .09, -12 - k * .5, ate=.25, some=.08, pan=(-1) ** k * .5)
for k in range(14):  # prints: clique de captura
    fx(176, 26.5 + k * .155, -13, pan=(-1) ** k * .6, semi=5 + k % 4)
fx(1492, 28.95, -5)
for k in range(22):
    bip(29.2 + k * .07, 420 + k * 42, .045, .16 + .004 * k)
for k, t in enumerate((30.0, 30.25, 30.5, 30.75)):
    fx(1424, t, -5 + k, semi=-2 + k)
for k in range(4):  # alarme de memória cheia
    bip(30.98 + k * .2, 1760, .10, .22)
zumbe(32.2, .9, 110, 260, .26, .2)
fx(2182, 33.35, 3, semi=-7, sala_=.5)
fx(2980, 33.35, 0, semi=-6, sala_=.5)
fx(1061, 33.36, 1, semi=-4, sala_=.5)
for k in range(4):
    fx(1105, 33.46 + k * .05, -10, pan=(-1) ** k * .4)
fx(1842, 33.52, -10, pan=-.3)
for k in range(10):
    fx(2602, 34.56 + k * .08, -11 - k * .3, ate=.25, some=.08, pan=(-1) ** k * .7)
# 7. a IA apaga
fx(1428, 37.8, -10)
for t in (39.65, 40.2, 40.6, 40.95):
    fx(2602, t, -11, ate=.3, some=.1, semi=-4)
fx(1424, 41.14, -6, semi=-9, sala_=.5)
# 8. a fábrica acorda
for k, t in enumerate((42.55, 43.35, 44.10, 45.22, 45.95)):
    for j in range(2):
        fx(1424, t + j * .10, -3 + k * .5, semi=-5 + j, pan=-.5 + j, sala_=.5)
        fx(2602, t + j * .10, -9, ate=.35, some=.1, pan=-.5 + j)
        zumbe(t + .1 + j * .1, .3, 130, 330, .24, -.5 + j)
    fx(2980, t + .02, -9, semi=-5, sala_=.5)
for k in range(9):  # solda
    fx(2602, 42.2 + k * .5, -17, ate=.4, some=.1, pan=float(rng.uniform(-.8, .8)), semi=4)
for j in range(8):
    fx(1424, 46.80 + j * .02, -6, semi=-6 + j % 4, pan=(-1) ** j * .7, sala_=.6)
fx(1061, 46.8, 0, sala_=.6)
# 9. o exército
fx(1492, 47.18, -2)
fx(2958, 47.3, -12, ate=3.0, some=1.2)
zumbe(50.2, .3, 200, 420, .24, -.3)
fx(1474, 50.52, -4, pan=-.3)
for k in range(4):
    crava(50.80 + .02 * k, .62, (-.4, .1, .5, -.7)[k])
for k in range(5):  # pelotão marchando
    fx(1417, 51.40 + k * .31, -1, pan=-.3 if k % 2 else .3, semi=-5 - k % 2, de=.5, ate=1.3, sala_=.5)
    fx(1975, 51.40 + k * .31, -8, ate=.8, some=.3, sala_=.4)
    passo_tropa(51.40 + k * .31, .5)
fx(1474, 53.0, -6)
for t in (53.3, 54.2, 55.0):
    zumbe(t, .22, 120, 230, .14)
fx(1492, 56.6, -4)
fx(1474, 58.80, -6)
passo_tropa(59.95, 1.8)
for j in range(8):
    fx(1424, 59.96 + j * .02, -7, semi=-4 + j % 4, pan=(-1) ** j * .7)
fx(2958, 59.5, -11, ate=2.2, some=1.0)
fx(1474, 60.55, -7)
for t in (61.6, 62.1, 62.6):
    passo_tropa(t, 1.1)
# 10. o quarto
fx(1428, 62.8, -9)
for k in range(13):
    tecla(62.92 + k * .115 + float(rng.uniform(-.03, .03)), .34)
fx(2602, 64.43, 0, ate=.6, some=.2)
fx(2594, 64.45, -3)
fx(783, 64.46, -5, ate=2.0, some=.8, sala_=.3)
fx(1492, 64.78, -6)
for k in range(4):  # ele treme
    fx(171, 65.6 + k * .24, -13, semi=4 + k)
fx(1495, 67.16, -2, ref='fim', ate=1.2, some=.01)

# =============================================================== VOZ E MIXAGEM


def ler(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(AQUI, 'voz', p), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)


v = filtro(ler('voz-final.mp3'), 70, 'high')
v = v + filtro(v, (2200, 5600), 'band') * .42 - filtro(v, (200, 400), 'band') * .14
v = compressor(v / np.sqrt((v ** 2)[np.abs(v).max(1) > .02].mean()) * 10 ** (-19 / 20), -22, 3.2, .004, .09, ganho=4.5)
VOZ.poe(v, 0)
n = int(D * SR)
voz = VOZ.x[:n]


def corte(x):
    return np.vstack([x, np.zeros((max(0, n - len(x)), 2))])[:n]


mus = corte(sala(MUS.x, 2.2, .30)) * .62 + corte(SECO.x) * .86
SIL = [(1.18, 1.25), (12.18, 12.29), (33.20, 33.35), (46.64, 46.79), (64.36, 64.45)]  # silêncios curtos antes das pancadas
p = [(0, 0)]
for a, b in SIL:
    a, b = Z(a), Z(b)
    p += [(a - .03, 0), (a, -55), (b - .005, -55), (b + .01, 0)]
c0 = Z(58.80)
p += [(c0 - .03, 0), (c0, -60), (c0 + 1.10, -60), (c0 + 1.16, 0)]  # o exército responde sozinho
p += [(Z(41.05), 0), (Z(41.18), -60), (Z(41.98), -60), (Z(42.02), 0)]  # o Claude parou de responder
p = sorted(p)
porta = curva(n, p + [(82.2, 0), (82.4, -30)])[:, None]
mus *= porta
gra = corte(GRAVE.x) * porta
efe = corte(EFE.x) + corte(sala(EFE_SALA.x, 1.9, .30)) * .5 * porta
if MODO == 'akatsuki':
    efe = efe * .78
chave = np.abs(voz).max(1)
meio = filtro(filtro(mus, 500, 'high'), 5200)
mus = compressor(mus - meio, -34, 1.35, .012, .22, chave) + compressor(meio, -36, 2.0, .010, .18, chave)
gra = compressor(gra, -34, 1.25, .015, .18, chave)
m2 = filtro(filtro(efe, 900, 'high'), 5200)
efe = compressor(efe - m2, -34, 1.25, .010, .14, chave) + compressor(m2, -36, 1.8, .006, .10, chave)
b = filtro(gra, 120)
gra = gra - b + b.mean(1, keepdims=True)
nivel = dict(mus=.19, gra=.17, efe=.25, voz=1.0)
partes = dict(mus=mus * nivel['mus'], gra=gra * nivel['gra'], efe=efe * nivel['efe'], voz=voz)
# o usuário quer a voz 5 dB acima do fundo enquanto fala: mede e acerta o fundo
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
fala = signal.fftconvolve((chave > .03).astype(float), np.ones(4410) / 4410, 'same') > .25
fundo = partes['mus'] + partes['gra'] + partes['efe']
dif = db(voz[fala]) - db(fundo[fala])
aj = np.clip(10 ** ((dif - 5.3) / 20), .3, 3)
for k in ('mus', 'gra', 'efe'):
    partes[k] = partes[k] * aj
fundo = fundo * aj
import soundfile as _s2
coro, _ = _s2.read(os.path.join(REC, 'exercito', 'coro.wav'))
i = int((Z(58.97) - .01) * SR)
partes['coro'] = np.zeros((n, 2))
partes['coro'][i:i + len(coro)] = coro[:n - i] * 2.4 * voz[fala].std() / coro.std()  # bem acima da voz do robô
print('voz acima do fundo, enquanto fala:', round(db(voz[fala]) - db(fundo[fala]), 1), 'dB (era', round(dif, 1), ')')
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
for a in range(0, 82, 4):
    s = slice(a * SR, (a + 4) * SR)
    print(a, {k: round(db(x[s])) for k, x in partes.items()})
