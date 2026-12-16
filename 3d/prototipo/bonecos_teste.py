"""Desenha 2 bonecos simples em PNG transparente. São MARCADORES DE LUGAR: os de verdade virão do ChatGPT.

Uso: python -I bonecos_teste.py PASTA
"""
import os
import sys

from PIL import Image, ImageDraw

E = 2  # desenha em dobro e reduz, para a borda sair lisa
PRETO = (25, 25, 30, 255)


def boneco(saida, cor, acessorio, surpreso):
    im = Image.new('RGBA', (800 * E, 1200 * E), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda *v: [x * E for x in v]  # noqa: E731
    linha = lambda pts, w: (d.line(s(*pts), PRETO, w * E, joint='curve'),  # noqa: E731
                            [d.ellipse(s(x - w / 2, y - w / 2, x + w / 2, y + w / 2), PRETO) for x, y in zip(pts[::2], pts[1::2])])
    linha((340, 930, 330, 1180, 280, 1180), 22)
    linha((460, 930, 470, 1180, 520, 1180), 22)
    if surpreso:
        linha((290, 680, 170, 600, 130, 470), 22)
        linha((510, 680, 630, 600, 670, 470), 22)
    else:
        linha((290, 690, 190, 790, 220, 900), 22)
        linha((510, 690, 630, 640, 690, 540), 22)
    d.rounded_rectangle(s(265, 560, 535, 985), 130 * E, cor, PRETO, 14 * E)
    d.ellipse(s(180, 130, 620, 570), (250, 248, 242, 255), PRETO, 14 * E)
    for x in (320, 480):
        if surpreso:
            d.ellipse(s(x - 45, 300, x + 45, 400), (255, 255, 255, 255), PRETO, 9 * E)
            d.ellipse(s(x - 15, 335, x + 15, 365), PRETO)
        else:
            d.ellipse(s(x - 20, 320, x + 20, 375), PRETO)
    if surpreso:
        d.ellipse(s(365, 435, 435, 515), PRETO)
    else:
        d.arc(s(330, 380, 470, 490), 20, 160, PRETO, 13 * E)
    if acessorio == 'bone':
        d.pieslice(s(185, 70, 615, 470), 180, 360, cor, PRETO, 14 * E)
        d.rounded_rectangle(s(150, 250, 470, 292), 20 * E, cor, PRETO, 12 * E)
    else:
        d.ellipse(s(320, 30, 480, 170), (120, 70, 40, 255), PRETO, 14 * E)
        d.chord(s(180, 130, 620, 570), 205, 335, (120, 70, 40, 255), PRETO, 14 * E)
    im.resize((800, 1200), Image.LANCZOS).save(saida)


os.makedirs(sys.argv[1], exist_ok=True)
boneco(os.path.join(sys.argv[1], 'boneco_1.png'), (235, 120, 40, 255), 'bone', False)
boneco(os.path.join(sys.argv[1], 'boneco_2.png'), (60, 130, 220, 255), 'coque', True)
