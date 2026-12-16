"""Bonecos MARCADORES DE LUGAR do El Gato, nas proporções de entregas/el-gato/bonecos/estilo-dos-bonecos.md.

Os de verdade vêm do ChatGPT. Cada peça tem o nome que o montar.py usa; trocar = pôr o PNG recortado com o mesmo nome
na pasta de peças e acertar a posição da cabeça em pecas.json. Uso: python -I marcadores.py PASTA
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

E, K = 2, (22, 22, 26, 255)
TRACO = 15
BRANCO = (252, 250, 246, 255)


class Tela:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (w * E, h * E), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)

    def e(s, x, y, rx, ry, cor, t=TRACO):
        s.d.ellipse([(x - rx) * E, (y - ry) * E, (x + rx) * E, (y + ry) * E], cor, K if t else None, t * E)

    def r(s, x0, y0, x1, y1, raio, cor, t=TRACO):
        s.d.rounded_rectangle([x0 * E, y0 * E, x1 * E, y1 * E], raio * E, cor, K if t else None, t * E)

    def l(s, pts, t=TRACO, cor=K):  # noqa: E743
        p = [(x * E, y * E) for x, y in pts]
        s.d.line(p, cor, t * E, joint='curve')
        for x, y in p:
            s.d.ellipse([x - t * E / 2, y - t * E / 2, x + t * E / 2, y + t * E / 2], cor)

    def p(s, pts, cor, t=TRACO):
        s.d.polygon([(x * E, y * E) for x, y in pts], cor)
        if t:
            s.l(pts + [pts[0]], t)

    def arco(s, x, y, rx, ry, a, b, t=TRACO, cor=K):
        s.l([(x + rx * math.cos(math.radians(g)), y + ry * math.sin(math.radians(g))) for g in range(a, b + 1, 6)], t, cor)

    def salvar(s, caminho):
        s.im.resize((s.w, s.h), Image.LANCZOS).save(caminho)


def rosto(t, x, y, exp):
    """Olhos, sobrancelhas e boca (sem nariz). x, y = centro da cabeça (raio uns 190)."""
    o, sb = 72, 16
    olho = lambda q, rx=17, ry=25: t.e(x + q * o, y + 5, rx, ry, K, 0)  # noqa: E731
    sob = lambda q, a, b: t.l([(x + q * (o + 38), y - 62 + a), (x + q * (o - 34), y - 62 + b)], sb)  # noqa: E731
    if exp in ('confiante', 'neutro', 'serio'):
        olho(-1), olho(1)
        sob(-1, 0, 4), sob(1, *((-18, -26) if exp == 'confiante' else (0, 4) if exp == 'neutro' else (-8, 14)))
        if exp == 'serio':
            sob(-1, -8, 14)
        t.l([(x - 40, y + 92), (x + 10, y + 96), (x + 52, y + (74 if exp == 'confiante' else 92))], 13)
    elif exp == 'nervoso':
        olho(-1), olho(1)
        sob(-1, 8, -18), sob(1, 8, -18)
        t.l([(x - 55 + i * 11, y + 95 + (10 if i % 2 else -8)) for i in range(11)], 12)
        t.p([(x + 150, y - 70), (x + 130, y - 30), (x + 150, y - 12), (x + 170, y - 30)], (130, 205, 245, 255), 8)
    elif exp == 'rindo':
        for q in (-1, 1):
            t.arco(x + q * o, y + 18, 36, 34, 190, 350, 14)
            sob(q, -14, -20)
        t.d.chord([(x - 78) * E, (y - 5) * E, (x + 78) * E, (y + 145) * E], 0, 180, K)
        t.d.chord([(x - 42) * E, (y + 88) * E, (x + 42) * E, (y + 160) * E], 190, 350, (225, 85, 90, 255))
    elif exp == 'gritando':
        for q in (-1, 1):
            t.l([(x + q * 104, y - 14), (x + q * 44, y + 10), (x + q * 104, y + 30)], 14)
            sob(q, -26, 16)
        t.e(x, y + 103, 70, 62, K, 0)
        t.e(x, y + 134, 40, 24, (225, 85, 90, 255), 0)
    elif exp == 'assustado':
        for q in (-1, 1):
            t.e(x + q * o, y + 2, 50, 54, (255, 255, 255, 255), 11)
            t.e(x + q * o, y + 4, 12, 13, K, 0)
            t.l([(x + q * (o + 40), y - 82), (x + q * (o - 25), y - 102)], sb)
        t.e(x, y + 112, 22, 28, K, 0)
    elif exp == 'confuso':
        for q in (-1, 1):
            t.e(x + q * o, y + 2, 34, 38, (255, 255, 255, 255), 10)
            t.e(x + q * o + 8, y - 14, 13, 14, K, 0)
        sob(-1, -32, -40), sob(1, 0, 14)
        t.l([(x - 30, y + 98), (x + 20, y + 90), (x + 55, y + 104)], 13)


def cabeca(t, x, y, quem, exp):
    R = 190
    cor = {'leo': (112, 70, 40), 'amigo-1': (38, 34, 40), 'amigo-2': (205, 92, 40), 'aluno-1': (112, 70, 40), 'aluno-2': (235, 195, 95)}[quem] + (255,)
    longo = quem in ('amigo-2', 'aluno-1')
    if longo:
        t.r(x - R - 8, y - 130, x + R + 8, y + (R + 20), 90, cor)
    t.e(x, y, R, R - 14, BRANCO)
    # cabelo: calota com franja
    pts = [(x + (R + 6) * math.cos(math.radians(a)), y + (R + 2) * math.sin(math.radians(a))) for a in range(188, 354, 5)]
    franja = [(x + 150, y - 78), (x + 95, y - 92), (x + 70, y - 70), (x + 15, y - 98), (x - 20, y - 72), (x - 75, y - 96), (x - 110, y - 66), (x - 160, y - 70)]
    t.p(pts + franja, cor)
    rosto(t, x, y + 22, exp)
    if quem == 'aluno-1':
        t.arco(x, y + 4, R - 6, R - 12, 222, 318, 24, (245, 200, 50, 255))
    if quem == 'aluno-2':
        for q in (-1, 1):
            t.arco(x + q * 72, y + 27, 48, 48, 0, 360, 9)
        t.l([(x - 24, y + 22), (x + 24, y + 22)], 9)


def tronco(t, x, y0, y1, cor, escura, tipo):
    L = 138
    t.r(x - L, y0, x + L, y1, 115, cor)
    t.r(x - L + 14, y1 - 78, x + L - 14, y1 - 13, 50, escura, 0)
    if tipo == 'moletom':
        t.arco(x, y0 + 6, 92, 52, 10, 170, 13)
        t.l([(x - 32, y0 + 52), (x - 34, y0 + 122)], 10, (245, 245, 245, 255))
        t.l([(x + 32, y0 + 52), (x + 34, y0 + 122)], 10, (245, 245, 245, 255))
        t.p([(x - 62, y1 - 130), (x + 62, y1 - 130), (x + 88, y1 - 52), (x - 88, y1 - 52)], escura, 10)
    elif tipo == 'listras':
        for k in range(3):
            t.l([(x - L + 22, y0 + 100 + k * 62), (x + L - 22, y0 + 100 + k * 62)], 14, (245, 235, 225, 255))
    elif tipo == 'estrelas':
        for px, py in ((-60, 110), (40, 90), (0, 180), (70, 210), (-70, 230)):
            t.e(x + px, y0 + py, 13, 13, (250, 220, 90, 255), 0)
    elif tipo == 'mochila':
        for q in (-1, 1):
            t.l([(x + q * 82, y0 + 30), (x + q * 88, y1 - 70)], 26, escura)


CORES = {'leo': ((30, 120, 132, 255), (21, 92, 103, 255), 'moletom'), 'amigo-1': ((205, 50, 55, 255), (160, 36, 42, 255), 'listras'),
         'amigo-2': ((130, 75, 170, 255), (100, 55, 135, 255), 'estrelas'), 'aluno-1': ((245, 245, 240, 255), (232, 110, 160, 255), 'mochila'),
         'aluno-2': ((245, 245, 240, 255), (60, 115, 200, 255), 'mochila')}
X = 450  # centro das telas de 900


def em_pe(quem, exp, psiu=False):
    t = Tela(900, 1300)
    for q in (-1, 1):
        t.l([(X + q * 62, 830), (X + q * 70, 1050), (X + q * 62, 1262), (X + q * 96, 1268)], 24)
    if quem == 'leo':
        t.r(X - 112, 735, X + 112, 862, 30, (140, 145, 150, 255))
    t.l([(X - 125, 470), (X - 200, 600), (X - 185, 740)], 24)
    if not psiu:
        t.l([(X + 125, 470), (X + 200, 600), (X + 185, 740)], 24)
    tronco(t, X, 415, 800, *CORES[quem])
    cabeca(t, X, 230, quem, exp)
    if psiu:
        t.l([(X + 125, 480), (X + 215, 560), (X + 60, 452), (X + 8, 352)], 24)
    return t


def sentado(quem, exp, cor_saco):
    t = Tela(900, 960)
    tronco(t, X, 415, 800, *CORES[quem])
    t.p([(X - 250, 900), (X - 235, 730), (X - 160, 660), (X + 160, 660), (X + 235, 730), (X + 250, 900), (X + 160, 940), (X - 160, 940)], cor_saco)
    t.l([(X, 672), (X, 925)], 8)
    t.l([(X - 130, 480), (X - 190, 600), (X - 95, 680)], 24)
    t.l([(X + 130, 480), (X + 190, 600), (X + 95, 680)], 24)
    cabeca(t, X, 230, quem, exp)
    return t


def arrastado():
    t = em_pe('leo', 'assustado')
    u = Tela(1300, 1300)
    u.l([(560, 560), (300, 470), (60, 430)], 24)  # o braço puxado sai para a esquerda
    g = Image.new('RGBA', u.im.size, (0, 0, 0, 0))
    g.paste(t.im, (40 * E, 0))
    u.im.alpha_composite(g.rotate(-20, Image.BICUBIC, center=((X + 40) * E, 1262 * E)))
    return u


def robo(puxa=False):
    t = Tela(1100 if puxa else 900, 1300)
    M, S, V = (150, 158, 168, 255), (112, 120, 132, 255), (235, 35, 35, 255)
    x = 500 if puxa else X
    pes = ((x - 62, x - 130), (x + 62, x + 150)) if puxa else ((x - 62, x - 70), (x + 62, x + 70))
    for a, b in pes:
        t.l([(a, 830), ((a + b) / 2 + 12, 1050), (b, 1262), (b - 34 if puxa else b, 1268)], 24)
    garras = [(x - 190, 760), (x + 190, 760)]
    t.l([(x - 125, 480), (x - 205, 610), garras[0]], 24)
    if puxa:
        garras[1] = (1020, 560)
        t.l([(x + 125, 480), (820, 600), garras[1]], 24)
    else:
        t.l([(x + 125, 480), (x + 205, 610), garras[1]], 24)
    for gx, gy in garras:
        t.l([(gx - 24, gy + 34), (gx, gy), (gx + 24, gy + 34)], 18)
    t.r(x - 145, 415, x + 145, 810, 110, M)
    t.r(x - 130, 715, x + 130, 796, 55, S, 0)
    t.r(x - 85, 500, x + 85, 660, 24, S, 10)
    t.e(x, 580, 34, 34, V, 10)
    for px in (-105, 105):
        for py in (520, 690):
            t.e(x + px, py, 8, 8, K, 0)
    t.l([(x, 70), (x, 20)], 14)
    t.e(x, 22, 20, 20, V, 10)
    t.r(x - 195, 65, x + 195, 405, 62, M)
    t.r(x - 150, 145, x + 150, 320, 50, (18, 18, 24, 255), 10)
    t.e(x, 232, 62, 62, (120, 10, 14, 255), 0)
    t.e(x, 232, 46, 46, V, 0)
    t.e(x - 14, 216, 12, 12, (255, 190, 180, 255), 0)
    return t


def el_gato(costas):
    P, S = (40, 40, 50, 255), (28, 28, 36, 255)
    if costas:
        t = Tela(900, 1150)
        t.l([(X, 900), (X, 1060)], 34)
        t.l([(X - 150, 1110), (X, 1050), (X + 150, 1110)], 26)
        for q in (-1, 1):
            t.l([(X + q * 130, 480), (X + q * 225, 600), (X + q * 190, 720)], 26)
    else:
        t = Tela(900, 1300)
        for q in (-1, 1):
            t.l([(X + q * 62, 820), (X + q * 68, 1050), (X + q * 62, 1262), (X + q * 96, 1268)], 30)
            t.l([(X + q * 125, 480), (X + q * 200, 590), (X + q * 110, 690)], 26)
    t.r(X - 142, 410, X + 142, 805, 115, P)
    for q in (-1, 1):
        t.p([(X + q * 175, 120), (X + q * 160, -2 + 14), (X + q * 60, 62)], P)
    t.e(X, 230, 200, 192, P)
    if costas:
        t.l([(X, 50), (X, 400)], 8)
        t.r(X - 185, 560, X + 185, 930, 60, (62, 64, 74, 255))
    else:
        t.e(X, 250, 145, 135, (8, 8, 12, 255), 10)
        for q in (-1, 1):
            t.p([(X + q * 30, 258), (X + q * 92, 226), (X + q * 84, 262)], (255, 255, 255, 255), 0)
        t.p([(X - 70, 640), (X + 70, 640), (X + 95, 745), (X - 95, 745)], S, 10)
    return t


def main(pasta):
    os.makedirs(pasta, exist_ok=True)
    pecas = {}

    def por(nome, t, cab=None):
        t.salvar(os.path.join(pasta, nome + '.png'))
        # cab = centro da cabeça (x, y) em pixels e a largura da peça de cabeça, para a troca de expressão
        pecas[nome] = {'px': [t.w, t.h], **({'cabeca': cab} if cab else {})}

    por('leo-em-pe', em_pe('leo', 'confiante'), [X, 230])
    por('leo-sentado', sentado('leo', 'neutro', (70, 150, 85, 255)), [X, 230])
    por('leo-arrastado', arrastado())
    for e in ('confiante', 'nervoso', 'rindo', 'gritando', 'assustado', 'confuso'):
        t = Tela(460, 460)
        cabeca(t, 230, 230, 'leo', e)
        por('leo-cab-' + e, t)
    por('amigo-1', sentado('amigo-1', 'assustado', (60, 100, 175, 255)))
    por('amigo-2', sentado('amigo-2', 'assustado', (225, 150, 50, 255)))
    por('aluno-1', em_pe('aluno-1', 'serio', True))
    por('aluno-2', em_pe('aluno-2', 'serio', True))
    por('robo-em-pe', robo())
    por('robo-arrastando', robo(True))
    por('el-gato-costas', el_gato(True))
    por('el-gato-em-pe', el_gato(False))
    t = Tela(600, 800)  # cartaz da escola: um gato riscado, sem texto
    t.r(8, 8, 592, 792, 10, (245, 225, 120, 255))
    for q in (-1, 1):
        t.p([(300 + q * 170, 330), (300 + q * 160, 170), (300 + q * 55, 260)], K)
    t.e(300, 400, 185, 165, K, 0)
    for q in (-1, 1):
        t.e(300 + q * 75, 380, 30, 22, (245, 225, 120, 255), 0)
    t.arco(300, 400, 250, 250, 0, 360, 34, (215, 35, 35, 255))
    t.l([(125, 225), (475, 575)], 34, (215, 35, 35, 255))
    por('cartaz', t)
    t = Tela(400, 800)  # tela do celular: o olho vermelho das IAs
    t.r(0, 0, 400, 800, 0, (110, 0, 6, 255), 0)
    t.e(200, 400, 150, 150, (20, 0, 2, 255), 0)
    t.e(200, 400, 105, 105, (255, 40, 40, 255), 0)
    t.e(170, 365, 26, 26, (255, 210, 200, 255), 0)
    por('tela-olho', t)
    json.dump(pecas, open(os.path.join(pasta, 'pecas.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
