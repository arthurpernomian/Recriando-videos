"""O que enche a cidade: ruas paralelas com casas, travessas, lagos, grama em 3D, árvores, pinheiros e morros.

Tudo que se repete é molde: uma malha (ou coleção) só, usada por muitos objetos, para caber na memória.
"""
import math
import random

import bpy

import kit as K
import robo3d
from kit import barra, brilho, caixa, esfera, liso, malha, modelo, textura

F = 0.12
X0, X1, Y1 = -210, 230, 165
RUAS_Y, RUAS_X = (-96, -48, 48, 96), (-40, 100)  # a rua principal é y = 0
LAGOS = [(50, 30, 22, 10.5), (46, -29, 22, 10.5), (6, 25.2, 13, 5.2), (-20, -25.5, 10, 5), (-70, 25, 14, 5.5), (-84, -25, 12, 5.5), (70, 73, 17, 11), (-8, -72, 15, 10), (150, -20, 26, 17), (140, 70, 20, 13)]
MOLDES, ALTURA = {}, {}


def por(malha_, pos, giro=0.0, escala=1.0, pai=None):
    o = bpy.data.objects.new(malha_.name, malha_)
    K.ligar(o, pai)
    o.location, o.rotation_euler.z = pos, giro
    o.scale = escala if isinstance(escala, tuple) else (escala,) * 3
    return o


def molde(nome, f):
    if nome not in MOLDES:
        antes = set(bpy.data.objects)
        f()
        MOLDES[nome] = robo3d.juntar(nome, [o for o in bpy.data.objects if o not in antes and o.type == 'MESH'])
        for o in [o for o in bpy.data.objects if o not in antes]:
            bpy.data.objects.remove(o)
    return MOLDES[nome]


# ------------------------------------------------------------------ árvores
def reais(suf):
    """Árvores do Poly Haven (CC0) em versão leve (recursos/modelos/arvores.blend): 'perto' ou 'longe'."""
    if suf not in MOLDES:
        with bpy.data.libraries.load(K.os.path.join(K.REC, 'modelos', 'arvores.blend')) as (de, para):
            para.meshes = sorted(x for x in de.meshes if x.endswith(suf) and 'small_LOD0' not in x)
        MOLDES[suf] = list(para.meshes)
    return MOLDES[suf]


def folhosa(i):
    def f():
        r = random.Random(i + 70)
        h = 4.6
        casca = liso((.10, .06, .035), .9)
        topo = (r.uniform(-.15, .15), r.uniform(-.1, .1), h * .5)
        barra((0, 0, -.1), topo, .13, casca, None, 8)
        folha = textura('leafy_grass', 1.2, ((.35, .62, .30), (.42, .60, .24), (.26, .55, .34))[i % 3])
        t = bpy.data.textures.get('folhas') or bpy.data.textures.new('folhas', 'CLOUDS')
        t.noise_scale = .28
        for k in range(8):
            c = (r.uniform(-.85, .85), r.uniform(-.85, .85), h * .5 + r.uniform(.2, h * .44))
            if k < 4:
                barra(topo, c, .05, casca, None, 6)
            o = esfera(c, r.uniform(.6, 1.0), folha, None, 18)
            m = o.modifiers.new('folhas', 'DISPLACE')
            m.texture, m.strength = t, .5
    return molde(f'folhosa{i}', f)


def pinheiro(i):
    def f():
        r = random.Random(i + 9)
        barra((0, 0, -.1), (0, 0, 1.3), .13, liso((.09, .05, .03), .9), None, 8)
        verde = textura('leafy_grass', 1.0, ((.20, .46, .30), (.16, .40, .30))[i % 2])
        for k in range(6):
            z, R, N = .8 + k * .78, 1.55 * (1 - k / 6.6), 22
            v = [(0, 0, z + 1.35)]
            for j in range(N):
                a, q = j * 2 * math.pi / N, R * ((1.0 if j % 2 else .72) + r.uniform(-.06, .06))
                v.append((q * math.cos(a), q * math.sin(a), z + (-.16 if j % 2 else .06)))
            v.append((0, 0, z + .25))
            malha('saia', v, [(0, j + 1, (j + 1) % N + 1) for j in range(N)] + [(N + 1, (j + 1) % N + 1, j + 1) for j in range(N)], verde)
    return molde(f'pinheiro{i}', f)


def arvore(x, y, h, semente):
    r = random.Random(semente)
    m = reais('perto')[semente % len(reais('perto'))]
    z = ALTURA.setdefault(m.name, max(v.co.z for v in m.vertices))
    e = h * 1.12 / z
    return por(m, (x, y, F), r.uniform(0, 6.28), (e * 1.1, e * 1.1, e))


# ------------------------------------------------------------------ grama de verdade (lâminas)
def tufo(i, lado=2.0, n=420, alto=.19):
    def f():
        r = random.Random(i + 300)
        v, fa = [], []
        for _ in range(n):
            x, y, a = r.uniform(-lado / 2, lado / 2), r.uniform(-lado / 2, lado / 2), r.uniform(0, 6.28)
            h, w = alto * r.uniform(.45, 1.15), r.uniform(.009, .018)
            dx, dy = math.cos(a) * w, math.sin(a) * w
            q = r.uniform(.15, .6) * h
            px, py = -math.sin(a) * q, math.cos(a) * q
            b = len(v)
            v += [(x - dx, y - dy, -.02), (x + dx, y + dy, -.02), (x + px * .35 + dx * .7, y + py * .35 + dy * .7, h * .6), (x + px * .35 - dx * .7, y + py * .35 - dy * .7, h * .6), (x + px, y + py, h)]
            fa += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
        malha('laminas', v, fa, liso(((.075, .17, .045), (.10, .20, .05), (.055, .15, .06))[i % 3], .75))
        if i % 3 == 0:  # florzinhas
            for _ in range(5):
                esfera((r.uniform(-.9, .9), r.uniform(-.9, .9), alto * .95), .022, liso(r.choice(((.85, .8, .7), (.8, .6, .12), (.6, .25, .6))), .7), None, 8)
    return molde(f'tufo{i}_{n}', f)


def gramado(x0, x1, y0, y1, semente=1, n=420, vazios=()):
    """Cobre um retângulo com placas de grama de 2 x 2 m. vazios = [(x0, x1, y0, y1)] sem grama."""
    r = random.Random(semente)
    ms = [tufo(i, n=n) for i in range(6)]
    x = x0 + 1
    while x < x1:
        y = y0 + 1 if y1 - y0 > 2 else (y0 + y1) / 2
        while y <= max(y1 - .6, y0 + 1):
            if not any(a - 1 < x < b + 1 and c - 1 < y < d + 1 for a, b, c, d in vazios) and not any(dentro(L, x, y, 1.0) for L in LAGOS):
                por(r.choice(ms), (x, y, F - .01), r.randrange(4) * math.pi / 2, (1, min(1, (y1 - y0) / 2), r.uniform(.8, 1.25)))
            y += 1.9
        x += 1.9


# ------------------------------------------------------------------ lagos
def dentro(L, x, y, folga=0.0):
    cx, cy, a, b = L
    return ((x - cx) / (a + folga)) ** 2 + ((y - cy) / (b + folga)) ** 2 < 1


def lago(L, i, plantas=True):
    cx, cy, a, b = L
    r = random.Random(i + 5)
    f1, f2, N = r.uniform(0, 6), r.uniform(0, 6), 72

    def borda(k, g):
        t = k * 2 * math.pi / N
        s = (1 + .06 * math.sin(3 * t + f1) + .04 * math.sin(5 * t + f2))
        return cx + (a * s * .93 + g) * math.cos(t), cy + (b * s * .9 + g) * math.sin(t)
    agua = K._mat.get('agua')
    if not agua:
        agua, n, l, bs = K._base('agua')
        bs.inputs['Base Color'].default_value = (.012, .045, .075, 1)
        bs.inputs['Roughness'].default_value = .07
        bs.inputs['Specular IOR Level'].default_value = .9
        bs.inputs['Emission Color'].default_value, bs.inputs['Emission Strength'].default_value = (.07, .20, .38, 1), .55
        co, ru, bu = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
        ru.inputs['Scale'].default_value = 1.6
        bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .16, .12
        l.new(co.outputs['Object'], ru.inputs['Vector'])
        l.new(ru.outputs['Fac'] if 'Fac' in ru.outputs else ru.outputs[0], bu.inputs['Height'])
        l.new(bu.outputs['Normal'], bs.inputs['Normal'])
        K._mat['agua'] = agua
    for nome, g, z, m in (('margem', .9, F + .012, liso((.20, .16, .10), .95)), ('agua', 0, F + .03, agua)):
        malha(nome, [(*borda(k, g), z) for k in range(N)], [tuple(range(N))], m)
    pedra = [liso((.22, .22, .24), .85), liso((.30, .28, .26), .9)]
    for k in range(0, N, 2):
        if r.random() < .55:
            x, y = borda(k, r.uniform(.1, .7))
            o = esfera((0, 0, 0), 1, pedra[k % 4 // 2], None, 10)
            o.location, o.rotation_euler.z = (x, y, F), r.uniform(0, 3)
            o.scale = (r.uniform(.2, .55), r.uniform(.18, .4), r.uniform(.12, .3))
    if plantas:
        for k in range(N):
            if r.random() < .5:
                x, y = borda(k, r.uniform(-.1, .5))
                por(tufo(k % 3 + 1, 2.0, 420), (x, y, F), r.uniform(0, 6), (.32, .32, r.uniform(2.2, 4.2)))
        for _ in range(9):  # vitórias-régias
            t, q = r.uniform(0, 6.28), r.uniform(.45, .8)
            x, y, R = cx + a * q * .9 * math.cos(t), cy + b * q * .85 * math.sin(t), r.uniform(.22, .45)
            barra((x, y, F + .032), (x, y, F + .05), R, liso((.06, .20, .07), .5), None, 16)


# ------------------------------------------------------------------ bairro em volta
def molde_casa(casa, i):
    k = f'casa{i}'
    if k not in MOLDES:
        antes = set(bpy.data.objects)
        casa(0, 1, i)
        col = bpy.data.collections.new(k)
        for o in [o for o in bpy.data.objects if o not in antes]:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
        MOLDES[k] = col
    return MOLDES[k]


def por_casa(casa, i, x, rua, lado):
    o = K.vazio('casa', (x, rua, 0))
    o.instance_type, o.instance_collection = 'COLLECTION', molde_casa(casa, i)
    if lado < 0:
        o.rotation_euler.z = math.pi


def ocupado(x, y, folga=1.6):
    """Rua, calçada, casa, lago ou praça: onde não nasce árvore."""
    if abs(y) < 18.5 and x < 64:
        return True
    if 12 < x < 34 and abs(y) < 44:  # vista livre da rua para os lagos da praça
        return True
    if any(abs(y - r) < 5.3 + folga for r in (0, *RUAS_Y)) or any(abs(x - r) < 5.3 + folga for r in RUAS_X):
        return True
    if x < 125 and any(5 < abs(y - r) < 18.5 for r in RUAS_Y) and not (18 < x < 84 and abs(abs(y) - 34) < 8):
        return True
    return abs(x - 66) < 5 and abs(y - 10) < 5 or any(dentro(L, x, y, 1.8) for L in LAGOS)


def bairro(casa, asfalto, calcada, grama):
    """Tudo além da rua principal."""
    r = random.Random(11)
    faixa = liso((.8, .78, .7), .8)
    faixas_y = sorted([0, *RUAS_Y])
    cortes = [X0, *[v for c in RUAS_X for v in (c - 5.3, c + 5.3)], X1]
    limites = [-Y1, *[v for c in faixas_y for v in (c - 5.3, c + 5.3)], Y1]
    for a, b in zip(limites[::2], limites[1::2]):
        for c, d in zip(cortes[::2], cortes[1::2]):
            caixa('quintal', (c, a, -.1), (d, b, F - .01), grama)
            for p, q in ((a, a - 1.8), (b, b + 1.8)):  # calçadas ao longo das ruas em X
                if abs(p) < Y1 - 1:
                    caixa('calcada', (c, min(p, q), -.1), (d, max(p, q), F), calcada, None, .02)
    caixa('quintal', (64, -5.3, -.1), (94.7, 5.3, F - .01), grama)
    caixa('rua', (105.3, -3.5, -.1), (X1, 3.5, 0), asfalto)
    for s in (-1, 1):
        p, q = sorted((s * 3.5, s * 5.3))
        caixa('calcada', (105.3, p, -.1), (X1, q, F), calcada, None, .02)
    for y in RUAS_Y:
        caixa('rua', (X0, y - 3.5, -.1), (X1, y + 3.5, 0), asfalto)
        caixa('faixa', (X0, y - .05, 0), (X1, y + .05, .006), faixa)
    for x in RUAS_X:
        caixa('travessa', (x - 3.5, -Y1, -.1), (x + 3.5, Y1, .004), asfalto)
        for a, b in zip(limites[::2], limites[1::2]):
            for s in (-1, 1):
                p, q = sorted((x + s * 3.5, x + s * 5.3))
                caixa('calcada', (p, a, -.1), (q, b, F), calcada, None, .02)
    # casas nas ruas paralelas
    k = 0
    for rua in RUAS_Y:
        for lado in (1, -1):
            for x in range(-160, 126, 13):
                x += r.uniform(-.8, .8)
                k += 1
                if any(abs(x - c) < 11 for c in RUAS_X) or (18 < x < 84 and abs(rua + lado * 14) < 40):
                    continue
                if any(dentro(L, x + dx, rua + lado * dy, 1.5) for L in LAGOS for dx in (-5, 0, 5) for dy in (8, 17)):
                    continue
                por_casa(casa, k % 8, x, rua, lado)
            for x in range(-156, 126, 26):
                if not any(abs(x - c) < 7 for c in RUAS_X):
                    modelo('street_lamp_01', (x, rua + lado * 4.9, F), 90)
                    esfera((x, rua + lado * 4.9, F + 3.45), .24, brilho((1, .72, .38), 6), None, 10)
    for i, L in enumerate(LAGOS):
        lago(L, i, i < 4)
    # árvores: bosques em volta dos lagos e espalhadas, e mata fechada no fundo
    n = 0
    while n < 620:
        if n < 170:
            L = LAGOS[n % len(LAGOS)]
            t, q = r.uniform(0, 6.28), r.uniform(1.15, 1.7)
            if n % len(LAGOS) < 2:  # nos lagos da praça, a margem de cá fica aberta para a câmera
                t = r.uniform(-1.2, 1.2) if n % 4 else (1 if L[1] > 0 else -1) * r.uniform(.3, 2.4)
            x, y = L[0] + L[2] * q * math.cos(t), L[1] + L[3] * q * math.sin(t)
        elif n < 400:
            x, y = r.uniform(-165, 130), r.uniform(-125, 125)
        else:
            x, y = r.uniform(118, 215), r.uniform(-150, 150)
            if r.random() < .4:
                x, y = r.uniform(-180, 200), r.choice((-1, 1)) * r.uniform(116, 155)
        if ocupado(x, y) or (x < 26 and abs(y) < 18):
            continue
        n += 1
        h = r.uniform(.8, 1.35) * (1.3 if n > 400 else 1)
        por(pinheiro(n % 3) if r.random() < (.6 if n > 400 else .3) else reais('longe')[n % len(reais('longe'))], (x, y, F), r.uniform(0, 6.28), (h * 1.35, h * 1.35, h * 1.35 * r.uniform(.9, 1.2)))
    mato = textura('leafy_grass', 6, (.22, .40, .26))
    for x, y, a, b, h in ((215, 30, 70, 90, 26), (230, -80, 60, 80, 34), (190, 135, 90, 50, 22), (60, 185, 120, 45, 20), (40, -190, 140, 45, 24), (-150, 190, 90, 45, 18), (-170, -180, 90, 45, 18)):
        o = esfera((0, 0, 0), 1, mato, None, 40)
        o.location, o.scale = (x, y, -2), (a, b, h)
    # grama alta onde a câmera passa perto
    gramado(-34, 25, 5.4, 8.4, 1, vazios=((1.9, 3.4, 4, 9), (-8, -7.2, 5, 9)))
    gramado(-34, 25, -8.4, -5.4, 2)
    gramado(26, 60, 3, 17, 3, vazios=((36, 49, -4, 4),))
    gramado(26, 60, -17, -3, 4, vazios=((36, 49, -4, 4),))
    for i, L in enumerate(LAGOS[:4]):
        for _ in range(46):
            t, q = r.uniform(0, 6.28), r.uniform(1.12, 1.4)
            x, y = L[0] + L[2] * q * math.cos(t), L[1] + L[3] * q * math.sin(t)
            if abs(y) > 18 and not any(abs(y - c) < 6.4 for c in RUAS_Y):
                por(tufo(_ % 6), (x, y, F - .01), r.uniform(0, 6), (1.2, 1.2, 1.7))
