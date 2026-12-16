"""Prepara as peças do boneco por partes (cabeça sem rosto + tronco, 2 por imagem, vindas do ChatGPT).

Separa as 2 peças, deixa a cor mais chapada, engrossa o contorno preto e descobre onde fica o rosto.
Unidade do boneco: cabeça com uns 400 de largura, queixo em y = 176, pés em y = 1262. Saída com 2 pixels por unidade.
"""
import os

import cv2
import numpy as np

CENTRO = (460, 700)  # onde fica o centro da cabeça na peça (em unidades)
TELA = (920, 940)


def ler(caminho):
    a = cv2.imdecode(np.fromfile(caminho, np.uint8), cv2.IMREAD_UNCHANGED)
    return a


def separar(a):
    """As 2 maiores manchas da imagem, da esquerda para a direita."""
    m = (a[..., 3] > 60).astype(np.uint8)
    n, rot, st, _ = cv2.connectedComponentsWithStats(m)
    ids = sorted(sorted(range(1, n), key=lambda i: -st[i, 4])[:2], key=lambda i: st[i, 0])
    out = []
    for i in ids:
        x, y, w, h, _ = st[i]
        p = a[y:y + h, x:x + w].copy()
        p[..., 3] = np.where(rot[y:y + h, x:x + w] == i, p[..., 3], 0)
        out.append(p)
    return out


def chapar(p, forca=1.0):
    """Menos degradê e textura: filtro que guarda as bordas + poucos tons de claro/escuro."""
    c = p[..., :3].copy()
    for _ in range(3):
        c = cv2.bilateralFilter(c, 9, 45, 9)
    hls = cv2.cvtColor(c, cv2.COLOR_BGR2HLS).astype(np.float32)
    lum = hls[..., 1]
    passo = 34.0
    alvo = np.round(lum / passo) * passo
    hls[..., 1] = np.clip(lum + (alvo - lum) * .75 * forca, 0, 255)
    p = p.copy()
    p[..., :3] = cv2.cvtColor(hls.astype(np.uint8), cv2.COLOR_HLS2BGR)
    return p


def encaixar(p, matriz, tela, contorno=12):
    cantos = [np.array(matriz, float) @ (x, y, 1) for x in (0, p.shape[1]) for y in (0, p.shape[0])]
    for x, y in cantos:  # a peça inteira, com o contorno, tem de caber na tela
        if min(x, y, tela[0] - x, tela[1] - y) < contorno:
            raise SystemExit(f'CORTADO: peça de {p.shape[1]}x{p.shape[0]} não cabe na tela {tela}: canto em {x:.0f}, {y:.0f}')
    """Põe a peça numa tela (em unidades, 2 px cada) com contorno preto por fora; alfa já multiplicado."""
    W, H = tela[0] * 2, tela[1] * 2
    q = p.astype(np.float32)
    q[..., :3] *= q[..., 3:4] / 255
    g = cv2.warpAffine(q, np.float32(matriz) * 2, (W, H), flags=cv2.INTER_AREA if matriz[0][0] < .5 else cv2.INTER_CUBIC)
    g = np.clip(g, 0, 255)
    r = contorno * 2
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    fora = cv2.GaussianBlur(cv2.dilate(g[..., 3], k), (3, 3), 0)
    out = np.zeros_like(g)
    out[..., 3] = fora
    for i, v in enumerate((22, 20, 20)):
        out[..., i] = v * fora / 255
    out = g + out * (1 - g[..., 3:4] / 255)
    return np.clip(out, 0, 255).astype(np.uint8)


def cabeca(p, f):
    """Devolve (peça, rosto), rosto = (x do meio, escala) para os olhos, sobrancelhas e boca."""
    branco = ((p[..., :3].min(2) > 222) & (p[..., 3] > 200)).astype(np.uint8)
    n, rot, st, _ = cv2.connectedComponentsWithStats(branco)
    maior = st[1:, 4].max()
    bons = [i for i in range(1, n) if st[i, 4] > maior * .12]
    x0, x1 = min(st[i, 0] for i in bons), max(st[i, 0] + st[i, 2] for i in bons)
    y0, y1 = min(st[i, 1] for i in bons), max(st[i, 1] + st[i, 3] for i in bons)
    h, w = p.shape[:2]
    esc = f.get('cabeca_w', 415) * 1.14 / w
    cx = (x0 + x1) / 2
    larg = (x1 - x0) * esc
    m = np.isin(rot, bons)
    q = p.copy() if f.get('textura') else chapar(p)
    if f.get('tipo') in ('capuz', 'costas'):  # o rosto do El Gato é só sombra
        dentro = cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        tom = (10, 8, 8) if f['tipo'] == 'capuz' else (44, 38, 38)
        q[dentro, :3] = tom
        if f['tipo'] == 'costas':
            cv2.line(q, (int(cx), int(h * .12)), (int(cx), h - 8), (18, 16, 16), 7, cv2.LINE_AA)
    elif f.get('textura') or f.get('volume'):  # rosto com volume: claro em cima à esquerda, sombra lilás embaixo à direita
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx - (cx - larg / esc * .16)) / (x1 - x0), (yy - (y0 + (y1 - y0) * .36)) / (y1 - y0))
        s = np.clip((d - .30) / .52, 0, 1)[..., None] ** 1.5
        cor = np.array((246, 250, 252), np.float32) * (1 - s) + np.array((188, 152, 168), np.float32) * s
        q[m, :3] = cor[m]
    else:
        q[m, :3] = (247, 250, 251)
        s = np.roll(np.roll(m, -round(16 / esc), 1), -round(12 / esc), 0)  # sombra chapada num lado do rosto
        q[m & ~s, :3] = (232, 208, 216)
    ey = esc * f.get('cabeca_alta', 1)  # mais alta que larga: o rosto nunca fica uma bola
    M = [[esc, 0, CENTRO[0] - cx * esc], [0, ey, CENTRO[1] + 176 - y1 * ey]]
    return encaixar(q, M, TELA), (0.0, float(np.clip(larg / 330, .62, 1.12)), float((y1 - y0) * esc))


def tronco(p, f):
    h, w = p.shape[:2]
    if f.get('volume'):  # corpo roliço: escurece nos lados, com um fio de brilho na vertical
        x = np.linspace(-1, 1, w, dtype=np.float32)
        s = 1.06 - .50 * np.clip(np.abs(x + .12), 0, 1) ** 2.6 + .20 * np.exp(-((x - .34) / .11) ** 2)
        y = np.linspace(0, 1, h, dtype=np.float32)
        s = s[None, :] * (1.04 - .20 * y[:, None] ** 2.5)
        p = chapar(p)
        p[..., :3] = np.clip(p[..., :3] * s[..., None], 0, 255)
    lw, lh = f.get('tronco', (306, 350))
    meio = max(200, int(lw / 2) + 30)
    if f.get('tipo') == 'costas':  # costas lisas: some com o zíper, os cordões e o bolso da frente
        p = p.copy()
        y0, y1, x0, x1 = int(h * .10), int(h * .86), int(w * .16), int(w * .84)
        cor = np.median(p[y0:y1, x0:x1, :3].reshape(-1, 3), 0)
        m = np.zeros((h, w), np.float32)
        cv2.ellipse(m, (w // 2, int(h * .47)), (int(w * .30), int(h * .37)), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), w * .03)[..., None]
        p[..., :3] = p[..., :3] * (1 - m) + cor * m
        cv2.line(p, (w // 2, int(h * .14)), (w // 2, int(h * .84)), (14, 12, 12, 255), 6, cv2.LINE_AA)
    return encaixar(p if f.get('textura') or f.get('volume') else chapar(p), [[lw / w, 0, meio - lw / 2], [0, lh / h, 40]], (2 * meio, max(480, int(lh) + 100)))


def objetos(caminho, nomes, alturas):
    out = {}
    for p, n, alt in zip(separar(ler(caminho)), nomes, alturas):
        e = alt / p.shape[0]
        w = p.shape[1] * e
        out[n] = (encaixar(chapar(p), [[e, 0, 200 - w / 2], [0, e, 200 - alt / 2]], (400, 400), 7), (200, 200))
    return out


def carregar(f, pasta):
    c, t = separar(ler(os.path.join(pasta, f['png'] + '.png')))
    cab, rosto = cabeca(c, f)
    out = {'cabeca': cab, 'rosto': rosto, 'tronco': tronco(t, f), 'meio': max(200, int(f.get('tronco', (306, 350))[0] / 2) + 30)}
    for arq, nomes, alts in f.get('objetos', ()):
        out.update(objetos(os.path.join(pasta, arq + '.png'), nomes, alts))
    return out
