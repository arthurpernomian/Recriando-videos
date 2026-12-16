"""Boneco por partes: desenha a ATUAÇÃO de cada personagem, quadro a quadro, numa sequência de PNGs para o cartão do Blender.

  python atuar.py ELENCO.py PALAVRAS.csv PASTA_DOS_PNGS RECURSOS [--so nome,nome] [--escala .7]

O ELENCO.py tem FICHAS (as peças de cada um) e ATORES (nome do boneco na cena -> o que ele faz, segundo a segundo).
Sai em RECURSOS/atuacao/<nome>/0001.png (o número é o quadro do vídeo). O kit.boneco usa a sequência quando ela existe.
Tudo que se mexe passa por uma mola: chega em 2 a 3 quadros, passa um pouco do ponto e volta.
Esquerda = esquerda de quem olha.
"""
import argparse
import csv
import json
import math
import os
import random
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partes  # noqa: E402

QPS = 30
W, H, OX, OY = 1900, 2080, 950, 720  # com folga: quepe, coque e braço erguido nunca encostam na borda
# a tela do boneco; (OX, OY) = onde fica o ponto (0, 0)
PRETO = (22, 20, 20)
TRACO, MEMBRO = 15, 29

# cara: abertura dos olhos (esq, dir), susto (0 a 1), modo, sobrancelhas (fora, dentro) esq e dir, boca, pupila, extra
CARAS = {
    'neutro': ((.8, .8), 0, '', (0, 4), (0, 4), 'reta', (0, 0), ''),
    'confiante': ((.8, 1), 0, '', (2, 8), (-22, -26), 'lado', (0, 0), ''),
    'sorriso': ((1, 1), 0, '', (-8, -12), (-8, -12), 'sorriso', (0, 0), ''),
    'deboche': ((.45, .45), 0, '', (6, 8), (-24, -16), 'lado', (6, 0), ''),
    'tedio': ((.42, .42), 0, '', (4, 8), (4, 8), 'reta', (0, 0), ''),
    'revira': ((1, 1), .62, '', (-8, -16), (-8, -16), 'reta', (0, -24), ''),
    'serio': ((.6, .6), 0, '', (-6, 16), (-6, 16), 'reta', (0, 0), ''),
    'desconfiado': ((.5, .62), 0, '', (-4, 16), (-28, -10), 'torta', (-8, 0), ''),
    'bravo': ((.75, .75), 0, '', (-28, 24), (-28, 24), 'dentes', (0, 0), ''),
    'grito': ((1, 1), 0, 'aperto', (-26, 18), (-26, 18), 'grito', (0, 0), ''),
    'berro': ((.8, .8), 0, '', (-30, 26), (-30, 26), 'gritodentes', (0, 0), ''),
    'nervoso': ((1, 1), .12, '', (10, -20), (10, -20), 'onda', (0, 0), 'gota'),
    'amarelo': ((1, 1), .1, '', (12, -18), (12, -18), 'sorrisodentes', (10, 0), 'gota'),
    'riso': ((1, 1), 0, 'arco', (-16, -22), (-16, -22), 'riso', (0, 0), ''),
    'susto': ((1, 1), 1, '', (-24, -44), (-24, -44), 'o', (0, 0), 'riscos'),
    'espanto': ((1, 1), .85, '', (-18, -36), (-18, -36), 'o', (0, 0), ''),
    'confuso': ((1, .7), .25, '', (-32, -40), (2, 16), 'torta', (4, -12), ''),
    'triste': ((.7, .7), 0, '', (14, -14), (14, -14), 'triste', (0, 6), ''),
    'sorrateiro': ((.5, .5), 0, '', (-12, 10), (-12, 10), 'lado', (14, 0), ''),
    'dormindo': ((1, 1), 0, 'sono', (0, 0), (0, 0), 'mini', (0, 0), ''),
}
# braço: (mão x para fora, mão y, cotovelo para fora, cotovelo para baixo, por cima do corpo?)
BRACOS = {
    'solto': (214, 705, 40, 0, 0), 'quadril': (140, 660, 125, 10, 0), 'bolso': (70, 655, 190, 20, 1), 'cima': (262, 170, 70, 40, 0),
    'aberto': (345, 520, 10, 56, 0), 'ombros': (296, 490, 22, 90, 0), 'aponta': (372, 330, 20, 56, 0), 'apontacima': (250, 110, 80, 60, 0),
    'psiu': (-12, 352, 260, 110, 1), 'cabeca': (225, 180, 170, 30, 0), 'cruzado': (-66, 570, 160, 90, 1), 'caneca': (-44, 400, 260, 150, 1),
    'copo': (170, 610, 120, 60, 1), 'papel': (40, 600, 170, 70, 1), 'susto': (236, 400, 80, 80, 0), 'boca': (50, 372, 230, 110, 1),
    'conta': (256, 410, 70, 100, 0), 'puxado': (470, 450, 0, 30, 0), 'joelho': (100, 690, 150, 20, 1),
    'olho': (30, 250, 330, 80, 1), 'frente': (262, 585, 50, 70, 0),
    'come': (74, 352, 250, 130, 1), 'come_baixo': (112, 452, 220, 90, 1),  # segura a comida com as duas mãos, na boca ou no peito
    'puxa1': (205, 350, 120, 120, 1), 'puxa2': (330, 318, 60, 110, 1), 'puxa3': (452, 268, 10, 80, 1),  # afasta a comida da boca
    'barriga': (70, 590, 230, 40, 1), 'empurra': (300, 455, 60, 70, 1), 'coracao': (28, 500, 230, 60, 1),
}
GESTOS_FALA = ['aberto', 'conta', 'frente', 'ombros', 'aberto', 'quadril']
SEGURA = ('copo', 'papel', 'caneca', 'olho', 'puxado', 'come', 'come_baixo', 'puxa1', 'puxa2', 'puxa3', 'barriga', 'empurra', 'coracao')
NUM = ['bx', 'by', 'lean', 'hx', 'hy', 'hr', 'giro', 'ox', 'oy',
       'lmx', 'lmy', 'lcx', 'lcy', 'rmx', 'rmy', 'rcx', 'rcy', 'lpx', 'lpy', 'ljx', 'ljy', 'rpx', 'rpy', 'rjx', 'rjy',
       'ae', 'ad', 'susto', 'sef', 'sed', 'sdf', 'sdd', 'px', 'py']
RAPIDO = set(NUM[25:])
PERNAS = {  # pé (para fora, y), joelho (para fora, para baixo)
    'pe': (66, 1262, 6, 0), 'cadeira': (150, 1060, 92, -70), 'saco': (40, 900, 0, 0), 'soltas': (90, 1130, 40, 10), 'carro': (90, 930, 40, 0),
}


# ------------------------------------------------------------------ roteiro -> alvo de cada quadro
def ler_palavras(p):
    with open(p, encoding='utf-8') as f:
        return [(r['palavra'], float(r['inicio']), float(r['fim'])) for r in csv.DictReader(f)]


def bocas_da_fala(palavras, trechos):
    """Uma forma de boca por sílaba: abre na vogal e fecha no fim. [(segundo, forma)]"""
    vogais, out = 'aeiouáéíóúâêôãõà', []
    for p, a, b in palavras:
        if not any(x - .02 <= a < y for x, y in trechos):
            continue
        s = p.lower()
        vog = [c for i, c in enumerate(s) if c in vogais and not (i and s[i - 1] in vogais)] or ['e']
        d = (b - a) / len(vog)
        for i, v in enumerate(vog):
            forma = 'A' if v in 'aáâãà' else 'O' if v in 'oóôõuú' else 'E'
            out += [(a + i * d, forma), (a + (i + .62) * d, 'F' if d > .16 else 'E')]
        out.append((b, 'F'))
    return out


def em(lista, t):
    """Último item de [(segundo, ...)] que já começou."""
    r = None
    for x in lista:
        if x[0] > t + 1e-6:
            break
        r = x
    return r


class Ator:
    def __init__(s, nome, d, fichas, palavras):
        s.nome, s.d, s.f = nome, d, fichas[d['quem']]
        r = random.Random(nome)
        s.fase = r.uniform(0, 6.28)
        s.roteiro = sorted(d['roteiro'], key=lambda x: x[0])
        s.fala = d.get('fala', [])
        s.bocas = bocas_da_fala(palavras, s.fala)
        ini, fim = d['aparece'][0][0], d['aparece'][-1][1]
        # batidas: pequenas mudanças de cabeça, sobrancelha e braço; mais rápidas em quem fala
        s.batidas, t, k = [], ini - .5, 0
        while t < fim + .3:
            fala = any(a - .1 <= t <= b for a, b in s.fala)
            v = 1.0 if fala else .6
            s.batidas.append((t, dict(hr=r.uniform(-8, 8) * v, hx=r.uniform(-16, 16) * v, hy=r.uniform(-10, 8) * v, lean=r.uniform(-3, 3) * v,
                                      sob=r.uniform(-14, 6) * v, olho=r.choice((-9, 0, 0, 9)), px=r.uniform(-16, 16) * v, py=r.uniform(-18, 18) * v,
                                      g=(GESTOS_FALA[(k + r.randrange(2)) % 6], GESTOS_FALA[(k * 2 + 1) % 6]) if fala else None)))
            t += r.uniform(.36, .52) if fala else r.uniform(.5, .95)
            k += 1
        s.piscadas, t = [], ini + r.uniform(.5, 1.6)
        while t < fim:
            s.piscadas.append(t)
            t += r.uniform(1.8, 3.6)

    def alvo(s, t):
        """Devolve (números para a mola, coisas sem meio-termo)."""
        x = em(s.roteiro, t) or s.roteiro[0]
        op = {}
        for y in s.roteiro:  # o que não muda continua valendo
            if y[0] <= t + 1e-6 or y is s.roteiro[0]:
                op.update(y[2] if len(y) > 2 else {})
        (ae, ad), susto, modo, (sef, sed), (sdf, sdd), boca, (px, py), extra = CARAS[x[1]]
        b = (em(s.batidas, t) or s.batidas[0])[1]
        fala = any(a - .1 <= t <= f for a, f in s.fala)
        v = op.get('vivo', 1)
        resp = math.sin(2 * math.pi * t / op.get('respira', 2.3) + s.fase)
        n = dict.fromkeys(NUM, 0.0)
        n['by'] = 7 * resp * v
        n['bx'] = 6 * math.sin(2 * math.pi * t / 3.1 + s.fase * 2) * v
        n['lean'] = b['lean'] * v + op.get('lean', 0)
        cab = op.get('cabeca') or (0, 0, 0)
        n['hx'] = b['hx'] * v + cab[0]
        n['hy'] = (b['hy'] + 5 * math.sin(2 * math.pi * t / 2.3 + s.fase - .9)) * v + cab[1]
        n['hr'] = b['hr'] * v + cab[2]
        n['giro'], (n['ox'], n['oy']) = op.get('giro', 0), op.get('desloca', (0, 0))
        g = [op.get('e', 'solto'), op.get('d', 'solto')]
        if fala and b['g']:
            g = [b['g'][i] if op.get('ed'[i] + '_livre', True) and g[i] not in SEGURA else g[i] for i in (0, 1)]
        frente = []
        for lado, q, p in (('l', -1, g[0]), ('r', 1, g[1])):
            mx, my, cx, cy, fr = BRACOS[p]
            al = s.f.get('alcance', 1) if mx > 100 else 1  # braço mais comprido nos fortes
            n[lado + 'mx'], n[lado + 'my'] = q * mx * al + b['px'] * v, my + b['py'] * v + 4 * resp * v
            n[lado + 'cx'], n[lado + 'cy'] = q * cx, cy
            frente.append(fr)
        P = PERNAS[op.get('pernas', 'pe')]
        for lado, q in (('l', -1), ('r', 1)):
            n[lado + 'px'], n[lado + 'py'], n[lado + 'jx'], n[lado + 'jy'] = q * P[0], P[1], q * P[2], P[3]
        an = op.get('anda')
        if an:  # passos: o pé sobe e vai para a frente; o corpo sobe e desce
            w = 2 * math.pi * t / an
            for lado, q in (('l', 0), ('r', math.pi)):
                n[lado + 'px'] += 46 * math.cos(w + q)
                n[lado + 'py'] -= max(0, 62 * math.sin(w + q))
                n[lado + 'jx'] += 30 * max(0, math.sin(w + q))
            n['by'] -= 12 * abs(math.sin(w))
            n['lean'] += 3 * math.sin(w)
            n['lmy'] += 26 * math.sin(w)
            n['rmy'] -= 26 * math.sin(w)
        if op.get('debate'):  # pernas se debatendo
            w = 2 * math.pi * t / .34
            for lado, q in (('l', 0), ('r', 2.2)):
                n[lado + 'px'] += 80 * math.sin(w + q)
                n[lado + 'py'] -= 70 * max(0, math.cos(w + q))
            n['hr'] += 9 * math.sin(w * .8)
        if op.get('boia'):
            w = 2 * math.pi * t / 1.5
            n['oy'] += 16 * math.sin(w)
            n['giro'] += 5 * math.sin(w * .7)
            n['lpx'] += 45 * math.sin(w * .8)
            n['rpx'] += 45 * math.sin(w * .8 + 1.4)
        if op.get('treme'):
            k = round(t * QPS)
            n['hx'] += (9, -9, 5, -7)[k % 4] * op['treme']
            n['hr'] += (3, -3)[k % 2] * op['treme']
            n['bx'] += (4, -4)[k // 2 % 2] * op['treme']
        if op.get('nega'):  # "não" com a cabeça
            n['hx'] += 22 * math.sin(2 * math.pi * t / .36)
        for p in s.d.get('pulos', ()):
            if 0 <= t - p < .24:
                n['oy'] -= 90 * math.sin((t - p) / .24 * math.pi)
        n['px'], n['py'] = op.get('olhar') or (px + b['olho'] * v, py)
        k = b['sob'] * v
        n['sef'], n['sed'], n['sdf'], n['sdd'] = sef + k, sed + k, sdf + k * .6, sdd + k * .6
        n['ae'], n['ad'], n['susto'] = ae, ad, susto
        if fala:
            f = em(s.bocas, t)
            boca = f[1] if f else boca
        return n, dict(modo=modo, boca=op.get('boca') or boca, extra=extra, frente=frente, props=op.get('props', {}), cara=x[1],
                       pernas=op.get('pernas', 'pe'), braco=op.get('braco', (1, 1)), saco=op.get('saco'))

    def quadros(s):
        """Roda a mola e devolve [(quadro, números, coisas)] só dos trechos em que aparece."""
        out = []
        for a, b in s.d['aparece']:
            q0, q1 = max(1, math.floor(a * QPS)), math.ceil(b * QPS) + 3
            est, vel, antes = None, dict.fromkeys(NUM, 0.0), None
            for q in range(q0 - 12, q1 + 1):
                t = (q - 1) / QPS
                n, c = s.alvo(t)
                est = est or dict(n)
                for k in NUM:
                    if k == 'oy':
                        est[k] = n[k]
                        continue
                    w, z = (46, .72) if k in RAPIDO else (30, .5) if k[1:] in ('mx', 'my', 'cx', 'cy') else (22, .5)
                    for _ in range(4):
                        vel[k] += (w * w * (n[k] - est[k]) - 2 * z * w * vel[k]) / QPS / 4
                        est[k] += vel[k] / QPS / 4
                e = dict(est)
                p = next((round((t - p) * QPS) for p in s.piscadas if -.001 <= t - p < 3.5 / QPS), None)
                if c['modo'] == '' and p is not None:
                    e['ae'] = e['ad'] = (.35, 0, .1, .6)[min(3, p)]
                cara = c['cara']
                if antes and antes != cara:  # um quadro do meio entre duas caras
                    e['ae'], e['ad'] = min(e['ae'], .3), min(e['ad'], .3)
                    c['modo'] = ''
                antes = cara
                if q >= q0:
                    out.append((q, e, c))
        return out


# ------------------------------------------------------------------ desenho
def rot(g):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def mover(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])


class Pincel:
    """Desenha em BGRA já multiplicado pelo alfa; pontos na unidade do boneco."""

    def __init__(s, e):
        s.e = e
        s.im = np.zeros((round(H * e), round(W * e), 4), np.uint8)
        s.base = np.diag([e, e, 1.0]) @ mover(OX, OY)

    def p(s, pts, M):
        a = np.c_[np.array(pts, float), np.ones(len(pts))] @ (s.base @ M).T
        return np.round(a[:, :2] * 16).astype(np.int32)

    def cheio(s, pts, M, cor=PRETO):
        cv2.fillPoly(s.im, [s.p(pts, M)], (*cor, 255), cv2.LINE_AA, 4)

    def linha(s, pts, M, t=TRACO, cor=PRETO, fecha=False):
        a = s.p(pts, M)
        tt = max(1, round(t * s.e))
        cv2.polylines(s.im, [a], fecha, (*cor, 255), tt, cv2.LINE_AA, 4)
        for x in (a[0], a[-1]):
            cv2.circle(s.im, (int(x[0]), int(x[1])), round(tt * 8), (*cor, 255), -1, cv2.LINE_AA, 4)

    def forma(s, pts, M, cor, t=TRACO):
        s.cheio(pts, M, cor)
        s.linha(pts, M, t, fecha=True)

    def peca(s, im, ancora, M):
        """Cola uma imagem (2 pixels por unidade)."""
        A = s.base @ M @ np.array([[.5, 0, -ancora[0]], [0, .5, -ancora[1]], [0, 0, 1.0]])
        h, w = im.shape[:2]
        q = np.array([(0, 0, 1), (w, 0, 1), (0, h, 1), (w, h, 1)]) @ A.T  # só o pedaço que a peça ocupa (bem mais rápido)
        x0, y0 = np.maximum(0, np.floor(q[:, :2].min(0)).astype(int) - 2)
        x1, y1 = np.minimum((s.im.shape[1], s.im.shape[0]), np.ceil(q[:, :2].max(0)).astype(int) + 2)
        if x1 <= x0 or y1 <= y0:
            return
        B = A[:2].copy()
        B[:, 2] -= (x0, y0)
        f = cv2.warpAffine(im, B, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if s.e < 1 else cv2.INTER_LINEAR).astype(np.uint16)
        c = np.s_[y0:y1, x0:x1]
        s.im[c] = np.minimum(255, f + s.im[c].astype(np.uint16) * (255 - f[..., 3:4]) // 255).astype(np.uint8)


def oval(x, y, rx, ry, a=0, b=360, n=28):
    return [(x + rx * math.cos(math.radians(a + (b - a) * i / n)), y + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def curva(a, c, b, n=16):
    m = (2 * c[0] - (a[0] + b[0]) / 2, 2 * c[1] - (a[1] + b[1]) / 2)
    return [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1]) for u in (i / n for i in range(n + 1))]


BRILHO = (92, 84, 84)
BR, LING, DENTE = (251, 250, 247), (92, 84, 226), (246, 250, 252)


def dentes(d, pts, M, x0, x1, y0, y1, n):
    d.forma(pts, M, DENTE, 12)
    ym = (y0 + y1) / 2
    d.linha([(x0 + 8, ym), (x1 - 8, ym)], M, 6)
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        f = math.sqrt(max(0, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)) * .42 * (y1 - y0)
        d.linha([(x, ym - f), (x, ym + f)], M, 6)


def boca(d, b, M, y=96):
    if b in ('reta', 'F'):
        d.linha([(-30, y), (30, y)], M, 13)
    elif b == 'mini':
        d.linha([(-16, y), (16, y)], M, 12)
    elif b == 'lado':
        d.linha(curva((-40, y + 4), (14, y + 10), (54, y - 16)), M, 13)
    elif b == 'sorriso':
        d.linha(curva((-58, y - 12), (0, y + 24), (58, y - 12)), M, 13)
    elif b == 'triste':
        d.linha(curva((-40, y + 14), (0, y - 10), (40, y + 14)), M, 13)
    elif b == 'torta':
        d.linha([(-38, y + 8), (6, y - 4), (46, y + 10)], M, 13)
    elif b == 'onda':
        d.linha([(-58 + i * 4, y + 9 * math.sin(i * .72)) for i in range(30)], M, 12)
    elif b == 'o':
        d.cheio(oval(0, y + 6, 24, 30), M)
    elif b == 'O':
        d.cheio(oval(0, y + 4, 27, 25), M)
        d.cheio(oval(0, y + 16, 14, 9), M, LING)
    elif b == 'E':
        d.forma(oval(0, y, 46, 19), M, DENTE, 12)
        d.linha([(-40, y), (40, y)], M, 5)
    elif b == 'A':
        d.cheio(oval(0, y - 22, 52, 60, 0, 180), M)
        d.cheio([(-40, y - 16), (40, y - 16), (36, y - 5), (-36, y - 5)], M, DENTE)
        d.cheio(oval(0, y + 20, 26, 12), M, LING)
    elif b == 'riso':
        d.cheio(oval(0, y - 34, 80, 86, 0, 180), M)
        d.cheio([(-64, y - 27), (64, y - 27), (57, y - 12), (-57, y - 12)], M, DENTE)
        d.cheio(oval(0, y + 28, 42, 17), M, LING)
    elif b == 'grito':
        d.cheio(oval(0, y + 2, 74, 62), M)
        d.cheio(oval(0, y + 36, 42, 21), M, LING)
    elif b == 'gritoE':  # grito na letra E: boca esticada para os lados, dentes de cima
        d.cheio(oval(0, y + 2, 88, 42), M)
        d.cheio([(-66, y - 25), (66, y - 25), (58, y - 8), (-58, y - 8)], M, DENTE)
        d.cheio(oval(0, y + 26, 46, 14), M, LING)
    elif b == 'gritoO':  # grito na letra O
        d.cheio(oval(0, y + 4, 50, 62), M)
        d.cheio(oval(0, y + 42, 28, 18), M, LING)
    elif b == 'gritoF':
        d.cheio(oval(0, y + 2, 52, 17), M)
    elif b == 'gritodentes':
        dentes(d, oval(0, y + 4, 78, 54), M, -78, 78, y - 50, y + 58, 5)
    elif b == 'dentes':
        dentes(d, oval(0, y, 70, 33), M, -70, 70, y - 33, y + 33, 5)
    elif b == 'sorrisodentes':
        d.forma(curva((-70, y - 18), (0, y - 2), (70, y - 18)) + curva((70, y - 18), (0, y + 46), (-70, y - 18)), M, DENTE, 12)
        for k in (-36, 0, 36):
            d.linha([(k, y - 10), (k, y + 28 - abs(k) * .3)], M, 6)


def rosto(d, n, c, M, f):
    ex, ey = f.get('olhos', (74, 18))  # nos óculos, o centro da lente
    s = max(0, n['susto'])
    px, py = n['px'], n['py']
    for q, ab, fo, de in ((-1, n['ae'], n['sef'], n['sed']), (1, n['ad'], n['sdf'], n['sdd'])):
        x, y = q * ex, ey
        if c['modo'] == 'arco':
            d.linha(oval(x, y + 16, 38, 34, 192, 348), M, 15)
        elif c['modo'] == 'sono':
            d.linha(oval(x, y - 8, 34, 16, 12, 168), M, 14)
        elif c['modo'] == 'aperto':
            d.linha([(x + q * 38, y - 26), (x - q * 30, y), (x + q * 38, y + 26)], M, 15)
        elif ab < .16:
            d.linha([(x - 34, y + 4), (x + 34, y + 4)], M, 14)
        else:
            if s > .3:
                d.forma(oval(x, y, 32 + 20 * s, 34 + 22 * s), M, BR, 12)
                d.cheio(oval(x + px * .9, y + py, 17 - 4 * s, 19 - 5 * s), M)
            else:
                d.cheio(oval(x + px, y + py * .5 + 2, 18 + 10 * s, 26 + 10 * s), M)
            if ab < .9:  # pálpebra: tampa o alto do olho com a cor da pele e fecha com um traço
                r = (56 * s + 8) if s > .3 else 30
                yl = y - r + (1 - ab) * 2 * r * .82
                d.cheio([(x - r - 10, y - r - 10), (x + r + 10, y - r - 10), (x + r + 10, yl), (x - r - 10, yl)], M, (244, 247, 250) if f.get('textura') or f.get('volume') else BR)
                d.linha([(x - 36, yl), (x + 36, yl)], M, 13)
        sb = ey - 68 - f.get('sobe_sob', 0)
        d.linha(curva((x + q * 42, sb + fo), (x + q * 4, sb - 8 + (fo + de) / 2), (x - q * 36, sb + de)), M, 18)
    boca(d, c['boca'], M)
    if c['extra'] == 'gota':
        d.forma([(-146, -50), (-168, -4), (-160, 16), (-146, 22), (-132, 16), (-124, -4)], M, (245, 205, 130), 9)
    if c['extra'] == 'riscos':
        for a in (222, 246, 294, 318):
            k = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            d.linha([(290 * k[0], 290 * k[1]), (346 * k[0], 346 * k[1])], M, 14, BR)


def desenhar(n, c, f, pecas, e):
    d = Pincel(e)
    MEMBRO = f.get('membro', 29)  # grossura de braço e perna: personagem forte usa 40 a 46
    G = mover(n['ox'], n['oy']) @ mover(0, 700) @ rot(n['giro']) @ mover(0, -700)
    Ti = mover(n['bx'], n['by']) @ mover(0, 740) @ rot(n['lean']) @ mover(0, -740)  # tronco, no espaço do corpo
    k = f.get('forte', 1) if c['pernas'] == 'pe' else 1  # corpo mais cheio e pernas mais curtas
    if k != 1:
        Ti = mover(0, 740 + 400 * (k - 1)) @ np.diag([k, k, 1.0]) @ mover(0, -740) @ Ti
    T = G @ Ti

    def pt(x, y):
        return tuple((Ti @ np.array([x, y, 1.0]))[:2])

    def braco(lado, q):
        o, m = pt(q * f.get('ombro_x', 108), f.get('ombro_y', 470)), pt(n[lado + 'mx'], n[lado + 'my'])
        k = ((o[0] + m[0]) / 2 + n[lado + 'cx'] * .5, (o[1] + m[1]) / 2 + n[lado + 'cy'] * .5)
        nome = c['props'].get('e' if q < 0 else 'd')
        if nome:
            im, anc = pecas[nome]
            dx, dy, g = f.get('pega', {}).get(nome, (0, 0, 0))
            d.peca(im, anc, G @ mover(m[0] + dx, m[1] + dy) @ rot(g + n['lean'] * 2 + (n[lado + 'mx'] - q * 120) * .03))
        d.linha(curva(o, k, m), G, MEMBRO)
        d.cheio(oval(m[0], m[1], MEMBRO * .95, MEMBRO * .95), G)
        if f.get('textura'):  # brilho no braço e na mão: dá volume
            d.linha([(x - 6, y - 5) for x, y in curva(o, k, m)], G, MEMBRO * .21, BRILHO)
            d.cheio(oval(m[0] - 8, m[1] - 8, 8, 7), G, BRILHO)

    if c['pernas'] != 'saco':
        for lado, q in (('l', -1), ('r', 1)):
            o, p = pt(q * f.get('perna_x', 58), f.get('quadril', 740) - 20), (n[lado + 'px'], n[lado + 'py'])
            k = ((o[0] + p[0]) / 2 + n[lado + 'jx'], (o[1] + p[1]) / 2 + n[lado + 'jy'])
            d.linha(curva(o, k, p), G, MEMBRO)
            d.linha([p, (p[0] + q * 34, p[1] + 5)], G, MEMBRO)
            if f.get('textura'):
                d.linha([(x - 6, y) for x, y in curva(o, k, p)], G, MEMBRO * .21, BRILHO)
    for i, (lado, q) in enumerate((('l', -1), ('r', 1))):
        if c['braco'][i] and not c['frente'][i]:
            braco(lado, q)
    d.peca(pecas['tronco'], (pecas['meio'], 40), T @ mover(0, 378))
    if c['saco']:
        tipo, cor = c['saco']
        B = G @ mover(n['bx'] * .4, 0)
        if tipo == 'sentado':
            d.forma([(-250, 900), (-235, 730), (-160, 650), (160, 650), (235, 730), (250, 900), (160, 940), (-160, 940)], B, cor[::-1])
            if f.get('textura'):  # gomos do saco de dormir: claro em cima, escuro embaixo
                for y, (a, z) in enumerate(((.0, .25), (.25, .5), (.5, .75), (.75, 1.0))):
                    la, lz = 172 + 66 * min(1, a * 1.5), 172 + 66 * min(1, z * 1.5)
                    ya, yz = 662 + a * 262, 662 + z * 262
                    for t, kk in ((0, 1.22), (.45, .95), (.75, .68)):
                        y1 = ya + (yz - ya) * t
                        d.cheio([(-la, y1), (la, y1), (lz, yz), (-lz, yz)], B, tuple(min(255, int(v * kk * (1 - .12 * y))) for v in cor[::-1]))
                    if y:
                        d.linha([(-la, ya), (la, ya)], B, 4, tuple(int(v * .42) for v in cor[::-1]))
            d.linha([(0, 668), (0, 925)], B, 9)
            if f.get('textura'):
                for y in range(676, 924, 14):
                    d.linha([(-3, y), (3, y)], B, 4, (150, 160, 165))
        else:
            d.forma(oval(0, 760, 205, 190, 180, 360) + oval(0, 1090, 205, 170, 0, 180), B, cor[::-1])
            d.linha([(0, 594), (10, 1220)], B, 11)
    C = T @ mover(n['hx'], 230 + n['hy']) @ mover(0, 170) @ rot(n['hr']) @ mover(0, -170)  # a cabeça gira no pescoço
    d.peca(pecas['cabeca'], partes.CENTRO, C)
    if f.get('tipo') == 'capuz':
        for q, a in ((-1, n['ae']), (1, n['ad'])):
            a, x = max(.1, a), n['px'] * .5
            d.cheio([(q * 24 + x, 40), (q * 92 + x, 34 - 44 * a), (q * 84 + x, 38 + 6 * a)], C, (255, 255, 255))
    elif f.get('tipo') != 'costas':
        _, es, _ = pecas['rosto']
        rosto(d, n, c, C @ mover(0, 176) @ np.diag([es, es, 1]) @ mover(0, -176 + f.get('desce', 6)), f)
    for i, (lado, q) in enumerate((('l', -1), ('r', 1))):
        if c['braco'][i] and c['frente'][i]:
            braco(lado, q)
    return d.im


def um_quadro(n, c, f, pecas, e):
    im = cv2.resize(desenhar(n, c, f, pecas, e * 1.35), (round(W * e), round(H * e)), interpolation=cv2.INTER_AREA).astype(np.float32)
    im[..., :3] = np.minimum(255, im[..., :3] * 255 / np.maximum(im[..., 3:4], 1))
    if f.get('textura'):  # luz de contorno: um fio claro na borda de cima e da direita
        a = im[..., 3] / 255
        r = max(2, round(5.5 * e))
        fio = cv2.GaussianBlur(a * (1 - np.roll(np.roll(a, r, 0), -r, 1)), (0, 0), max(.6, 1.2 * e))
        im[..., :3] = np.minimum(255, im[..., :3] + fio[..., None] * np.array((170, 132, 104), np.float32))
    return im.astype(np.uint8)


def pontos(n, c, f, es):
    """Onde estão a mão esquerda, a direita e a boca neste quadro, na unidade do boneco: serve para prender objeto 3D."""
    G = mover(n['ox'], n['oy']) @ mover(0, 700) @ rot(n['giro']) @ mover(0, -700)
    Ti = mover(n['bx'], n['by']) @ mover(0, 740) @ rot(n['lean']) @ mover(0, -740)
    k = f.get('forte', 1) if c['pernas'] == 'pe' else 1
    if k != 1:
        Ti = mover(0, 740 + 400 * (k - 1)) @ np.diag([k, k, 1.0]) @ mover(0, -740) @ Ti
    C = Ti @ mover(n['hx'], 230 + n['hy']) @ mover(0, 170) @ rot(n['hr']) @ mover(0, -170)
    b = (0, 176 + es * (96 - 176 + f.get('desce', 6)))
    return [round(float(v), 1) for M, (x, y) in ((Ti, (n['lmx'], n['lmy'])), (Ti, (n['rmx'], n['rmy'])), (C, b)) for v in (G @ M @ np.array([x, y, 1]))[:2]]


def fazer(args):
    elenco, csvp, pngs, saida, nome, e = args
    cv2.setNumThreads(1)
    m = runpy.run_path(elenco)
    a = Ator(nome, m['ATORES'][nome], m['FICHAS'], ler_palavras(csvp))
    pasta = os.path.join(saida, nome)
    os.makedirs(pasta, exist_ok=True)
    for x in os.listdir(pasta):
        os.remove(os.path.join(pasta, x))
    pecas = partes.carregar(a.f, pngs)
    qs = a.quadros()
    json.dump({q: pontos(n, c, a.f, pecas['rosto'][1]) for q, n, c in qs}, open(os.path.join(saida, nome + '.json'), 'w'))
    for q, n, c in qs:
        im = um_quadro(n, c, a.f, pecas, e)
        if max(im[0, :, 3].max(), im[-1, :, 3].max(), im[:, 0, 3].max(), im[:, -1, 3].max()) > 8:
            raise SystemExit(f'CORTADO: {nome}, quadro {q}: o desenho encostou na borda da tela. Aumente W, H ou OY.')
        cv2.imwrite(os.path.join(pasta, f'{q:04d}.png'), im, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return nome, qs[0][0], qs[-1][0], len(qs)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for x in ('elenco', 'palavras', 'pngs', 'recursos'):
        p.add_argument(x)
    p.add_argument('--so')
    p.add_argument('--escala', type=float, default=.7)
    A = p.parse_args()
    saida = os.path.join(A.recursos, 'atuacao')
    os.makedirs(saida, exist_ok=True)
    nomes = A.so.split(',') if A.so else list(runpy.run_path(A.elenco)['ATORES'])
    info = os.path.join(saida, 'atuacao.json')
    tudo = runpy.run_path(A.elenco)
    F, runpy_atores = tudo['FICHAS'], tudo['ATORES']
    J = json.load(open(info)) if os.path.exists(info) else {}
    with ProcessPoolExecutor(8) as ex:
        for nome, a, b, n in ex.map(fazer, [(A.elenco, A.palavras, A.pngs, saida, x, A.escala) for x in nomes]):
            J[nome] = {'ini': a, 'fim': b, 'tela': [W, H, H - OY], 'forte': F[runpy_atores[nome]['quem']].get('forte', 1), 'relevo': bool(F[runpy_atores[nome]['quem']].get('textura'))}
            print(nome, a, b, n, flush=True)
            json.dump(J, open(info, 'w'), indent=1)  # a cada boneco: se um parar, os prontos já valem
