"""Instrumentos e efeitos feitos por código (numpy): trilha própria, sem licença de ninguém. Tudo em 44,1 kHz, estéreo."""
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def hz(nota):
    """'D1', 'C#5'... em hertz."""
    n = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'Bb': 10, 'B': 11}
    return 440 * 2 ** ((n[nota[:-1]] + 12 * (int(nota[-1]) + 1) - 69) / 12)


def filtro(x, f, tipo='low', ordem=2):
    f = np.clip(np.array(f, float), 20, SR / 2 - 200)
    return signal.sosfilt(signal.butter(ordem, f, tipo, fs=SR, output='sos'), x, axis=0)


def est(x, pan=0.0):
    """mono -> estéreo; pan de -1 a 1."""
    a = (pan + 1) * np.pi / 4
    return np.c_[x * np.cos(a), x * np.sin(a)] * 1.2


def saw(f, t, fase=0.0):
    """Serra sem serrilhado (PolyBLEP). f pode variar."""
    f = np.broadcast_to(f, t.shape)
    dt = f / SR
    p = (np.cumsum(dt) + fase) % 1
    y = 2 * p - 1
    a, b = p < dt, p > 1 - dt
    u = p[a] / dt[a]
    y[a] -= u + u - u * u - 1
    u = (p[b] - 1) / dt[b]
    y[b] -= u * u + u + u + 1
    return y


def ads(t, a, d, s=0.0, fim=.03):
    e = np.minimum(t / max(a, 1e-4), 1) * (s + (1 - s) * np.exp(-np.maximum(t - a, 0) / d))
    return e * np.clip((t[-1] - t) / fim, 0, 1)


def grave808(nota, d=1.4, escorrega=None, sujo=2.6):
    """O grave de trap: seno que cai no ataque, com saturação para aparecer até no celular."""
    t = t_(d)
    f = np.full_like(t, hz(nota))
    if escorrega:  # (nota final, segundo)
        k = np.clip((t - escorrega[1]) / .09, 0, 1)
        f = f * (hz(escorrega[0]) / hz(nota)) ** k
    f = f * (1 + 2.6 * np.exp(-t / .016))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    e = np.minimum(t / .002, 1) * np.exp(-np.maximum(t - .10, 0) / (d * .62)) * np.clip((d - t) / .05, 0, 1)
    y = np.tanh(x * e * sujo)
    y = y + .30 * np.tanh(filtro(y, (110, 1500), 'band') * 5) * e
    return est(y * .8)


def bumbo(f=1.0):
    t = t_(.38)
    x = np.sin(2 * np.pi * np.cumsum(46 + 150 * np.exp(-t / .022) + 400 * np.exp(-t / .003)) / SR) * np.exp(-t / .12)
    return est(np.tanh(x * 3.2) * .9 * f + filtro(rng.normal(size=t.size), 3000, 'high') * np.exp(-t / .003) * .25)


def caixa(f=1.0, d=.42):
    t = t_(d)
    n = rng.normal(size=(t.size, 2))
    corpo = est(np.sin(2 * np.pi * np.cumsum(185 + 90 * np.exp(-t / .01)) / SR) * np.exp(-t / .07))
    palmas = sum(np.where(t >= k, np.exp(-np.maximum(t - k, 0) / (.012 if k < .03 else .105)), 0) for k in (0, .011, .023, .034))
    return (corpo * .75 + filtro(n, (900, 9500), 'band') * palmas[:, None] * .55 + filtro(n, 5200, 'high') * np.exp(-t / .05)[:, None] * .35) * f


def chimbal(aberto=False, f=1.0, pan=.2):
    t = t_(.32 if aberto else .07)
    x = sum(np.sign(np.sin(2 * np.pi * h * t)) for h in (3273, 4891, 6331, 7909, 9241)) * .10 + rng.normal(size=t.size) * .45
    return est(filtro(x, 7600, 'high', 3) * np.exp(-t / (.11 if aberto else .017)) * f * .6, pan)


def serras(nota, d, n=5, det=.011, corte=1800, a=.02, sai=.12, abre=0.0):
    t = t_(d)
    f, L, Rr = hz(nota), 0, 0
    for k in range(n):
        g = 1 + det * (k - (n - 1) / 2) / n * 2
        s = saw(f * g * (1 + .0015 * np.sin(2 * np.pi * (4.6 + .3 * k) * t + k)), t, rng.random())
        p = k / (n - 1) if n > 1 else .5
        L, Rr = L + s * (1 - p * .7), Rr + s * (.3 + p * .7)
    x = np.c_[L, Rr] / n
    e = np.minimum(t / a, 1) * np.clip((d - t) / sai, 0, 1)
    y = filtro(x, corte)
    if abre:  # brilho que cresce
        y = y * (1 - (t / d)[:, None] ** 1.6) + filtro(x, corte * abre) * (t / d)[:, None] ** 1.6
    return y * e[:, None]


def cordas_curtas(nota, d=.17, f=1.0):
    x = serras(nota, d + .1, 6, .016, 3400, .004, .06) + serras(nota[:-1] + str(int(nota[-1]) - 1), d + .1, 4, .012, 1500, .004, .06) * .7
    return x * np.exp(-t_(d + .1) / .11)[:, None] * f * 1.5


def coro(notas, d, a=.35, f=1.0):
    """Coro 'aah': serras passando pelos formantes da voz."""
    x = sum(serras(n, d, 6, .020, 6000, a, .5) for n in notas) / len(notas)
    y = sum(filtro(x, (c * .88, c * 1.13), 'band') * g for c, g in ((690, 1.0), (1120, .75), (2650, .32), (3400, .18)))
    return (y * 3.4 + filtro(x, 420) * .25) * f


def braam(nota='D1', d=2.6, f=1.0):
    """Metal grave de trailer."""
    t = t_(d)
    q = int(nota[-1])
    ns = [nota, nota[:-1] + str(q + 1), {'D': 'A', 'Bb': 'F', 'A': 'E', 'G': 'D', 'C': 'G', 'F': 'C'}.get(nota[:-1], nota[:-1]) + str(q + 1), nota[:-1] + str(q + 2)]
    cai = 1 - .03 * np.exp(-t / .05) - .022 * np.clip((t - d * .55) / (d * .45), 0, 1)
    x = np.zeros((t.size, 2))
    for i, n in enumerate(ns):
        for s in range(4):
            x += est(saw(hz(n) * cai * (1 + .004 * (s - 1.5)), t, rng.random()), (s - 1.5) / 2) * (1, .9, .6, .55)[i]
    x = np.tanh(x * .42)
    k = np.exp(-((t - .12) / .42) ** 2)[:, None]
    y = filtro(x, 420) * .8 + filtro(x, 2600) * k * .9 + filtro(x, 900) * .45
    return np.tanh(y * 1.5) * (np.minimum(t / .018, 1) * np.exp(-np.maximum(t - .3, 0) / (d * .38)) * np.clip((d - t) / .2, 0, 1))[:, None] * f


def sino(nota, d=2.2, f=1.0, pan=0.0, escuro=False):
    t = t_(d)
    h = hz(nota)
    m = np.sin(2 * np.pi * h * 3.52 * t) * np.exp(-t / .16) * (1.6 if not escuro else .8)
    x = np.sin(2 * np.pi * h * t + m) * np.exp(-t / (d * .30)) + .35 * np.sin(2 * np.pi * h * 2.76 * t) * np.exp(-t / .28) + .25 * np.sin(2 * np.pi * h * .5 * t) * np.exp(-t / .6)
    return est(x * np.minimum(t / .002, 1) * np.clip((d - t) / .1, 0, 1) * .5 * f, pan)


def cowbell(nota, d=.30, f=1.0, pan=0.0):
    """O sino de metal do phonk, distorcido: é o que gruda no ouvido."""
    t = t_(d)
    h = hz(nota)
    x = np.sign(np.sin(2 * np.pi * h * t)) * .6 + np.sign(np.sin(2 * np.pi * h * 1.4983 * t)) * .42
    y = filtro(np.tanh(x * 2.2), (h * .85, min(h * 5.5, 9000)), 'band')
    return est(np.tanh(y * 1.6) * ads(t, .001, .11, .10) * .75 * f, pan)


def subida(d, f0='D3', f1='D5', f=1.0):
    """Riser: ruído que abre + serra que sobe, cortando seco no fim."""
    t = t_(d)
    u = t / d
    r = rng.normal(size=(t.size, 2))
    y = np.zeros((t.size, 2))
    bl = 2048
    z = None
    for i in range(0, t.size, bl):
        c = 400 * (9500 / 400) ** (u[i] ** 1.2)
        s = signal.butter(2, (c * .7, min(c * 1.5, 18000)), 'band', fs=SR, output='sos')
        z = np.zeros((s.shape[0], 2, 2)) if z is None else z
        y[i:i + bl], z = signal.sosfilt(s, r[i:i + bl], axis=0, zi=z)
    g = hz(f0) * (hz(f1) / hz(f0)) ** (u ** 1.5)
    s = sum(est(saw(g * k, t, rng.random()), p) for k, p in ((1, -.5), (1.006, .5), (1.5, 0))) / 3
    tr = .6 + .4 * np.sin(2 * np.pi * np.cumsum(4 + 16 * u ** 2) / SR)
    return (y * 1.3 * u[:, None] ** 1.6 + filtro(s, 2400) * (u ** 2 * tr)[:, None] * .7) * f


def desce(d=1.2, f=1.0):
    """Sub drop."""
    t = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(30 + 130 * np.exp(-t / (d * .28))) / SR)
    return est(np.tanh(x * 2) * np.exp(-t / (d * .5)) * np.clip((d - t) / .08, 0, 1) * f)


def tambor(nota='D2', f=1.0, d=1.1):
    """Taiko."""
    t = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(hz(nota) * (1 + 1.1 * np.exp(-t / .018))) / SR) * np.exp(-t / .24)
    n = filtro(rng.normal(size=(t.size, 2)), (180, 2400), 'band') * np.exp(-t / .035)[:, None]
    return (est(np.tanh(x * 2.4)) * .8 + n * .7) * f


def sala(x, d=2.2, molhado=.3, escuro=5200):
    """Reverberação: resposta de impulso de ruído que escurece com o tempo."""
    t = t_(d)
    ir = rng.normal(size=(t.size, 2)) * np.exp(-t / (d / 6.2))[:, None]
    ir = filtro(ir * .5 + filtro(ir, 1600) * np.minimum(t / .25, 1)[:, None], escuro)
    ir[:int(.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    y = np.c_[signal.fftconvolve(x[:, 0], ir[:, 0]), signal.fftconvolve(x[:, 1], ir[:, 1])]
    y[:len(x)] += x / max(molhado, 1e-6) * 1.0
    return y * molhado


class Faixa:
    def __init__(s, d):
        s.x = np.zeros((int(d * SR) + SR * 8, 2), np.float64)

    def poe(s, y, t, g=1.0):
        i = int(round(t * SR))
        if i < 0:
            y, i = y[-i:], 0
        n = min(len(y), len(s.x) - i)
        if n > 0:
            s.x[i:i + n] += y[:n] * g


def curva(n, pontos):
    """[(segundo, dB)] -> ganho por amostra."""
    p = np.array(pontos, float)
    return 10 ** (np.interp(np.arange(n) / SR, p[:, 0], p[:, 1]) / 20)


def compressor(x, limiar=-18, razao=3, at=.005, so=.12, chave=None, ganho=0.0):
    """Compressor simples; com chave, é o recuo (ducking) comandado por outra faixa."""
    k = np.abs(chave if chave is not None else x)
    k = k.max(1) if k.ndim > 1 else k
    bl = 64
    m = np.maximum.reduceat(k, np.arange(0, len(k), bl))
    e = np.zeros_like(m)
    a, r = np.exp(-bl / SR / at), np.exp(-bl / SR / so)
    v = 0.0
    for i, q in enumerate(m):
        v = a * v + (1 - a) * q if q > v else r * v + (1 - r) * q
        e[i] = v
    db = 20 * np.log10(e + 1e-9)
    g = -np.maximum(0, db - limiar) * (1 - 1 / razao)
    g = np.interp(np.arange(len(x)), np.arange(len(m)) * bl, g)
    return x * 10 ** ((g + ganho) / 20)[:, None]
