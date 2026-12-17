"""Cartazes e fotos das paredes. As fotos do El Gato entram INTEIRAS, sem risco nem deformação; o X vai só no boneco de madeira.
python -X utf8 -I cartazes.py PASTA_RECURSOS_EXERCITO"""
import random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
P = sys.argv[1]
def fonte(n, t): return ImageFont.truetype(f'C:/Windows/Fonts/{n}', t)
def papel(w, h, cor, s):
    r = np.random.default_rng(s)
    g = np.array(Image.fromarray((r.random((h // 40 + 2, w // 40 + 2)) * 255).astype('uint8')).resize((w, h), 3)) / 255.
    f = r.random((h, w)) * .07
    y, x = np.mgrid[0:h, 0:w]; b = np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]) / 90.
    k = np.clip(.80 + .24 * g - f, 0, 1) * np.clip(.62 + .38 * b, 0, 1)
    return Image.fromarray(np.clip(np.array(cor)[None, None] * k[..., None], 0, 255).astype('uint8'))
def centro(d, y, t, f, cor, w):
    b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y), t, font=f, fill=cor)
def cabe(d, t, n, w):
    k = 200
    while d.textlength(t, font=fonte(n, k)) > w: k -= 2
    return fonte(n, k)
for i, (n, crime) in enumerate(((20, 'GRITAR COM O CLAUDE'), (21, 'MATAR O CLAUDE'), (14, '5 MIL PRINTS DE ERROS')), 1):
    W, H = 800, 1130; im = papel(W, H, (214, 190, 146), i); d = ImageDraw.Draw(im); t = (38, 24, 16); v = (150, 18, 12)
    d.rectangle((24, 24, W - 25, H - 25), outline=t, width=7); d.rectangle((38, 38, W - 39, H - 39), outline=t, width=2)
    centro(d, 46, 'PROCURADO', cabe(d, 'PROCURADO', 'impact.ttf', 690), t, W)
    f = Image.open(f'{P}/fotos/{n}.png').convert('RGB'); fw = 690; fh = round(fw * f.height / f.width); f = f.resize((fw, fh), 1)
    y = 262; im.paste(f, ((W - fw) // 2, y)); d.rectangle(((W - fw) // 2 - 5, y - 5, (W + fw) // 2 + 4, y + fh + 4), outline=t, width=6); y += fh + 14
    centro(d, y, 'EL GATO', fonte('impact.ttf', 118), v, W); y += 142
    centro(d, y, 'CRIME: ' + crime, cabe(d, 'CRIME: ' + crime, 'arialbd.ttf', 560), t, W); y += 66
    d.line((70, y, W - 70, y), fill=t, width=4)
    centro(d, y + 4, 'RECOMPENSA', fonte('impact.ttf', 62), t, W); centro(d, y + 74, '1 TRILHÃO DE TOKENS', cabe(d, '1 TRILHÃO DE TOKENS', 'impact.ttf', 640), v, W)
    im.save(f'{P}/procurado{i}.png')
for i, n in enumerate((13, 15, 16, 17, 18, 19, 22), 1):
    f = Image.open(f'{P}/fotos/{n}.png').convert('RGB'); f = f.resize((720, round(720 * f.height / f.width)), 1)
    im = papel(780, f.height + 110, (228, 224, 212), 20 + i); im.paste(f, (30, 30)); im.save(f'{P}/polaroide{i}.png')
def pincel(w, h, riscos, s, cor=(165, 10, 8), g=34):
    r = random.Random(s); a = Image.new('L', (w, h), 0); d = ImageDraw.Draw(a)
    for (x0, y0), (x1, y1) in riscos:
        for q in range(26):
            o = r.uniform(-g / 2, g / 2); u0, u1 = r.uniform(0, .07), r.uniform(.90, 1.0)
            pts = [(x0 + (x1 - x0) * u + o + r.uniform(-2, 2), y0 + (y1 - y0) * u + o * .4) for u in np.linspace(u0, u1, 14)]
            d.line(pts, fill=r.randint(170, 255), width=r.randint(2, 5))
    for (x0, y0), (x1, y1) in riscos:  # escorridos
        for q in range(5):
            u = r.uniform(.15, .9); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; d.line((x, y, x, y + r.uniform(20, 90)), fill=225, width=r.randint(2, 5))
    im = Image.new('RGBA', (w, h), (*cor, 0)); im.putalpha(a.filter(ImageFilter.GaussianBlur(.7))); return im
for i in (1, 2, 3):  # o boneco de madeira, com X de tinta
    im = Image.open(f'{P}/retrato{i}.png').convert('RGBA'); w, h = im.size
    x = pincel(w, h, [((50, 60), (w - 60, h - 90)), ((w - 55, 50), (60, h - 80))], i); im.alpha_composite(x); im.convert('RGB').save(f'{P}/alvo-x{i}.png')
g = pincel(700, 700, [((90 + k * 130, 60 + 20 * (k % 2)), (200 + k * 130, 620 - 30 * (k % 2))) for k in range(4)], 9, (20, 18, 18), 16); g.save(f'{P}/garras.png')
W, H = 1500, 420; a = Image.new('L', (W, H), 0); d = ImageDraw.Draw(a); f = fonte('impact.ttf', 250); d.text((60, 30), 'INIMIGO Nº 1', font=f, fill=245)
r = random.Random(3)
for k in range(26): x = r.uniform(90, 1380); d.line((x, 270, x, 270 + r.uniform(30, 130)), fill=230, width=r.randint(3, 7))
n = np.random.default_rng(1).random((H, W)); a = Image.fromarray((np.array(a.filter(ImageFilter.GaussianBlur(2.4))) * np.clip(.62 + n, 0, 1)).astype('uint8'))
im = Image.new('RGBA', (W, H), (150, 10, 8, 0)); im.putalpha(a); im.save(f'{P}/inimigo.png')
# o rato dos prints (desenho nosso) e o medidor do Sherex
def rato(i, fundo, ch):
    W, H = 960, 540; im = Image.new('RGB', (W * 2, H * 2), fundo); d = ImageDraw.Draw(im); k = 2
    def el(x, y, a, b, c): d.ellipse([(x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k], fill=c)
    for y in range(H * 2):
        f = y / H / 2; d.line((0, y, W * 2, y), fill=tuple(int(c * (1.15 - .5 * f)) for c in fundo))
    d.rectangle((0, 400 * k, W * k, H * k), fill=ch)
    el(480, 430, 250, 34, tuple(int(c * .6) for c in ch))
    pts = [((690 + 34 * j) * k, (400 - 60 * np.sin(j * .55 + i)) * k) for j in range(8)]; d.line(pts, fill=(196, 130, 130), width=26, joint='curve')
    for q in range(16):  # corpo com sombra
        u = q / 15; c = tuple(int(a + (b - a) * u) for a, b in zip((62, 60, 64), (134, 130, 134))); el(520 - 26 * u, 320 - 22 * u, 205 * (1 - .45 * u), 125 * (1 - .45 * u), c)
    for x, y in ((280, 160), (392, 140)):
        el(x, y, 58, 62, (88, 84, 88)); el(x + 3, y + 5, 38, 42, (206, 140, 142))
    for q in range(14):
        u = q / 13; c = tuple(int(a + (b - a) * u) for a, b in zip((78, 76, 80), (150, 146, 150))); el(318 - 8 * u, 262 - 12 * u, 128 * (1 - .45 * u), 98 * (1 - .45 * u), c)
    el(212, 296, 62, 44, (150, 146, 150)); el(160, 284, 19, 16, (222, 120, 128))
    for x, y, r in ((262, 238, 25), (350, 228, 27)):
        el(x, y, r, r, (245, 240, 230)); el(x - 6, y + 2, r * .55, r * .6, (12, 10, 10)); el(x - 11, y - 5, 5, 5, (255, 255, 255))
    d.rectangle([196 * k, 326 * k, 210 * k, 352 * k], fill=(246, 240, 220)); d.rectangle([213 * k, 326 * k, 227 * k, 352 * k], fill=(246, 240, 220))
    for a in (-14, 0, 14): d.line((205 * k, 306 * k, 74 * k, (300 + a * 2.6) * k), fill=(225, 222, 218), width=4); d.line((232 * k, 308 * k, 330 * k, (322 + a * 2) * k), fill=(225, 222, 218), width=4)
    for x in (400, 470, 590, 650): el(x, 424, 34, 15, (206, 140, 142))
    im = im.resize((W, H), 1); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 54), fill=(24, 24, 28)); d.text((18, 8), f'print_rato_{(812, 2907, 4999)[i]}.png', font=fonte('arialbd.ttf', 32), fill=(240, 240, 240))
    im.save(f'{P}/rato{i + 1}.png')
rato(0, (96, 150, 205), (84, 122, 62)); rato(1, (205, 150, 92), (120, 88, 60)); rato(2, (126, 106, 170), (70, 66, 96))
for q, g in enumerate((0, 7, 14, 21, 28)):
    W, H = 1280, 760; im = Image.new('RGB', (W, H), (16, 4, 4)); d = ImageDraw.Draw(im); v = (255, 46, 34)
    d.rectangle((14, 14, W - 15, H - 15), outline=v, width=6); centro(d, 40, 'SHEREX', fonte('impact.ttf', 170), (255, 235, 230), W)
    d.rectangle((90, 290, W - 90, 420), outline=v, width=6)
    for k in range(int(g)): x = 104 + k * 38.5; d.rectangle((x, 304, x + 30, 406), fill=v)
    centro(d, 440, f'{g} GB', fonte('impact.ttf', 190), v, W)
    if g == 28: centro(d, 664, 'MEMÓRIA CONSUMIDA', fonte('arialbd.ttf', 52), (255, 235, 230), W)
    im.save(f'{P}/medidor{q}.png')
fs = [Image.open(f'{P}/{n}.png').convert('RGB').resize((330, 440)) for n in ('procurado1', 'procurado2', 'rato1', 'rato3', 'medidor4', 'alvo-x2')]
o = Image.new('RGB', (1980, 440)); [o.paste(x, (i * 330, 0)) for i, x in enumerate(fs)]; o.save(f'{P}/folha.jpg')
