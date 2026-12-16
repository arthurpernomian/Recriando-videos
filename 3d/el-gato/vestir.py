"""Encaixa a roupa e a cabeça de uma imagem já pronta no formato padrão (ombro largo que afina embaixo, cabeça em ovo menor).
Serve para testar formato com textura de verdade e para reaproveitar imagem que veio redonda."""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partes  # noqa: E402

# meia largura do tronco em cada altura (0 = topo, 1 = base), em fração da altura
CORPO = {'padrao': [(0, .0), (.015, .085), (.05, .165), (.11, .222), (.20, .256), (.30, .260), (.45, .238), (.60, .214), (.75, .204), (.87, .194), (.94, .160), (.98, .095), (1, .0)],
         'forte': [(0, .0), (.015, .110), (.05, .215), (.11, .285), (.20, .322), (.30, .325), (.45, .292), (.60, .252), (.75, .232), (.87, .218), (.94, .180), (.98, .105), (1, .0)]}


def meia(forma, n):
    a = np.array(CORPO[forma])
    y = np.linspace(0, 1, n)
    m = np.interp(y, a[:, 0], a[:, 1])
    k = max(3, n // 9) | 1
    g = np.hanning(k + 2)[1:-1]
    liso = np.convolve(np.pad(m, k // 2, mode='edge'), g / g.sum(), 'valid')[:n]
    t = np.clip(np.minimum(y, 1 - y) / .14, 0, 1)  # nas pontas, fecha em curva de elipse
    return np.maximum(0, liso * t + (1 - t) * np.where(y < .5, np.interp(.14, y, liso), np.interp(.86, y, liso)) * np.sqrt(np.clip(1 - (1 - np.minimum(y, 1 - y) / .14) ** 2, 0, 1)))


def tronco(p, forma, alto=760):
    """Refaz a peça linha por linha: cada linha da roupa ocupa a largura do formato novo."""
    h, w = p.shape[:2]
    m = meia(forma, alto) * alto
    W = int(m.max() * 2) + 8
    cx = W / 2
    cheio = p[..., 3] > 128
    xs = np.arange(W, dtype=np.float32)
    mx, my = np.zeros((alto, W), np.float32), np.zeros((alto, W), np.float32)
    fora = np.zeros((alto, W), bool)
    esq = np.array([np.argmax(l) if l.any() else w // 2 for l in cheio], np.float32)
    dirr = np.array([w - 1 - np.argmax(l[::-1]) if l.any() else w // 2 for l in cheio], np.float32)
    for y in range(alto):
        sy = y / (alto - 1) * (h - 1)
        i = int(sy)
        u = (xs - (cx - m[y])) / max(1, 2 * m[y])
        mx[y] = esq[i] + u * (dirr[i] - esq[i])
        my[y] = sy
        fora[y] = (u < 0) | (u > 1)
    g = cv2.remap(p, mx, my, cv2.INTER_LANCZOS4, borderValue=(0, 0, 0, 0))
    g[..., 3] = np.where(fora, 0, 255)
    g[..., 3] = cv2.GaussianBlur(g[..., 3], (3, 3), 0)
    return g


def vestir(origem, saida, forma='padrao', alta=1.36):
    cab, tro = partes.separar(partes.ler(origem))
    w = cab.shape[1]
    cab = cv2.resize(cab, (w, round(w * alta)), interpolation=cv2.INTER_LANCZOS4)
    t = tronco(tro, forma)
    H = max(cab.shape[0], t.shape[0]) + 80
    out = np.zeros((H, cab.shape[1] + t.shape[1] + 240, 4), np.uint8)
    out[40:40 + cab.shape[0], 40:40 + w] = cab
    out[40:40 + t.shape[0], w + 160:w + 160 + t.shape[1]] = t
    cv2.imencode('.png', out)[1].tofile(saida)


PADRAO = dict(textura=True, forte=1, cabeca_w=208, tronco=(300, 560), quadril=915, perna_x=58, ombro_x=118, ombro_y=478, olhos=(58, -8), membro=31)
FORTE = dict(textura=True, forte=1, cabeca_w=208, tronco=(440, 600), quadril=955, perna_x=92, ombro_x=178, ombro_y=496, olhos=(58, -8), membro=50, alcance=1.42)
