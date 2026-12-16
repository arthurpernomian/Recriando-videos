"""Gera as folhas 2D da biblioteca visual da skill (caras e gestos) com um manequim neutro no formato oval.
Uso: python -X utf8 -I biblioteca.py PASTA_DA_BIBLIOTECA PASTA_DE_TRABALHO"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atuar as A  # noqa: E402
import partes  # noqa: E402

OVAL = dict(textura=True, forte=1, cabeca_w=318, tronco=(232, 520), quadril=880, perna_x=48, ombro_x=88, ombro_y=470, olhos=(64, 4))


def manequim(molde, saida):
    """Veste o molde-adulto: rosto branco, cabelo simples e camiseta, com fundo transparente."""
    im = cv2.imdecode(np.fromfile(molde, np.uint8), 1)
    cinza = im.min(2)
    n, rot, st, _ = cv2.connectedComponentsWithStats((cinza > 128).astype(np.uint8), connectivity=4)
    dentro = sorted([i for i in range(1, n) if rot[0, 0] != i], key=lambda i: -st[i, 4])[:2]
    cab, tro = sorted(dentro, key=lambda i: st[i, 0])
    out = np.zeros((*cinza.shape, 4), np.uint8)
    k = np.ones((29, 29), np.uint8)
    for i in (cab, tro):
        m = cv2.dilate((rot == i).astype(np.uint8), k) > 0
        out[m] = (20, 18, 18, 255)
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    m = rot == cab
    out[m, :3] = 252
    x, y, w, h = st[cab][:4]
    onda = y + h * .23 + 14 * np.sin((xx - x) / w * 17) + 22 * ((xx - x - w / 2) / (w / 2)) ** 2
    cabelo = m & (yy < onda)
    linha = m & (yy >= onda) & (yy < onda + 13)
    out[cabelo, :3] = (np.array((46, 78, 120)) * (1 + .16 * np.sin(xx[cabelo] / 7 + np.sin(yy[cabelo] / 19)))[:, None]).clip(0, 255)
    out[linha, :3] = (20, 18, 18)
    m = rot == tro
    x, y, w, h = st[tro][:4]
    u = (xx - x) / w * 2 - 1
    vol = 1.1 - .55 * np.abs(u + .15) ** 2.4
    out[m, :3] = (np.array((150, 128, 62)) * vol[m][:, None]).clip(0, 255)
    cv2.line(out, (x + w // 2, y + 30), (x + w // 2, y + h - 30), (52, 42, 22, 255), 5, cv2.LINE_AA)
    for q in range(6):
        cv2.circle(out, (x + w // 2 + 16, y + 70 + q * (h - 130) // 5), 7, (225, 235, 238, 255), -1, cv2.LINE_AA)
    out[..., :3][out[..., 3] == 0] = 0
    cv2.imencode('.png', out)[1].tofile(saida)


def folha(quadros, colunas, saida, titulo, recorte):
    """quadros = [(nome, imagem BGRA)]; recorte = (x0, y0, x1, y1) em unidades do boneco."""
    e = quadros[0][1].shape[1] / A.W
    x0, y0, x1, y1 = [round(v * e) for v in (recorte[0] + A.OX, recorte[1] + A.OY, recorte[2] + A.OX, recorte[3] + A.OY)]
    w, h, t = x1 - x0, y1 - y0, 34
    li = (len(quadros) + colunas - 1) // colunas
    S = Image.new('RGB', (w * colunas, (h + t) * li + 56), (196, 202, 208))
    d = ImageDraw.Draw(S)
    F = lambda k: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', k)  # noqa: E731
    d.text((14, 12), titulo, fill=(20, 20, 24), font=F(28))
    for i, (n, im) in enumerate(quadros):
        p = Image.fromarray(cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGRA2RGBA))
        x, y = i % colunas * w, 56 + i // colunas * (h + t)
        S.paste(p, (x, y), p)
        d.text((x + w / 2, y + h + 15), n, fill=(20, 20, 24), font=F(22), anchor='mm')
    S.save(saida, quality=88)


if __name__ == '__main__':
    bib, tmp = sys.argv[1:3]
    os.makedirs(tmp, exist_ok=True)
    manequim(os.path.join(bib, 'moldes', 'molde-adulto.png'), os.path.join(tmp, 'manequim.png'))
    f = {**OVAL, 'png': 'manequim'}
    pecas = partes.carregar(f, tmp)

    def pose(cara, e='solto', d='solto', t=1.0, **op):
        dd = dict(quem='m', aparece=[(0, 2)], roteiro=[(0, cara, dict(e=e, d=d, vivo=0, **op))])
        a = A.Ator('m', dd, {'m': f}, [])
        a.piscadas = []
        q = a.quadros()
        return A.um_quadro(*q[min(len(q) - 1, int(t * 30))][1:], f, pecas, .42)
    folha([(c, pose(c)) for c in A.CARAS], 7, os.path.join(bib, 'caras.jpg'), 'CARAS (cabeça em ovo em pé; a emoção vem da sobrancelha e do olho)', (-300, -270, 300, 430))
    folha([(g, pose('riso' if g == 'cima' else 'susto' if g in ('susto', 'cabeca') else 'bravo' if g.startswith('aponta') else 'confiante', g if g in ('cima', 'susto', 'ombros', 'aberto', 'quadril', 'bolso', 'cruzado', 'joelho') else 'solto', g))
           for g in A.BRACOS if g not in ('solto', 'olho', 'caneca', 'papel', 'copo')], 6, os.path.join(bib, 'gestos.jpg'), 'GESTOS (corpo fino e comprido, braço e perna pretos e grossos)', (-400, -270, 540, 1300))
