"""O exército das IAs: lugares em 3D realista, sem bonecos recortados. Metros; segundos do vídeo (a voz entra em VOZ)."""
import csv
import math
import os
import random

import bpy
from mathutils import Vector

import kit as K
import materiais as T
import robo3d as R
import tora3d
from kit import barra, brilho, caixa, esfera, mover

VOZ = 1.5       # segundo do vídeo em que a voz começa
BATE = 1.25     # o dardo crava
ESC = 1.72 / 1.75
TESTA = Vector((.004, -.118, (.853 + .06 + .772) * ESC))
G = math.radians

# A fala do Sherex entrou depois de pronto: a partir de 28,95 s tudo anda 5,6 s. Tempos 1000+ são os do trecho novo (1030 = 30 s do vídeo).
# Prévia 2: as memórias ficaram maiores. Tempos 2000+ são segundos do vídeo (16,9 a 40,75 s); tudo depois de 25,94 anda mais 14,8 s.
CORTE, MAIS, MEM = 28.95, 5.6, 14.8


def real(t):
    if t >= 2000:
        return t - 2000
    if t >= 1000:
        return t - 1000 + MEM
    return t + MAIS + MEM if t >= CORTE - 1e-6 else t + MEM if t >= 25.94 else t


def de_volta(t):
    if t < 16.9:
        return t
    if t < 40.74:
        return t + 2000
    t -= MEM
    return t if t < CORTE else 1000 + t if t < CORTE + MAIS else t - MAIS


K.q = lambda t: real(t) * K.QPS + 1


def liso(*a, **k):
    return T.vivo(K.liso(*a, **k))


def dardo(nome, cor=(.55, .02, .02)):
    """Dardo de aço com a ponta na origem, apontando para +Y."""
    r = K.vazio(nome)
    aco, preto, pena = liso((.62, .63, .66), .22, 1), liso((.02, .02, .022), .45, .6), liso(cor, .5)
    barra((0, -.030, 0), (0, .012, 0), .0016, aco, r, 10)
    barra((0, -.085, 0), (0, -.030, 0), .0062, aco, r, 20)
    for k in range(7):
        barra((0, -.080 + k * .007, 0), (0, -.077 + k * .007, 0), .0070, preto, r, 20)
    barra((0, -.135, 0), (0, -.085, 0), .0030, preto, r, 12)
    for k in range(4):
        a = k * math.pi / 2 + .785
        u = Vector((math.cos(a), 0, math.sin(a)))
        pts = [Vector((0, -.125, 0)), Vector((0, -.172, 0)), Vector((0, -.180, 0)) + u * .020, Vector((0, -.150, 0)) + u * .023]
        n = Vector((-u.z, 0, u.x)) * .0006
        v = [tuple(p + n) for p in pts] + [tuple(p - n) for p in pts]
        K.malha('pena', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], pena, r)
    return r


def corda(z, rx, ry, y=0.0, voltas=3, pai=None, r=.011, semente=1):
    """Corda enrolada: três fios torcidos dando voltas num contorno oval."""
    m, rr = liso((.42, .30, .17), .85), random.Random(semente)
    torto = rr.uniform(-.02, .02)
    for v in range(voltas):
        for f in range(3):
            N, pts = 90, []
            for i in range(N + 1):
                a = 2 * math.pi * i / N
                t = a * 22 + f * 2.094
                d = r * .55 * math.cos(t)
                pts.append((math.cos(a) * (rx + d), y + math.sin(a) * (ry + d), z + v * r * 2.1 + r * .55 * math.sin(t) + torto * math.cos(a)))
            c = bpy.data.curves.new('corda', 'CURVE')
            c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r * .60, 2
            s = c.splines.new('POLY')
            s.points.add(N)
            for p, q in zip(s.points, pts):
                p.co = (*q, 1)
            o = bpy.data.objects.new('corda', c)
            c.materials.append(m)
            K.ligar(o, pai)


def alvo(x, y, nome, semente):
    """Boneco de madeira amarrado num poste, com o alvo redondo atrás."""
    pai = K.vazio(nome + '_base', (x, y, 0))
    av = tora3d.criar(nome, (0, 0, 0), 1.72, pai, vira=0)
    tora3d.maos(av, -9, 'solto', dx=-.028)
    madeira = K.textura('weathered_plank_siding', 1.2, (.55, .42, .32))
    caixa('poste', (-.07, .16, 0), (.07, .30, 2.25), madeira, pai, .012)
    caixa('pe_poste', (-.35, .05, 0), (.35, .42, .09), liso((.06, .06, .065), .5, .8), pai, .012)
    r = random.Random(semente)
    for i, (raio, cor) in enumerate(((.50, (.025, .025, .028)), (.40, (.62, .58, .50)), (.30, (.36, .02, .015)), (.20, (.62, .58, .50)), (.10, (.36, .02, .015)))):
        barra((0, .155 - i * .004, 1.60), (0, .135 - i * .004, 1.60), raio, liso(cor, .8), pai, 64)
    for z, rx, ry, n in ((.98, .238, .200, 4), (1.17, .232, .205, 4), (.62, .155, .175, 2), (.20, .160, .165, 2)):
        corda(z, rx, ry, .05, n, pai, .011, r.randrange(99))
    return pai, av


def sala():
    conc = K.textura('concrete_pavement', 2.6, (.80, .82, .86))
    piso = K.textura('concrete_pavement', 3.2, (.50, .51, .54))
    aco, escuro = T.placas((.20, .21, .23), 1.3, 1.1, 'y', .36, .8), liso((.045, .047, .052), .42, .8)
    caixa('piso', (-12, -10, -.1), (12, 3, 0), piso)
    caixa('fundo', (-12, 2.4, 0), (12, 2.8, 6), conc)
    caixa('chapa', (-12, 2.34, 0), (12, 2.41, 1.1), aco)
    for s in (-1, 1):
        a, b = sorted((s * 12, s * 12.3))
        caixa('lado', (a, -10, 0), (b, 3, 6), conc)
    caixa('tras', (-12, -10.3, 0), (12, -10, 6), conc)
    caixa('teto', (-12, -10, 5.2), (12, 3, 5.4), conc)
    for x in (-9.9, -5.5, -1.1, 1.1, 5.5, 9.9):  # colunas e vigas
        caixa('coluna', (x * 1.0 - .16, 2.0, 0), (x + .16, 2.4, 5.2), escuro, None, .02)
    for y in (-8, -5, -2, 1):
        caixa('viga', (-12, y - .12, 4.75), (12, y + .12, 5.2), escuro, None, .02)
    for x in (-2, 0, 2):
        for k in range(2):
            barra((x * 3 + k * .16, -10, 4.6), (x * 3 + k * .16, 3, 4.6), .05, liso((.16, .05, .04) if k else (.12, .12, .13), .4, .7), None, 16)
    for k in range(5):  # linhas das raias
        x = -5.5 + k * 2.75
        caixa('linha', (x - .03, -6, .001), (x + .03, 1.8, .004), liso((.38, .30, .05), .7))
    caixa('marca', (-12, -4.05, .001), (12, -3.97, .004), liso((.45, .03, .02), .7))
    for x in (-5.5, -2.75, 0, 2.75, 5.5):  # luminária de cada alvo
        caixa('luminaria', (x - .22, -1.25, 4.1), (x + .22, -1.0, 4.2), escuro, None, .02)
        caixa('tubo', (x - .18, -1.2, 4.085), (x + .18, -1.05, 4.1), brilho((1, .93, .82), 7))
        barra((x, -1.12, 4.2), (x, -1.12, 5.2), .012, escuro)


def bandeira(x, y, z, h=2.4, w=.8):
    """Estandarte escuro com o olho vermelho (desenho nosso)."""
    o = caixa('pano', (x - w / 2, y, z - h), (x + w / 2, y + .015, z), T.tecido((.05, .05, .055), .8))
    barra((x - w / 2 - .06, y, z), (x + w / 2 + .06, y, z), .02, liso((.2, .2, .21), .3, 1))
    K.rosca((x, y - .012, z - h * .42), .23, .022, liso((.45, .02, .015), .6), None, (G(90), 0, 0))
    barra((x, y - .016, z - h * .42), (x, y, z - h * .42), .11, brilho((1, .04, .03), .9), None, 40)
    return o


# ------------------------------------------------------------------ robô mais real: metal gasto, peito blindado
def gasto(m, escuro=.55):
    """Metal de guerra: riscos, manchas foscas e sujeira nos cantos, no lugar do cromo limpo."""
    if m.get('gasto') or not m.use_nodes:
        return m
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next((x for x in n if x.type == 'BSDF_PRINCIPLED'), None)
    if b is None or b.inputs['Emission Strength'].default_value > 0 and max(b.inputs['Emission Color'].default_value[:3]) > 0 and max(b.inputs['Base Color'].default_value[:3]) == 0:
        return m
    m['gasto'] = True
    cor, rg = tuple(b.inputs['Base Color'].default_value)[:3], b.inputs['Roughness'].default_value
    def no(tipo, **k):
        x = n.new('ShaderNode' + tipo)
        for a, v in k.items():
            x.inputs[a].default_value = v
        return x
    co = no('TexCoord')
    grande, fino = no('TexNoise', Scale=9, Detail=8, Roughness=.68), no('TexNoise', Scale=60, Detail=4, Roughness=.6)
    mp = no('Mapping')
    mp.inputs['Scale'].default_value = (14, 14, 150)
    mp.inputs['Rotation'].default_value = (.5, .4, 0)
    risco = no('TexNoise', Scale=1.6, Detail=3, Roughness=.5)
    for x in (grande, fino):
        l.new(co.outputs['Object'], x.inputs['Vector'])
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], risco.inputs['Vector'])
    ru = no('MapRange', **{'From Min': .36, 'From Max': .64, 'To Min': max(.16, rg * .75), 'To Max': min(.78, rg + .36)})
    l.new(grande.outputs[0], ru.inputs['Value'])
    rr = no('MapRange', **{'From Min': .60, 'From Max': .68, 'To Min': 0, 'To Max': 1})
    l.new(risco.outputs[0], rr.inputs['Value'])
    l.new(ru.outputs[0], b.inputs['Roughness'])
    ra = no('ValToRGB')
    e = ra.color_ramp.elements
    e[0].position, e[0].color = .38, (cor[0] * .16 + .010, cor[1] * .12 + .006, cor[2] * .09 + .004, 1)
    e[1].position, e[1].color = .60, (*[c * escuro for c in cor], 1)
    l.new(grande.outputs[0], ra.inputs['Fac'])
    mi = no('Mix')
    mi.data_type = 'RGBA'
    A, B = [x for x in mi.inputs if x.type == 'RGBA'][:2]
    l.new(ra.outputs[0], A)
    B.default_value = (*[min(1, c * 1.15 + .05) for c in cor], 1)
    l.new(rr.outputs[0], next(x for x in mi.inputs if x.name == 'Factor' and x.type == 'VALUE'))
    ao, mu = no('AmbientOcclusion', Distance=.035), no('Mix')
    mu.data_type, mu.blend_type = 'RGBA', 'MULTIPLY'
    C, D = [x for x in mu.inputs if x.type == 'RGBA'][:2]
    next(x for x in mu.inputs if x.name == 'Factor' and x.type == 'VALUE').default_value = .85
    l.new(next(x for x in mi.outputs if x.type == 'RGBA'), C)
    l.new(ao.outputs['Color'], D)
    l.new(next(x for x in mu.outputs if x.type == 'RGBA'), b.inputs['Base Color'])
    bp = no('Bump', Strength=.45, Distance=.0012)
    l.new(fino.outputs[0], bp.inputs['Height'])
    l.new(bp.outputs[0], b.inputs['Normal'])
    return m


BLINDA = {}


def blindagem():
    """Placas angulosas do peito e dos ombros (malhas guardadas, uma vez por cena)."""
    if BLINDA:
        return BLINDA
    chapa, escuro = K.liso((.34, .35, .38), .34, 1.0), K.liso((.05, .052, .06), .45, .9)

    def peito():
        for q in (-1, 1):
            f = [(q * .016, .262), (q * .105, .262), (q * .205, .335), (q * .232, .418), (q * .105, .448), (q * .016, .428)]
            y = [-.150, -.132, -.098, -.070, -.108, -.142]
            v = [(x, a, z) for (x, z), a in zip(f, y)] + [(x * .96, a + .060, z) for (x, z), a in zip(f, y)]
            n = 6
            fa = [(0, 1, 4, 5), (1, 2, 3, 4), (11, 10, 7, 6), (10, 9, 8, 7)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            K.chanfro(K.malha('peitoral', v, fa, chapa), .006, 2)
            for x, z, a in ((.045, .285, -.146), (.175, .335, -.112), (.205, .405, -.088), (.050, .425, -.138)):
                barra((q * x, a - .006, z), (q * x, a + .02, z), .0065, escuro, None, 12)
            for k in range(3):  # respiro
                barra((q * (.070 + k * .004), -.1475 + k * .004, .345 + k * .018), (q * (.135 + k * .004), -.1275 + k * .004, .352 + k * .018), .0042, escuro, None, 8)
        barra((0, -.150, .375), (0, -.10, .375), .032, escuro, None, 28)
        barra((0, -.153, .375), (0, -.149, .375), .0135, brilho((1, .035, .02), 1), None, 24)

    def ombreira():
        v = [(-.062, -.075, .055), (.062, -.075, .055), (.062, .070, .055), (-.062, .070, .055), (-.078, -.085, -.055), (.078, -.085, -.055), (.078, .080, -.055), (-.078, .080, -.055)]
        K.chanfro(K.malha('ombreira', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], chapa), .014, 2)
        caixa('faixa', (-.080, -.089, -.018), (.080, .084, -.006), escuro)

    for nome, f in (('peito', peito), ('ombreira', ombreira)):
        antes = set(bpy.data.objects)
        f()
        BLINDA[nome] = R.juntar('blinda_' + nome, [o for o in bpy.data.objects if o not in antes])
    return BLINDA


def robo(nome, pos, altura=1.9, vira=0, aparece=None, luz=1.0, pai=None):
    r = R.criar(nome, pos, altura, pai, vira, None, luz)
    bl = blindagem()
    for me in list(R.MOLDES.values()) + list(bl.values()):
        for m in me.materials:
            gasto(m)
    for j, peca in (('tronco', 'peito'), ('ombro_e', 'ombreira'), ('ombro_d', 'ombreira')):
        K.ligar(bpy.data.objects.new(f'{nome}_{peca}', bl[peca]), r[j])
    for m in r['cabeca'].data.materials:  # olho vermelho de verdade, sem estourar para o rosa
        p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        if max(p.inputs['Emission Color'].default_value[:2]) > .9 and p.inputs['Emission Strength'].default_value > 1:
            p.inputs['Emission Strength'].default_value, p.inputs['Emission Color'].default_value = 1.7, (1, .012, .006, 1)
    if aparece:
        K.mostrar(r['raiz'], aparece)
    return r


def olho_proprio(r, chaves):
    """Olho deste robô com força própria: [(segundo, força)]."""
    o = r['cabeca']
    for s in o.material_slots:
        p = next(x for x in s.material.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        if p.inputs['Emission Strength'].default_value > 1:
            m = s.material.copy()
            s.link = 'OBJECT'
            s.material = m
            K.forca(m, chaves)
            break
    for l in bpy.data.objects:
        if l.name.startswith(r['raiz'].name + '_olhos'):
            e = l.data.energy
            K.energia(l, [(t, e * v / 1.7) for t, v in chaves])


_arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voz', 'palavras.csv')
PALAVRAS = [(w['palavra'], de_volta(float(w['inicio'])), de_volta(float(w['inicio'])) + float(w['fim']) - float(w['inicio']), w['quem']) for w in csv.DictReader(open(_arq, encoding='utf-8'))]


def fala(r, t0, t1, quem='robo', forca=1.0):
    """O queixo abre em cada palavra; palavra comprida abre mais de uma vez."""
    R.pose(r, t0, queixo=(0, 0, 0))
    for p, a, b, q in PALAVRAS:
        if q == quem and t0 <= a <= t1:
            n = max(1, round((b - a) / .17))
            for k in range(n):
                x = a + (b - a) * k / n
                R.pose(r, x, queixo=(1.5, 0, 0))
                R.pose(r, x + (b - a) / n * .45, queixo=((10 + 5 * (k % 2)) * forca, 0, 0))
            R.pose(r, b, queixo=(.5, 0, 0))


def boca(av, abre):
    """Boca aberta do boneco de madeira: [(segundo, 0 a 1)]."""
    pai = K.vazio('boca', (0, -.1010, .548), av['tronco'])
    o = esfera((0, 0, 0), .030, K.liso((.020, .004, .003), .45), pai, 32)
    o.scale = (1.25, .62, 1)
    d = caixa('dentes', (-.024, -.0165, .012), (.024, -.006, .021), K.liso((.86, .82, .72), .25), pai, .003)
    li = esfera((0, -.004, -.017), .014, K.liso((.38, .05, .045), .35), pai, 20)
    li.scale = (1.3, .8, .6)
    mover(pai, [(t, (.6 + .4 * v, max(.02, v), max(.02, v))) for t, v in abre], 'scale')
    return pai


def atua(av, chaves):
    """[(segundo, mãos, ajuste, tronco para a frente, tronco para o lado, olho x, olho z)]"""
    for t, m, k, f, g, x, z in chaves:
        tora3d.maos(av, t, m, **k)
        R.pose(av, t, tronco=(f, 0, g))
        tora3d.olhar(av, t, x, z)


def explode(av, t0, t1, base=0, olho=0):
    """Surto: o corpo inteiro muda a cada palavra gritada."""
    ps = [p for p in PALAVRAS if p[3] == 'gato' and t0 - .1 <= p[1] <= t1]
    poses = (('larga', dict(dz=.22)), ('abre', dict(dz=-.06)), ('larga', dict(dz=.05)), ('abre', dict(dz=.16)), ('larga', dict(dz=.34)), ('abre', dict(dz=-.14)))
    k, ult = 0, -9
    for p, i, f, q in ps:
        if i - ult < .22:
            continue
        ult, (m, aj), forte = i, poses[k % 6], f - i > .42
        s = (-1) ** k
        atua(av, [(i - .07, m, dict(dz=aj['dz'] * .5), base - 7, -4 * s, 3 * s, olho), (i + .05, m, aj, base + (17 if forte else 10), 9 * s, -4 * s, olho)])
        if forte:  # palavra comprida: treme até acabar
            n = int((f - i) / .09)
            for j in range(1, n):
                R.pose(av, i + .05 + j * .09, tronco=(base + 15 + 4 * (-1) ** j, 2.5 * (-1) ** j, 9 * s))
        k += 1


def fala_gato(t0, t1):
    ab = [(t0, 0)]
    for p, i, f, q in PALAVRAS:
        if q == 'gato' and t0 <= i <= t1:
            n = max(1, round((f - i) / .20))
            for k in range(n):
                ab += [(i + (f - i) * k / n + .02, .35), (i + (f - i) * (k + .5) / n, 1.25 if f - i > .4 else 1.0)]
            ab.append((f + .03, .12))
    return ab + [(t1, 0)]


def tremor(a, b, pancadas, base=0):
    """Câmera na mão, com solavanco nos gritos fortes."""
    ch, t, k = [], a, 0
    while t <= b:
        ch.append([t, base + 2.2 * math.sin(k * 1.7) + 1.4 * math.sin(k * 2.9)])
        t += .30
        k += 1
    for p in pancadas:
        ch = [c for c in ch if not p - .05 < c[0] < p + .42] + [[p, base + 8], [p + .10, base - 7], [p + .20, base + 4], [p + .30, base - 2]]
    return sorted(ch)


def lanca(d, p0, p1, t0, t1, arco=.16):
    """Dardo em voo reto entre dois pontos."""
    for k in range(9):
        u = k / 8
        p = Vector(p0).lerp(Vector(p1), u)
        p.z += arco * 4 * u * (1 - u)
        d.location = p
        d.keyframe_insert('location', frame=K.q(t0 + (t1 - t0) * u))


def mirar(r, t, solta=0.0):
    """Braço direito com o dardo ao lado do olho (solta=0) até esticado depois do lançamento (solta=1)."""
    s = solta
    R.pose(r, t, ombro_d=(-78 - 12 * s, 0, 10 - 4 * s), cotovelo_d=(-122 + 112 * s, 0, 0), mao_d=(-20 + 50 * s, 0, 0), tronco=(-4 + 12 * s, 0, 14 - 24 * s))


def estande():
    K.ceu(None, .16, cor=(.35, .45, .65))
    sala()
    for x in (-4.1, -1.4, 1.4, 4.1):
        bandeira(x, 2.28, 4.35)
    alvo_x = (0, -2.75, 2.75, -5.5, 5.5)
    for k, (nome, x, z, w) in enumerate((('procurado1', -.62, 3.05, .62), ('polaroide2', .62, 3.15, .66), ('procurado2', -3.15, 3.0, .66), ('polaroide5', -2.28, 3.1, .62), ('procurado3', 3.15, 3.0, .66), ('polaroide4', 2.28, 3.1, .62), ('procurado1', -6.2, 2.9, .8), ('procurado2', 6.2, 2.9, .8))):
        cartaz(nome, x, z, 2.385, w, (-3, 4, 2, -4, 3, -2, 4, -3)[k])
    cartaz('garras', -4.95, 2.6, 2.39, .9, 0, None, 0, True)
    cartaz('garras', 4.95, 2.6, 2.39, .9, 12, None, 0, True)
    av = None
    for i, x in enumerate(alvo_x):
        p, a = alvo(x, 0, f'alvo{i}', i + 3)
        if not i:
            av = a
        else:
            rr = random.Random(i)
            for _ in range(5):  # dardos e facas de treinos anteriores
                d = dardo('velho')
                d.scale = (1.4,) * 3
                d.location = (x + rr.uniform(-.42, .42), .128, 1.60 + rr.choice((-1, 1)) * rr.uniform(.22, .42))
                d.rotation_euler = (G(rr.uniform(-14, 14)), 0, G(rr.uniform(-14, 14)))
            tora3d.olhar(a, -9, rr.uniform(-20, 20), -6)
    # os olhos do boneco: procura, vê o dardo chegar, fica vesgo olhando a testa
    for t, x, z, tt in ((0, 0, 4, 0), (.8, 0, 4, 0), (BATE - .1, 0, 2, 0), (BATE + .08, 0, 24, -20), (2.4, 0, 24, -20), (2.5, 16, 0, 0), (3.3, 16, 0, 0), (3.4, -16, 0, 0), (4.6, -16, 2, 0)):
        tora3d.olhar(av, t, x, z, tt)
    # comandante
    c = robo('comandante', (.30, -4.75, 0), 2.0, 180, None, 1.6)
    for t, s in ((-.4, 0), (.40, 0), (.62, -.12), (.76, 1.0), (.95, 1.08), (1.4, .9)):
        mirar(c, t, s)
    R.pose(c, -.4, cabeca=(3, 0, -6), queixo=(0, 0, 0))
    R.pose(c, .62, cabeca=(6, 0, -8))
    R.pose(c, .8, cabeca=(-2, 0, 4))
    R.pose(c, 2.6, ombro_d=(-40, 0, 12), cotovelo_d=(-40, 0, 0), mao_d=(0, 0, 0), tronco=(0, 0, 0), cabeca=(0, 0, 0))
    R.pose(c, 3.2, ombro_d=(4, 0, 12), cotovelo_d=(-18, 0, 0))
    # outros robôs treinando nas raias do lado
    for i, x in enumerate(alvo_x[1:]):
        r = robo(f'treino{i}', (x + .3, -4.6 - .3 * (i % 2), 0), 1.9, 180, None, .8)
        for b in [.55 + i * .47 + k * 2.0 for k in range(5)] + [44.20]:
            for dt, s in ((0, 0), (.45, 0), (.62, -.1), (.75, 1.05), (1.15, .95), (1.6, .1)):
                mirar(r, b + dt, s)
        bpy.context.scene.frame_set(round(K.q(44.90)))  # "Treinamos a mira": todos lançam juntos
        bpy.context.view_layer.update()
        d = dardo('salva')
        d.scale = (1.6,) * 3
        lanca(d, r['mao_d'].matrix_world @ Vector((0, 0, -.10)) + Vector((0, .2, 0)), (x + (-.26, .24, -.2, .27)[i], .128, 1.60 + (.27, .22, -.26, .18)[i]), 44.92, 45.22, .05)
        K.mostrar(d, [(44.90, 60)])
    # o dardo do comandante sai da mão dele
    bpy.context.scene.frame_set(round(K.q(.70)))
    bpy.context.view_layer.update()
    mao = c['mao_d'].matrix_world @ Vector((0, -.02, -.10))
    d = dardo('dardo')
    d.scale = (1.4,) * 3
    for t in (-.4, .2, .40, .55, .64, .70):
        bpy.context.scene.frame_set(round(K.q(t)))
        bpy.context.view_layer.update()
        p = c['mao_d'].matrix_world @ Vector((0, -.02, -.10))
        d.location = p + (Vector((-.046, .150, .004)) if t < .6 else Vector((0, .20, 0)))
        d.keyframe_insert('location', frame=K.q(t))
    ini = mao + Vector((0, .20, 0))
    for k in range(1, 12):
        u = k / 11
        p = ini.lerp(TESTA + Vector((0, .016, 0)), u)
        p.z += .16 * 4 * u * (1 - u)
        d.location = p
        d.keyframe_insert('location', frame=K.q(.70 + (BATE - .70) * u))
    for fc in K.curvas(d):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    for k in range(9):  # treme ao cravar
        d.rotation_euler = (G(0 if not k else 9 * (-1) ** k * .62 ** k), G(720), 0)
        if not k:
            d.rotation_euler = (0, G(720), 0)
        d.keyframe_insert('rotation_euler', frame=K.q(BATE + k * .035))
    for t, g in ((-.4, (12, 0, 38)), (.42, (12, 0, 34)), (.70, (0, 0, 0))):  # de lado na mão, para a câmera ver o dardo
        d.rotation_euler = tuple(G(v) for v in g)
        d.keyframe_insert('rotation_euler', frame=K.q(t))
    # luz: um foco duro por cima de cada alvo, contraluz fria e o vermelho dos robôs
    for i, x in enumerate(alvo_x):
        K.lampada('SPOT', (x + .25, -1.7, 4.0), 420 if not i else 300, (1, .87, .70), (x, 0, 1.2), .03, 48, alcance=9, nome='foco_alvo')
    T.recorte((-7.5, -1.0, 4.6), (1.2, -5.2, .8), 1500, (.55, .70, 1), [], [(-9, 1.3, 9, 1.3, .22), (-9, .2, 9, .2, .22), (-1.0, -5, -1.0, 5, .2), (1.2, -5, 1.2, 5, .2)], 70)
    K.lampada('AREA', (2.4, -3.0, 3.2), 70, (.55, .68, 1), (.3, -4.8, 1.6), .8, alcance=7)
    K.lampada('AREA', (0, -9.2, 3.6), 120, (.5, .62, 1), (0, -3, 1), 3, alcance=12)
    K.lampada('AREA', (0, 1.6, 4.6), 90, (.6, .7, 1), (0, 2.4, 1), 4, alcance=8)
    for x in (-4.1, -1.4, 1.4, 4.1):  # luz rasante na parede do fundo: mostra o concreto e os estandartes
        K.lampada('SPOT', (x, .9, 4.6), 900, (.62, .74, 1), (x, 2.4, 2.2), .05, 75, alcance=7, nome='rasante')
    for x in (-5.5, -2.75, 2.75, 5.5):  # contorno frio nos robôs que treinam
        K.lampada('SPOT', (x - .9, -7.6, 4.2), 800, (.60, .74, 1), (x + .3, -4.6, 1.3), .05, 45, alcance=8, nome='contorno')
    K.lampada('SPOT', (-1.5, -3.2, 2.9), 170, (1, .80, .60), (.30, -4.75, 1.75), .03, 40, alcance=5, nome='rosto')
    T.sonda((0, -3.5, 1.8), 8)
    return {}


TX, TY, TZ = TESTA
TOMADAS_ESTANDE = [
    {'nome': '01', 'ini': 0, 'fim': .74, 'passa': 'corte', 'lente': 34,
     'camera': [[-.4, [-.22, -3.72, 1.78]], [.74, [-.16, -3.92, 1.82]], [1.1, [-.14, -3.97, 1.82]]],
     'alvo': [[-.4, [.17, -4.80, 1.82]], [1.1, [.19, -4.80, 1.83]]], 'gira': [[-.4, -7], [1.1, 2]]},
    {'nome': '02', 'ini': .74, 'fim': 2.15, 'passa': 'corte', 'lente': 30,
     'camera': [[.70, [.01, -4.52, 1.95]], [.975, [.04, -2.52, 2.0]], [BATE - .05, [.08, -.98, 1.80]], [BATE + .25, [.07, -.66, 1.70]], [2.6, [.03, -.58, 1.67]]],
     'alvo': [[.70, [TX, TY, TZ]], [BATE + .25, [TX, TY, TZ - .03]], [2.6, [TX, TY, TZ - .05]]], 'gira': [[.70, 12], [BATE, -5], [2.6, 4]]},
    {'nome': '03', 'ini': 2.15, 'fim': 4.6, 'passa': 'corte', 'lente': 26,
     'camera': [[1.8, [-.35, -1.1, 1.60]], [3.2, [-.62, -3.2, 1.62]], [5.0, [-.72, -6.6, 1.95]]],
     'alvo': [[1.8, [0, 0, 1.50]], [5.0, [.05, -1.5, 1.35]]], 'gira': [[1.8, -4], [5.0, 5]]},
    {'nome': '04', 'ini': 4.6, 'fim': 8.6, 'passa': 'corte', 'lente': 24,
     'camera': [[4.2, [-6.4, -6.9, 2.05]], [6.5, [-2.6, -5.9, 1.85]], [7.3, [-.80, -3.6, 1.70]], [8.2, [-.10, -1.55, 1.62]], [9.2, [.03, -.80, 1.60]]],
     'alvo': [[4.2, [-3.4, -1.5, 1.45]], [6.6, [-.4, 0, 1.45]], [8.4, [0, 0, 1.52]], [10.0, [0, 0, 1.58]]], 'gira': [[4.2, 8], [7.2, -5], [10.0, 3]]}]

TOMADAS_ESTANDE.append(
    {'nome': '14', 'ini': 44.2, 'fim': 45.78, 'passa': 'corte', 'lente': 30,
     'camera': [[43.8, [-1.35, -6.6, 1.95]], [44.95, [-1.55, -5.7, 1.88]], [46.2, [-2.0, -3.3, 1.70]]], 'alvo': [[43.8, [-2.6, -2.0, 1.50]], [46.2, [-2.75, 0, 1.55]]], 'gira': [[43.8, -8], [46.2, 4]]})


# ====================================================================== SALA ESCURA (interrogatório e parede dos gritos)
def clipe(nome, ini):
    """Trecho dos vídeos do El Gato, sem nenhuma alteração, numa tela. ini = segundo do vídeo em que começa."""
    m, n, l, b = K._base('clipe_' + nome)
    pasta = os.path.join(K.REC, 'exercito', nome)
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(pasta, '0001.png'))
    t.image.source = 'SEQUENCE'
    u = t.image_user
    u.frame_duration, u.frame_start, u.frame_offset, u.use_auto_refresh, u.use_cyclic = len(os.listdir(pasta)), round(K.q(ini)), 0, True, True
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    l.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1
    return m


def cartaz(nome, x, z, y, w, giro=0.0, pai=None, luz=.03, recorte=False, vira=0, pino=True):
    """Papel preso na parede (a imagem nunca é riscada nem deformada). vira = 0 de frente para -Y; 90 e -90 nas paredes do lado."""
    m = K.imagem(f'exercito/{nome}.png', luz, recorte)
    im = next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE')
    h = w * im.size[1] / im.size[0]
    e = K.vazio('cartaz', (x, y, z), pai)
    e.rotation_euler = (0, G(giro), G(vira))
    if not recorte:
        caixa('papel', (-w / 2 - .002, .0015, -h / 2 - .002), (w / 2 + .002, .004, h / 2 + .002), liso((.55, .52, .45), .85), e)
    K.placa('imagem', w, h, m, (0, 0, 0), (0, 0, 0), e)
    if pino and not recorte:
        esfera((0, -.006, h / 2 - .022), .011, liso((.6, .02, .015), .3), e, 12)
    return h


def sala_escura():
    K.ceu(None, .035, cor=(.4, .5, .7))
    conc = K.textura('concrete_pavement', 2.2, (.50, .52, .56))
    aco = T.placas((.16, .17, .19), 1.1, .9, 'y', .34, .85)
    caixa('piso', (-4, -5, -.1), (4, 2.2, 0), K.textura('concrete_pavement', 2.6, (.30, .31, .34)))
    caixa('fundo', (-4, 2.0, 0), (4, 2.2, 4), conc)
    for s in (-1, 1):
        a, b = sorted((s * 3.6, s * 3.9))
        caixa('lado', (a, -5, 0), (b, 2.2, 4), T.placas((.13, .14, .16), 1.1, .9, 'x', .36, .85))
    caixa('tras', (-4, -5.2, 0), (4, -5, 4), aco)
    caixa('teto', (-4, -5, 3.4), (4, 2.2, 3.6), conc)
    for x in (-2.4, 2.4):
        barra((x, 1.9, 0), (x, 1.9, 3.4), .07, liso((.10, .10, .11), .4, .8), None, 20)
    # mesa de metal
    caixa('tampo', (-1.05, -.98, .74), (1.05, -.22, .79), T.placas((.30, .31, .33), 1.05, .38, 'z', .26, .9, False), None, .012)
    for x in (-.95, .95):
        for y in (-.90, -.30):
            barra((x, y, 0), (x, y, .74), .028, liso((.12, .12, .13), .4, .9), None, 14)
    d = dardo('dardo_mesa')
    d.location, d.rotation_euler, d.scale = (.42, -.72, .812), (0, G(45), G(62)), (1.4,) * 3
    for k in range(5):  # as folhas pulam no soco
        p = caixa('folha', (-.10, -.07, 0), (.10, .07, .002), liso((.58, .57, .52), .85))
        b0 = (-.55 + k * .11, -.55 - .05 * (k % 3), .791 + k * .002)
        p.rotation_euler = (0, 0, G(-30 + k * 23))
        mover(p, [(8, b0), (1033.35, b0), (1033.45, (b0[0], b0[1], b0[2] + .035 + .01 * k)), (1033.58, b0), (1034, b0)], linear=True)
    # comandante sentado
    c = robo('comandante', (0, .18, -.40), 2.0, 0, None, 1.0)
    R.sentar(c)
    caixa('banco', (-.26, .02, .0), (.26, .50, .52), liso((.07, .07, .075), .5, .7), None, .02)
    R.pose(c, -9, ombro_e=(-34, 0, -10), ombro_d=(-34, 0, 10), cotovelo_e=(-52, 0, 16), cotovelo_d=(-52, 0, -16), mao_e=(-6, 0, 0), mao_d=(-6, 0, 0))
    for t, cab, tr in ((8.4, (12, 0, -10), (6, 0, 0)), (8.75, (2, 0, 0), (6, 0, 0)), (9.6, (3, 0, 5), (8, 0, 1)), (10.4, (-3, 0, -4), (9, 0, -1)), (11.2, (3, 0, 2), (11, 0, 0)), (12.0, (6, 0, 0), (13, 0, 0)),
                       (12.6, (-2, 3, 2), (14, 0, 0)), (13.5, (4, -3, -2), (13, 0, 0)), (13.8, (0, 0, -14), (9, 0, -4)), (14.9, (3, 0, -22), (7, 0, -8)), (15.9, (-2, 0, 4), (11, 0, 0)), (16.8, (2, 0, 0), (12, 0, 0)),
                       (25.6, (10, 0, 12), (8, 0, 4)), (26.4, (0, 0, 22), (6, 0, 8)), (27.6, (-4, 0, 26), (6, 0, 9)), (28.9, (2, 0, 0), (8, 0, 0)), (30.0, (-3, 0, -6), (10, 0, 0)), (31.0, (4, 0, 3), (12, 0, 0)), (32.3, (0, 0, 0), (13, 0, 0))):
        R.pose(c, t, cabeca=cab, tronco=tr)
    fala(c, 8.6, 16.9)
    fala(c, 25.9, 32.2)
    fala(c, 1028.9, 1034.4)
    for t, cab, tr in ((1029.1, (0, 0, 20), (6, 0, 8)), (1030.4, (-5, 0, 26), (6, 0, 9)), (1031.6, (2, 0, 8), (7, 0, 3)), (1032.0, (3, 0, 0), (9, 0, 0)), (1032.9, (-6, 0, 3), (2, 0, -6)), (1033.18, (-8, 0, 2), (-3, 0, -8)), (1033.36, (9, 0, 0), (17, 0, 5)), (1033.6, (3, 0, 0), (13, 0, 2)), (1034.4, (1, 0, 0), (12, 0, 0))):
        R.pose(c, t, cabeca=cab, tronco=tr)
    for t, o, v in ((1032.3, -34, -52), (1033.12, -62, -100), (1033.2, -62, -104), (1033.36, -30, -50), (1033.45, -33, -56), (1033.6, -31, -50)):  # o soco na mesa
        R.pose(c, t, ombro_d=(o, 0, 10), cotovelo_d=(v, 0, -16))
    for t, v in ((10.3, -46), (10.5, -62), (10.7, -52), (26.8, -50), (27.0, -66), (27.3, -52)):  # o dedo bate na mesa
        R.pose(c, t, cotovelo_d=(v, 0, -16))
    # parede: retratos do alvo ligados por linha vermelha (some quando as telas acendem)
    quadro = K.vazio('quadro')
    caixa('cortica', (-2.1, 1.955, .95), (2.1, 1.99, 3.05), liso((.17, .11, .065), .95), quadro, .01)
    r, pts = random.Random(8), []
    for i, (x, z) in enumerate(((-1.72, 2.62), (-1.02, 2.50), (-.34, 2.68), (.40, 2.55), (1.06, 2.66), (1.72, 2.50), (-1.66, 1.55), (-.98, 1.62), (.98, 1.60), (1.68, 1.52), (-.36, 1.75), (.36, 1.72))):
        nome, w = (('polaroide1', .52), ('alvo-x1', .34), ('polaroide2', .52), ('procurado2', .42), ('procurado1', .56), ('polaroide3', .52), ('polaroide4', .52), ('procurado3', .42), ('polaroide5', .52), ('alvo-x2', .36), ('polaroide6', .50), ('alvo-x3', .32))[i]
        h = cartaz(nome, x, z, 1.945 - .004 * (i % 3), w, r.uniform(-5, 5) if i != 4 else 0, quadro)
        pts.append((x, 1.925, z + h / 2 - .02))
    for a, b in ((0, 1), (1, 2), (2, 4), (4, 5), (3, 4), (6, 1), (7, 2), (8, 4), (9, 4), (10, 4), (11, 4), (6, 7)):
        barra((pts[a][0], 1.9505, pts[a][2]), (pts[b][0], 1.9505, pts[b][2]), .0035, liso((.55, .02, .015), .7), quadro, 6)
    cartaz('inimigo', 0, 1.16, 1.948, 1.5, 3, quadro, .05, True)
    K.mostrar(quadro, [(8, 17)])
    # telas com os gritos guardados
    telas = K.vazio('telas')
    ms = [clipe('c1', 26), clipe('c2', 26), clipe('c3', 26)] + [K.imagem(f'exercito/rato{i}.png', .9) for i in (1, 2, 3)]
    onda, fundo_ = brilho((.9, .05, .03), 1, True), K.brilho((.05, .012, .012), .5)
    ordem = (0, 3, 1, 9, 2, 4, 9, 2, 0, 5, 1, 3, 0, 4, 2, 0, 5, 2, 3, 9, 9, 1, 2, 5, 0)
    k = 0
    for lin in range(5):
        for col in range(5):
            x, z, i = -2.3 + col * 1.15, .55 + lin * .66, ordem[k]
            pos = K.vazio('tela', (0, 0, 0), telas)
            caixa('moldura', (x - .54, 1.82, z - .31), (x + .54, 1.96, z + .31), liso((.02, .02, .024), .35, .4), pos, .015)
            if i == 9:
                caixa('vidro', (x - .50, 1.80, z - .27), (x + .50, 1.822, z + .27), fundo_, pos)
                for j in range(22):
                    b = caixa('onda', (-.012, 0, -.5), (.012, .006, .5), onda, pos)
                    b.location = (x - .44 + j * .042, 1.792, z)
                    for q in range(16):
                        b.scale = (1, 1, r.uniform(.04, .42))
                        b.keyframe_insert('scale', frame=K.q(25.8 + q * .42 + (j % 4) * .05))
            else:
                K.placa('video', .99, .56, ms[i], (x, 1.795, z), (0, 0, 0), pos)
            acende = 25.6 + .09 * ((col * 3 + lin * 5) % 11) if lin in (2, 3) and col in (1, 2, 3) else 28.96 + .07 * ((col * 4 + lin * 3) % 9)
            K.mostrar(pos, [(acende, 33)])
            k += 1
    for q, (a, b) in enumerate(((1028.9, 1030.0), (1030.0, 1030.25), (1030.25, 1030.5), (1030.5, 1030.75), (1030.75, 1034.6))):  # medidor do Sherex
        v = K.vazio('medidor')
        caixa('moldura', (-.92, 1.70, 1.42), (.92, 1.78, 2.50), liso((.02, .02, .024), .35, .4), v, .02)
        K.placa('medidor', 1.76, 1.045, K.imagem(f'exercito/medidor{q}.png', 1.0), (0, 1.695, 1.96), (0, 0, 0), v)
        K.mostrar(v, [(a, b)])
    # luz: lâmpada dura em cima da mesa; as telas pintam tudo quando acendem
    barra((0, -.35, 3.4), (0, -.35, 2.78), .010, liso((.02, .02, .02), .5))
    K.malha('cupula', [(math.cos(a * math.pi / 12) * rr, -.35 + math.sin(a * math.pi / 12) * rr, z) for rr, z in ((.05, 2.80), (.24, 2.64)) for a in range(24)],
            [(a, (a + 1) % 24, 24 + (a + 1) % 24, 24 + a) for a in range(24)], liso((.05, .07, .06), .4, .6), None, True)
    esfera((0, -.35, 2.68), .045, brilho((1, .93, .80), 8), None, 20)
    l1 = K.lampada('SPOT', (0, -.46, 2.66), 300, (1, .90, .76), (0, -.25, .8), .025, 92, alcance=6, nome='mesa')
    l2 = K.lampada('SPOT', (-2.7, 1.2, 3.0), 260, (.50, .68, 1), (0, .1, 1.2), .04, 50, alcance=7, nome='contra')
    l3 = K.lampada('SPOT', (0, -1.0, 3.25), 260, (1, .88, .72), (.9, 2.0, 2.3), .03, 75, alcance=7, nome='quadro_luz')
    K.energia(l3, [(8, 60), (13.6, 260), (17, 0)])
    tl = K.lampada('AREA', (0, 1.6, 1.9), 0, (.75, .62, .68), (0, -2, 1.2), 3.2, alcance=9, nome='luz_telas')
    K.energia(tl, [(8, 0), (25.9, 22), (28.9, 40), (29.2, 60), (29.5, 75)])
    K.lampada('AREA', (1.6, -2.6, 1.9), 26, (.6, .72, 1), (0, 0, 1.1), .8, alcance=6)
    T.sonda((0, -.8, 1.6), 5)
    return {}


TOMADAS_SALA = [
    {'nome': '05', 'ini': 8.6, 'fim': 12.2, 'passa': 'corte', 'lente': 30,
     'camera': [[8.2, [-1.35, -3.3, 1.30]], [10.4, [-.70, -2.35, 1.32]], [12.7, [-.20, -1.75, 1.36]]], 'alvo': [[8.2, [0, 0, 1.12]], [12.7, [0, -.05, 1.26]]], 'gira': [[8.2, 7], [12.7, -4]]},
    {'nome': '06', 'ini': 12.2, 'fim': 13.65, 'passa': 'corte', 'lente': 42,
     'camera': [[11.8, [.30, -1.30, 1.22]], [14.1, [.12, -.98, 1.30]]], 'alvo': [[11.8, [0, -.1, 1.37]], [14.1, [0, -.12, 1.38]]], 'gira': [[11.8, -9], [14.1, 4]]},
    {'nome': '07', 'ini': 13.65, 'fim': 16.9, 'passa': 'corte', 'lente': 28,
     'camera': [[13.2, [-1.25, -1.45, 1.55]], [15.2, [-.35, -.75, 2.02]], [16.3, [.85, .72, 2.55]], [17.4, [1.02, 1.20, 2.62]]], 'alvo': [[13.2, [.10, .4, 1.45]], [15.2, [.75, 1.8, 2.15]], [16.3, [1.06, 1.94, 2.64]], [17.4, [1.06, 1.94, 2.68]]],
     'gira': [[13.2, -6], [15.2, 8], [17.4, -2]]},
    {'nome': '12', 'ini': 25.95, 'fim': 28.949, 'passa': 'corte', 'lente': 26,
     'camera': [[25.5, [.25, .75, 2.2]], [27.2, [.55, .05, 2.15]], [1029.3, [.95, -1.2, 1.95]]], 'alvo': [[25.5, [-.1, 1.8, 2.18]], [1029.3, [0, 1.0, 1.85]]], 'gira': [[25.5, -7], [1029.3, 5]]},
    {'nome': '12b', 'ini': 1028.95, 'fim': 1031.8, 'passa': 'corte', 'lente': 28,
     'camera': [[1028.6, [-.75, -1.5, 1.72]], [1030.7, [-.45, -.75, 1.90]], [1032.2, [-.30, -.35, 1.96]]], 'alvo': [[1028.6, [0, 1.7, 1.86]], [1032.2, [0, 1.7, 1.96]]], 'gira': [[1028.6, -7], [1032.2, 4]]},
    {'nome': '12c', 'ini': 1031.8, 'fim': 1034.55, 'passa': 'corte', 'lente': 30,
     'camera': [[1031.4, [.95, -1.75, 1.28]], [1033.3, [.45, -1.45, 1.22]], [1034.9, [.30, -1.38, 1.24]]], 'alvo': [[1031.4, [.05, 0, 1.22]], [1034.9, [0, -.05, 1.26]]], 'gira': [[1031.4, 8], [1033.34, 0], [1033.42, 6], [1033.52, -4], [1033.64, 2], [1034.9, 0]]},
    {'nome': '13', 'ini': 28.95, 'fim': 32.2, 'passa': 'corte', 'lente': 25,
     'camera': [[1034.1, [-.85, -3.9, 1.55]], [32.7, [.15, -1.75, 1.42]]], 'alvo': [[1034.1, [0, .6, 1.65]], [32.7, [0, .1, 1.40]]], 'gira': [[1034.1, 6], [32.7, -4]]}]


# ====================================================================== MEMÓRIAS DE FORA (pipa, jetpack, moto)
def moto(pai):
    preto, cromo, verm = liso((.02, .02, .022), .5), liso((.70, .71, .73), .18, 1), T.vivo(K.liso((.55, .03, .02), .22, .2, 1))
    for y in (-.72, .72):
        K.rosca((0, y, .33), .26, .085, preto, pai, (0, G(90), 0))
        K.rosca((0, y, .33), .19, .018, cromo, pai, (0, G(90), 0))
        barra((-.07, y, .33), (.07, y, .33), .05, cromo, pai, 20)
        for k in range(8):
            a = k * math.pi / 4
            barra((0, y, .33), (0, y + math.cos(a) * .19, .33 + math.sin(a) * .19), .008, cromo, pai, 8)
        o = esfera((0, y, .46), .30, verm, pai, 28)
        o.scale = (.34, .95, .62)
    for s in (-1, 1):
        barra((s * .09, -.72, .33), (s * .09, -.42, .98), .025, cromo, pai, 14)
        barra((s * .08, .72, .33), (s * .07, .15, .42), .028, preto, pai, 12)
        barra((s * .09, -.42, .98), (s * .36, -.28, 1.05), .016, cromo, pai, 12)
        barra((s * .28, -.31, 1.03), (s * .40, -.26, 1.06), .024, preto, pai, 12)
        barra((s * .13, -.1, .28), (s * .16, .95, .34), .045, cromo, pai, 20)
        barra((s * .30, -.33, 1.05), (s * .34, -.36, 1.22), .008, cromo, pai, 8)
        o = esfera((s * .35, -.36, 1.25), .06, preto, pai, 16)
        o.scale.y = .4
    caixa('motor', (-.15, -.28, .26), (.15, .22, .60), liso((.20, .20, .22), .4, .9), pai, .04)
    for k in range(6):
        caixa('aleta', (-.18, -.20, .36 + k * .036), (.18, .12, .374 + k * .036), cromo, pai, .004)
    o = esfera((0, -.12, .80), .24, verm, pai, 32)
    o.scale = (.62, 1.25, .62)
    caixa('banco', (-.13, .12, .74), (.13, .78, .84), liso((.03, .025, .022), .55), pai, .045)
    barra((0, -.50, .98), (0, -.60, .97), .10, cromo, pai, 28)
    barra((0, -.60, .97), (0, -.615, .97), .088, brilho((1, .95, .82), 5), pai, 28)


def campo():
    K.ceu('lilienstein', .75, 40)
    import mundo
    mundo.LAGOS = []
    grama = K.textura('leafy_grass', 3.0, (.75, .82, .70))
    caixa('chao', (-90, -60, -.2), (90, 120, mundo.F), grama)
    r = random.Random(5)
    mundo.gramado(-8, 10, -6, 12, 3, 260)
    for k in range(30):
        a, d = r.uniform(.15, 2.99), r.uniform(16, 46)
        x, y = math.cos(a) * d, 4 + math.sin(a) * d
        if abs(x - 11) < 8 and abs(y - 15) < 9:
            continue
        mundo.arvore(x, y, r.uniform(4.5, 8), k)
    for k in range(16):  # morros
        o = esfera((-80 + k * 11, 96 + 12 * (k % 3), -9), 19, liso((.05, .09, .045), .95), None, 32)
        o.scale = (1.3, 1, .9 + .12 * (k % 4))
    F = mundo.F
    # prédio alto com a moto no telhado
    H = 30.0
    parede, vidro = K.textura('red_brick_03', 2.4, (.85, .80, .76)), K.liso((.05, .07, .09), .08, .2, 1)
    caixa('predio', (7, 11, F), (15, 19, H), parede)
    for s, (x0, y0, dx, dy) in enumerate(((7, 11, 1, 0), (7, 11, 0, 1))):
        for an in range(11):
            for k in range(4):
                a, z = .9 + k * 1.85, 1.4 + an * 2.6
                p = (x0 + a, y0 - .03) if dx else (x0 - .03, y0 + a)
                q = (x0 + a + 1.05, y0 + .04) if dx else (x0 + .04, y0 + a + 1.05)
                caixa('janela', (p[0], p[1], z), (q[0], q[1], z + 1.5), vidro)
                caixa('peitoril', (p[0] - .07, p[1] - .10, z - .10), (q[0] + .07, q[1], z), liso((.6, .58, .52), .8))
    caixa('beiral', (6.7, 10.7, H), (15.3, 19.3, H + .35), liso((.5, .48, .44), .8), None, .04)
    m = K.vazio('moto', (8.3, 11.9, H + .35))
    moto(m)
    m.rotation_euler, m.scale = (0, 0, G(58)), (1.5,) * 3
    mover(m, [(2029 + k * .42, (0, G(5 * (-1) ** k), G(58))) for k in range(19)], 'rotation_euler')
    # pipa sem ninguém segurando
    p = K.vazio('pipa')
    cores = ((.75, .04, .03), (.90, .70, .05), (.06, .20, .65), (.05, .5, .18))
    for k, (a, b) in enumerate((((0, 0, .62), (.46, 0, .12)), ((.46, 0, .12), (0, 0, -.62)), ((0, 0, -.62), (-.46, 0, .12)), ((-.46, 0, .12), (0, 0, .62)))):
        K.malha('pano', [(0, 0, .12), a, b, (0, .02, .12)], [(0, 1, 2), (3, 2, 1)], T.tecido(cores[k], .6), p)
    barra((0, -.01, .64), (0, -.01, -.64), .010, liso((.5, .36, .2), .7), p)
    barra((-.47, -.01, .12), (.47, -.01, .12), .010, liso((.5, .36, .2), .7), p)
    ant = p
    for k in range(9):
        e = K.vazio('rabo', (0, 0, -.62 if not k else -.20), ant)
        barra((0, 0, 0), (0, 0, -.20), .006, liso((.8, .8, .78), .7), e)
        K.malha('laco', [(0, 0, -.10), (.09, 0, -.05), (.09, 0, -.15), (-.09, 0, -.05), (-.09, 0, -.15)], [(0, 1, 2), (0, 4, 3), (2, 1, 0), (3, 4, 0)], T.tecido(cores[k % 4], .6), e)
        mover(e, [(2016.4 + j * .35, (G(14 * math.sin(j * 1.3 - k * .7)), G(11 * math.sin(j * 1.1 - k * .6 + 1)), 0)) for j in range(21)], 'rotation_euler')
        ant = e
    mover(p, [(2016.4 + j * .5, (.95 + .34 * math.sin(j * 1.2), .9, 3.15 + .22 * math.sin(j * 1.9))) for j in range(15)])
    mover(p, [(2016.4 + j * .4, (G(-22), G(16 * math.sin(j * 1.4)), G(8))) for j in range(18)], 'rotation_euler')
    linha = K.vazio('linha', (0, 0, 0), p)  # a linha cai solta: ninguém na ponta
    for k in range(22):
        a, b = k / 22, (k + 1) / 22
        f = lambda u: (-.55 * math.sin(u * 2.1), -.5 * u, .05 - 2.55 * u)
        barra(f(a), f(b), .0055, liso((.85, .85, .82), .8), linha, 6)
    caixa('carretel', (-.62, -.58, -2.62), (-.34, -.46, -2.50), liso((.45, .30, .16), .7), linha, .02)
    K.mostrar(p, [(16, 2023.1)])
    # jetpack gigante
    j = K.vazio('jetpack')
    aco, preto = liso((.55, .56, .58), .26, .9), liso((.04, .04, .045), .45, .5)
    for s in (-1, 1):
        barra((s * .85, 0, -1.4), (s * .85, 0, 1.2), .62, aco, j, 48)
        o = esfera((s * .85, 0, 1.2), .62, liso((.62, .04, .03), .3, .3), j, 40)
        o.scale.z = 1.25
        for z in (-1.0, 0, .9):
            barra((s * .85, 0, z - .05), (s * .85, 0, z + .05), .655, preto, j, 48)
        K.malha('bocal', [(s * .85 + math.cos(a * math.pi / 16) * rr, math.sin(a * math.pi / 16) * rr, z) for rr, z in ((.36, -1.4), (.60, -2.0)) for a in range(32)], [(a, (a + 1) % 32, 32 + (a + 1) % 32, 32 + a) for a in range(32)], preto, j, True)
        for rr, h, cor, f in ((.50, 2.6, (1, .42, .08), 1), (.30, 1.9, (1, .80, .35), 6)):
            c = esfera((s * .85, 0, -2.1 - h * .35), rr, K.brilho(cor, f), j, 24)
            c.scale.z = h
            mover(c, [(2022.9 + q * .08, (1, 1, h * (1 + .22 * (-1) ** q))) for q in range(44)], 'scale')
    caixa('mochila', (-.5, -.35, -.9), (.5, .35, .9), preto, j, .12)
    for s in (-1, 1):
        K.rosca((s * .30, -.5, .1), .55, .07, liso((.16, .11, .06), .8), j, (0, G(90), 0))
    mover(j, [(2022.7, (-6.5, 8, 3.0)), (2023.5, (-1.2, 5.0, 4.6)), (2024.2, (1.6, 4.4, 5.0)), (2024.8, (1.2, 4.6, 4.7)), (2025.4, (1.9, 4.2, 5.1)), (2025.9, (3.4, 3.2, 6.2)), (2026.5, (8, -1, 10))])
    mover(j, [(2022.7, (G(12), G(38), 0)), (2023.6, (G(14), G(18), 0)), (2024.3, (G(8), G(-8), 0)), (2024.9, (G(10), G(9), 0)), (2025.5, (G(8), G(-4), 0)), (2026.3, (G(24), G(34), 0))], 'rotation_euler')
    K.lampada('POINT', (0, 0, -3), 900, (1, .55, .2), tam=.5, pai=j, alcance=14)
    K.mostrar(j, [(2023.0, 2026.2)])
    # o boneco de madeira no gramado
    a = tora3d.criar('gato', (0, 1.6, F), 1.75, None, 8)
    atua(a, [(2016.3, 'solto', {}, 0, 0, 0, 0), (2016.9, 'solto', {}, -4, 0, -14, 18), (2017.2, 'abre', dict(dz=.05), -14, -12, -10, 20), (2017.8, 'larga', {}, -16, -14, 10, 20), (2018.6, 'larga', dict(dz=.12), -14, -10, -12, 20), (2019.3, 'abre', {}, -8, 0, 0, 18)])
    explode(a, 2019.45, 2023.0, -9, 10)
    atua(a, [(2023.1, 'abre', {}, 0, 0, 0, 10), (2023.5, 'larga', dict(dz=.1), -16, 6, 6, 22), (2024.1, 'larga', dict(dz=.25), -20, -6, 0, 24)])
    explode(a, 2024.28, 2026.1, -14, 22)
    K.mostrar(a['raiz'], [(16, 2026.2)])
    boca(a, fala_gato(16.3, 2026.2))
    # no telhado, ao lado da moto
    a2 = tora3d.criar('gato2', (9.75, 11.95, H + .35), 1.75, None, -32)
    atua(a2, [(2029.0, 'solto', {}, 0, 0, -20, -6), (2031.0, 'abre', {}, 4, -16, -24, -8)])
    explode(a2, 2031.4, 2036.3, 4, -4)
    boca(a2, fala_gato(2029, 2036.3))
    K.mostrar(a2['raiz'], [(2029, 2036.4)])
    K.lampada('SUN', (-8, -12, 18), 3.6, (1, .92, .80), (3, 5, 0), .006)
    return {}


TOMADAS_CAMPO = [
    {'nome': '08', 'ini': 2016.9, 'fim': 2019.45, 'passa': 'corte', 'lente': 24,
     'camera': [[2016.5, [1.6, -1.35, 2.95]], [2018.0, [-.70, -1.75, 1.35]], [2019.9, [-1.0, -1.35, 1.05]]], 'alvo': [[2016.5, [1.0, .9, 3.0]], [2018.0, [.45, 1.2, 2.25]], [2019.9, [.35, 1.3, 2.15]]], 'gira': [[2016.5, 14], [2018.0, -6], [2019.9, 5]]},
    {'nome': '08b', 'ini': 2019.45, 'fim': 2023.05, 'passa': 'corte', 'lente': 26,
     'camera': [[2019.0, [-.45, -.75, 1.25]], [2021.6, [-.30, -.20, 1.42]], [2022.15, [-.18, .30, 1.55]], [2023.5, [-.14, .42, 1.58]]], 'alvo': [[2019.0, [.22, 1.6, 2.05]], [2021.6, [.14, 1.6, 1.85]], [2022.2, [.02, 1.6, 1.72]], [2023.5, [.02, 1.6, 1.70]]],
     'gira': tremor(2019.0, 2023.5, [2021.57, 2022.25])},
    {'nome': '09', 'ini': 2023.05, 'fim': 2024.25, 'passa': 'corte', 'lente': 20,
     'camera': [[2022.6, [.9, -2.3, .75]], [2024.7, [.5, -1.8, .85]]], 'alvo': [[2022.6, [-1.0, 3.0, 2.9]], [2024.7, [.9, 2.2, 3.0]]], 'gira': [[2022.6, -12], [2024.7, 8]]},
    {'nome': '09b', 'ini': 2024.25, 'fim': 2026.15, 'passa': 'corte', 'lente': 20,
     'camera': [[2023.8, [-.75, .10, .95]], [2026.6, [-.35, .45, 1.15]]], 'alvo': [[2023.8, [.35, 2.0, 2.45]], [2026.6, [.35, 2.0, 2.25]]], 'gira': tremor(2023.8, 2026.6, [2024.3, 2025.4])},
    {'nome': '10', 'ini': 2029.45, 'fim': 2031.35, 'passa': 'corte', 'lente': 24,
     'camera': [[2029.0, [2.6, 2.0, 7]], [2030.2, [3.8, 6.2, 27.5]], [2031.0, [5.2, 7.9, 32.6]], [2031.8, [5.6, 8.3, 32.9]]], 'alvo': [[2029.0, [8.5, 13, 10]], [2030.2, [8.6, 12, 29.5]], [2031.0, [8.6, 11.9, 31.5]], [2031.8, [8.6, 11.9, 31.5]]], 'gira': [[2029.0, 10], [2031.8, -8]]},
    {'nome': '10b', 'ini': 2031.35, 'fim': 2036.25, 'passa': 'corte', 'lente': 24,
     'camera': [[2030.9, [7.6, 9.2, 31.6]], [2033.8, [8.9, 9.4, 31.75]], [2035.2, [9.15, 10.3, 31.9]], [2036.7, [9.2, 10.75, 31.95]]], 'alvo': [[2030.9, [9.0, 11.9, 31.35]], [2033.8, [9.4, 11.95, 31.65]], [2036.7, [9.75, 11.95, 31.95]]],
     'gira': tremor(2030.9, 2036.7, [2031.6, 2033.0, 2034.2, 2035.3])}]


# ====================================================================== O QUARTO (memória em preto e branco e o fim, em cores)
def quarto():
    K.ceu(None, .05, cor=(.35, .45, .8))
    par, mad = liso((.10, .11, .16), .8), K.textura('laminate_floor_02', 1.6, (.45, .40, .38))
    caixa('piso', (-2.6, -3.0, -.1), (2.6, 2.4, 0), mad)
    caixa('tras', (-2.6, -3.2, 0), (2.6, -3.0, 3), par)
    caixa('frente', (-2.6, 2.3, 0), (2.6, 2.5, 3), par)
    for s in (-1, 1):
        a, b = sorted((s * 2.5, s * 2.7))
        caixa('lado', (a, -3, 0), (b, 2.4, 3), par)
    caixa('teto', (-2.6, -3, 2.9), (2.6, 2.4, 3), liso((.16, .16, .18), .9))
    # parede atrás dele: prateleira, quadros, janela, fita de luz, cadeira
    for z in (1.45, 1.95):
        caixa('prateleira', (-2.1, -3.0, z), (-.55, -2.76, z + .035), K.textura('laminate_floor_02', .8, (.5, .42, .36)), None, .006)
    r = random.Random(2)
    for z in (1.485, 1.985):
        x = -2.05
        while x < -.75:
            w, h = r.uniform(.035, .07), r.uniform(.20, .30)
            caixa('livro', (x, -2.98, z), (x + w, -2.82, z + h), liso(r.choice(((.45, .06, .05), (.07, .14, .35), (.6, .5, .3), (.08, .25, .14), (.3, .3, .33))), .7), None, .004)
            x += w + .006 + (.16 if r.random() < .12 else 0)
    for x, z, w, h, c in ((.05, 2.0, .55, .75, (.5, .08, .05)), (.05, 1.15, .55, .38, (.08, .16, .4))):
        caixa('moldura', (x - w / 2, -3.0, z - h / 2), (x + w / 2, -2.96, z + h / 2), liso((.03, .03, .03), .5), None, .008)
        caixa('arte', (x - w / 2 + .03, -2.962, z - h / 2 + .03), (x + w / 2 - .03, -2.955, z + h / 2 - .03), liso(c, .6))
        esfera((x, -2.95, z), min(w, h) * .26, liso((.75, .6, .2), .5), None, 24).scale.y = .1
    ceu_ = brilho((.04, .07, .17), .5)
    caixa('janela', (.85, -3.01, 1.0), (2.1, -2.985, 2.2), ceu_)
    for x in (.85, 1.475, 2.1):
        caixa('caixilho', (x - .03, -3.0, 1.0), (x + .03, -2.95, 2.2), liso((.5, .5, .5), .6))
    for z in (1.0, 2.2):
        caixa('caixilho', (.82, -3.0, z - .03), (2.13, -2.95, z + .03), liso((.5, .5, .5), .6))
    for s in (-1, 1):
        for k in range(5):
            x = (.62 if s < 0 else 2.13) + k * .05
            barra((x, -2.90 + .03 * (k % 2), .25), (x, -2.90 + .03 * (k % 2), 2.42), .032, T.tecido((.10, .05, .06), .9), None, 12)
    fita = K.brilho((.55, .08, .9), 1)
    caixa('fita', (-2.48, -2.98, 2.80), (2.48, -2.95, 2.83), fita)
    K.lampada('AREA', (0, -2.6, 2.75), 14, (.55, .25, 1), (0, -2.9, 1.2), 3.5, alcance=5)
    # olhos vermelhos na janela, no fim
    for s in (-1, 1):
        o = esfera((1.17 + s * .07, -2.975, 1.68), .024, brilho((1, .02, .01), 1), None, 16)
        K.mostrar(o, [(59.15, 70)])
    # mesa, monitor e teclado
    caixa('tampo', (-1.15, 1.05, .74), (1.15, 1.85, .78), K.textura('laminate_floor_02', 1.1, (.32, .27, .25)), None, .012)
    for x in (-1.08, 1.08):
        caixa('pe', (x - .03, 1.1, 0), (x + .03, 1.8, .74), liso((.03, .03, .035), .5, .6), None, .006)
    mon = K.vazio('monitor')  # sai de cena quando a câmera está no lugar dele
    caixa('monitor', (-.46, 1.60, .98), (.46, 1.65, 1.52), liso((.02, .02, .022), .4), mon, .012)
    barra((0, 1.66, .78), (0, 1.66, 1.2), .025, liso((.05, .05, .055), .4, .7), mon)
    K.mostrar(mon, [(31, 36.6), (56, 59.2)])
    for k in range(10):  # parede da frente: espuma de som, fotos e uma prateleira com luz
        x, z = -2.1 + .42 * (k % 5) + (1.9 if k % 5 > 2 else 0) * .55, 1.75 + .42 * (k // 5)
        for j in range(5):
            K.prisma('espuma', [(x - .19 + j * .076, z - .19), (x - .152 + j * .076, z - .19), (x - .114 + j * .076, z - .19)], 'y', 2.22, 2.3, liso((.05, .05, .06), .95)) if False else caixa('espuma', (x - .19 + j * .076, 2.24, z - .19), (x - .135 + j * .076, 2.3, z + .19), liso((.09, .045, .06) if k % 2 else (.05, .055, .075), .95), None, .012)
    caixa('prateleira', (-.55, 2.08, 2.02), (.55, 2.3, 2.05), mad, None, .006)
    for k, (c_, h) in enumerate((((.5, .08, .05), .20), ((.75, .6, .2), .13), ((.1, .3, .5), .22), ((.7, .7, .68), .10))):
        barra((-.4 + k * .26, 2.18, 2.05), (-.4 + k * .26, 2.18, 2.05 + h), .045, liso(c_, .4), None, 20)
    K.lampada('AREA', (0, 2.0, 2.75), 12, (.25, .45, 1), (0, 2.3, 1.6), 2.6, alcance=4)
    tela = K.brilho((.10, .24, .42), .9, True)
    vis = caixa('visor', (-.44, 1.592, 1.0), (.44, 1.602, 1.50), tela)
    K.mostrar(vis, [(31, 36.6), (56, 58.85)])
    linhas = K.vazio('linhas')
    for k in range(13):
        x = -.40 + .05 * r.choice((0, 1, 2))
        w = r.uniform(.12, .5)
        caixa('linha', (x, 1.588, 1.465 - k * .035), (min(.41, x + w), 1.590, 1.478 - k * .035), K.brilho(r.choice(((.75, .85, .95), (.35, .85, .95), (.95, .75, .35))), 1.2), linhas)
    K.mostrar(linhas, [(31, 36.6), (56, 58.85)])
    verm = K.vazio('tela_vermelha')
    caixa('visor2', (-.44, 1.592, 1.0), (.44, 1.602, 1.50), brilho((.20, .002, .002), .8), verm)
    K.rosca((0, 1.585, 1.25), .15, .016, brilho((1, .03, .02), 1), verm, (G(90), 0, 0))
    ol = esfera((0, 1.585, 1.25), .075, brilho((1, .02, .01), 1), verm, 32)
    ol.scale.y = .1
    mover(ol, [(58.85, (.1, .1, .1)), (59.05, (1.25, .1, 1.25)), (59.2, (1, .1, 1)), (59.6, (1.12, .1, 1.12)), (60.2, (1, .1, 1)), (60.8, (1.15, .1, 1.15))], 'scale')
    K.mostrar(verm, [(58.85, 59.2)])
    caixa('teclado', (-.34, 1.17, .78), (.22, 1.34, .805), liso((.04, .04, .045), .5), None, .008)
    for i in range(5):
        for j_ in range(14):
            caixa('tecla', (-.325 + j_ * .0385, 1.185 + i * .030, .805), (-.293 + j_ * .0385, 1.209 + i * .030, .815), liso((.10, .10, .11), .6))
    o = esfera((.36, 1.25, .795), .045, liso((.04, .04, .045), .4), None, 24)
    o.scale = (.7, 1.1, .5)
    barra((.75, 1.35, .78), (.75, 1.35, .90), .042, liso((.75, .72, .66), .3, 0, .5), None, 28)
    for k in range(7):  # papéis amassados: ele já tentou muito
        esfera((-.95 + k * .06 + .5 * (k % 2), 1.18 + .05 * (k % 3), .80), .030 + .006 * (k % 3), liso((.78, .77, .72), .9), None, 7)
    # a IA: uma luz laranja em cima da mesa
    mat = K.brilho((1, .30, .05), 1, True)
    ia = K.vazio('ia', (-.74, 1.36, 1.13))
    e1 = esfera((0, 0, 0), .095, mat, ia, 40)
    an = K.rosca((0, 0, 0), .155, .006, mat, ia)
    an2 = K.rosca((0, 0, 0), .185, .004, mat, ia, (G(70), 0, 0))
    barra((-.74, 1.36, .78), (-.74, 1.36, .86), .09, liso((.08, .08, .09), .35, .7), None, 32)
    for q_, o, s in ((0, an, 1), (1, an2, -1)):
        mover(o, [(22, (G(70), 0, 0)), (37, (G(70 + s * 200), G(120), G(s * 260)))], 'rotation_euler')
    grito = [(22.4, 1), (22.62, .80), (23.0, .92), (23.4, .72), (23.8, .86), (24.2, .62), (24.6, .78), (25.1, .7), (25.28, .42), (25.9, .5)]
    mover(ia, [(t, (v,) * 3) for t, v in grito] + [(32.0, (.85,) * 3), (33.0, (.9,) * 3), (34.2, (.75,) * 3), (35.3, (.35,) * 3), (35.6, (.04,) * 3)], 'scale')
    mover(ia, [(22.4, (-.74, 1.36, 1.13)), (23.4, (-.79, 1.42, 1.09)), (25.2, (-.80, 1.46, 1.06)), (25.5, (-.84, 1.50, 1.02)), (32, (-.74, 1.36, 1.13)), (34.6, (-.74, 1.36, 1.08)), (35.6, (-.74, 1.36, .90))])
    li = K.lampada('POINT', (0, 0, 0), 16, (1, .5, .18), tam=.07, pai=ia, alcance=5, nome='luz_ia')
    pisca = [(22, 1), (25.2, .55), (32, .9), (33.9, .9), (34.05, .25), (34.15, .8), (34.6, .2), (34.68, .7), (35.0, .12), (35.08, .5), (35.35, .05), (35.42, .28), (35.55, 0)]
    K.energia(li, [(t, 16 * v) for t, v in pisca])
    K.forca(mat, [(t, 1.5 * v) for t, v in pisca])
    for o in (e1, an, an2):
        K.mostrar(o, [(20, 36.5)])
    esfera((-.74, 1.36, .90), .042, liso((.10, .07, .05), .5), None, 24)  # a casca apagada que sobra
    # o boneco de madeira
    a = tora3d.criar('gato', (.02, .62, 0), 1.75, None, 180)
    R.girar(a, [(22, 178), (22.6, 172), (23.3, 185), (24.3, 174), (25.3, 180), (26, 179), (32, 170), (34, 164), (36.4, 160), (57, 180), (59.25, 180), (59.9, 205), (61.6, 208)])
    for t, p, k in ((22.3, 'abre', {}), (22.6, 'larga', dict(dz=.18)), (23.05, 'abre', dict(dz=-.10)), (23.4, 'larga', dict(dz=.10)), (23.75, 'abre', dict(dz=.08)), (24.1, 'larga', dict(dz=.28)), (24.35, 'abre', dict(dz=-.14)),
                    (24.75, 'larga', dict(dz=.12)), (25.12, 'larga', dict(dz=.38)), (25.30, 'abre', dict(dz=-.16)), (25.9, 'abre', dict(dz=-.10)),
                    (32, 'solto', {}), (33.6, 'solto', {}), (34.3, 'abre', dict(dz=-.12)), (35.2, 'abre', dict(dz=-.05)), (35.8, 'larga', dict(dz=-.05)), (36.4, 'larga', dict(dz=-.02)),
                    (57, 'abre', dict(dz=-.16)), (57.5, 'abre', dict(dz=-.14, dx=.02)), (58, 'abre', dict(dz=-.17)), (58.5, 'abre', dict(dz=-.14)), (59.0, 'abre', dict(dz=-.16)), (59.35, 'larga', dict(dz=.05)), (60.0, 'reza', {}), (61.6, 'reza', dict(dz=.03))):
        tora3d.maos(a, t, p, **k)
    for t, g in ((22.3, (2, 0, 0)), (22.6, (14, 0, 6)), (23.05, (22, 0, -6)), (23.4, (12, 0, 4)), (23.75, (20, 0, -5)), (24.1, (4, 0, 0)), (24.35, (26, 0, 6)), (24.9, (8, 0, 0)), (25.1, (-8, 0, 0)), (25.32, (32, 0, 4)), (25.9, (28, 0, 2)),
                 (32, (6, 0, 0)), (33.8, (10, 0, 4)), (34.6, (22, 0, 10)), (35.6, (26, 0, 12)), (36.4, (12, 0, 4)), (57, (8, 0, 0)), (58.8, (12, 0, 0)), (59.1, (-10, 0, 0)), (59.8, (-6, 0, 0)), (61.6, (-12, 0, 0))):
        R.pose(a, t, tronco=(min(g[0], 17) if t < 30 else g[0], 0, g[2]))
    for t, x, z, tt in ((22.3, 0, -6, 0), (24, 8, -8, 0), (25.3, 14, -10, 0), (32, 10, -6, 0), (34.5, 14, -12, 0), (36.0, 0, 0, 0), (57, 0, -2, 0), (58.8, 6, -2, 0), (59.1, 0, 4, 0), (59.6, 0, 4, 0), (60.2, 14, 4, 0), (60.7, -14, 4, 0), (61.2, 0, 6, 0)):
        tora3d.olhar(a, t, x, z, tt)
    ab = [(22.3, 0)]
    for p, i, f, q in PALAVRAS:
        if q == 'gato':
            n = max(1, round((f - i) / .16))
            for k in range(n):
                ab += [(i + (f - i) * k / n + .03, .25), (i + (f - i) * (k + .5) / n, 1.15)]
    for o in [x for x in a.values() if x is not a['raiz']] + [ia]:  # limpa a atuação antiga deste trecho
        for fc in K.curvas(o):
            for kp in [kp for kp in fc.keyframe_points if 22 * K.QPS < kp.co.x < 41.6 * K.QPS][::-1]:
                fc.keyframe_points.remove(kp, fast=True)
            fc.update()
    R.girar(a, [(2026.1, 178), (2029.4, 181), (2036.2, 186), (2038.9, 174), (2040.75, 180)])
    atua(a, [(2026.0, 'abre', {}, 4, 0, 0, -6)])
    explode(a, 2026.2, 2029.4, 2, -7)
    atua(a, [(2036.15, 'abre', {}, 4, 0, 10, -8)])
    explode(a, 2036.3, 2038.95, 3, -9)
    atua(a, [(2039.02, 'reza', dict(dz=.04), 6, 0, 0, 10), (2039.5, 'reza', dict(dz=.20, dx=.03), 16, 8, 0, -16), (2039.9, 'reza', dict(dz=.20, dx=.03), 18, -9, 0, -16), (2040.2, 'larga', dict(dz=.1), -8, 4, 0, 14), (2040.75, 'larga', dict(dz=.3), -12, -5, 0, 16)])
    for k in range(34):  # a luz da IA encolhe a cada grito
        x = 2026.1 + k * .45
        v = .78 - .012 * k + .07 * (-1) ** k
        mover(ia, [(x, (v,) * 3)], 'scale')
        mover(ia, [(x, (-.74 - .05 * (k % 2), 1.36 + .05 * (k % 2), 1.11 - .03 * (k % 3)))])
    boca(a, fala_gato(2026.1, 2040.8) + [(32, 0), (35.5, 0), (36.0, .5), (36.4, .5), (57, 0), (59.1, 0), (59.4, .7), (60.0, .35)] + fala_gato(60.5, 61.98)[1:])
    # luzes
    az = K.lampada('AREA', (0, 1.50, 1.25), 20, (.45, .68, 1), (0, .4, 1.4), .8, alcance=5, nome='luz_tela')
    K.energia(az, [(20, 22), (32, 12), (35.6, 5), (57, 20), (58.85, 0)])
    vm = K.lampada('AREA', (0, 1.50, 1.25), 0, (1, .03, .02), (0, .4, 1.4), .8, alcance=6, nome='luz_vermelha')
    K.energia(vm, [(20, 0), (58.85, 30), (59.1, 15), (59.6, 24), (60.2, 14), (60.8, 26)])
    ch = K.lampada('SPOT', (1.7, 1.7, 2.75), 170, (1, .86, .68), (0, .5, 1.3), .03, 55, alcance=6, nome='chave')
    K.energia(ch, [(20, 240), (32, 90), (35.55, 22), (57, 70), (58.85, 34)])
    T.recorte((2.2, -2.0, 2.8), (-.6, -1.2, 0), 160, (.5, .65, 1), [], [(-5, .2, 5, .2, .12), (-.4, -3, -.4, 3, .12)], 60)
    T.sonda((0, .2, 1.4), 4)
    return {}


TOMADAS_QUARTO = [
    {'nome': '11a', 'ini': 2026.15, 'fim': 2029.45, 'passa': 'corte', 'lente': 24,
     'camera': [[2025.7, [-.55, 1.95, 1.25]], [2027.3, [-.30, 1.66, 1.42]], [2028.6, [-.10, 1.45, 1.50]], [2029.9, [-.04, 1.34, 1.52]]], 'alvo': [[2025.7, [-.06, .6, 1.38]], [2028.6, [0, .6, 1.46]], [2029.9, [0, .6, 1.46]]], 'gira': tremor(2025.7, 2029.9, [2026.4, 2026.85, 2028.74])},
    {'nome': '11b', 'ini': 2036.25, 'fim': 2038.95, 'passa': 'corte', 'lente': 26,
     'camera': [[2035.8, [-1.25, 1.95, 1.18]], [2038.0, [-.80, 1.70, 1.28]], [2039.4, [-.66, 1.60, 1.32]]], 'alvo': [[2035.8, [-.28, .9, 1.26]], [2039.4, [-.16, .8, 1.34]]], 'gira': tremor(2035.8, 2039.4, [2037.75, 2038.6])},
    {'nome': '11c', 'ini': 2038.95, 'fim': 2040.75, 'passa': 'corte', 'lente': 24,
     'camera': [[2038.5, [.35, 1.75, 1.15]], [2040.0, [.16, 1.50, 1.30]], [2041.2, [.10, 1.42, 1.34]]], 'alvo': [[2038.5, [0, .6, 1.40]], [2041.2, [0, .6, 1.46]]], 'gira': tremor(2038.5, 2041.2, [2039.2, 2040.3])},
    {'nome': '15', 'ini': 32.2, 'fim': 36.4, 'passa': 'corte', 'lente': 24,
     'camera': [[31.8, [-1.35, 2.15, 1.20]], [34.4, [-1.02, 1.98, 1.14]], [36.9, [-.92, 1.90, 1.06]]], 'alvo': [[31.8, [-.36, 1.0, 1.24]], [34.4, [-.36, 1.0, 1.22]], [36.9, [-.30, 1.0, 1.20]]], 'gira': [[31.8, 5], [36.9, -3]]},
    {'nome': '21', 'ini': 57.2, 'fim': 59.2, 'passa': 'corte', 'lente': 26,
     'camera': [[56.8, [.95, -1.55, 1.75]], [58.6, [.62, -.35, 1.66]], [59.6, [.50, .0, 1.60]]], 'alvo': [[56.8, [0, .9, 1.25]], [58.6, [.02, 1.5, 1.28]], [59.6, [.0, 1.6, 1.27]]], 'gira': [[56.8, -6], [59.6, 4]]},
    {'nome': '22', 'ini': 59.2, 'fim': 62.0, 'passa': 'corte', 'lente': 26,
     'camera': [[58.8, [.55, 1.90, 1.18]], [60.3, [.24, 1.48, 1.45]], [62.4, [.12, 1.10, 1.60]]], 'alvo': [[58.8, [.12, .5, 1.42]], [60.3, [.04, .55, 1.52]], [62.4, [.02, .6, 1.66]]], 'gira': [[58.8, 8], [60.55, -2], [60.68, 6], [60.80, -5], [60.95, 3], [62.4, -5]]}]


# ====================================================================== FÁBRICA
LEVE = {}


def leve():
    """O robô do exército: a mesma silhueta em poucos polígonos (malha única) e os olhos à parte."""
    if LEVE:
        return LEVE
    import bmesh
    r = robo('molde_leve', (0, 0, 0), 1.9, 0, None, 0)
    R.pose(r, -9, ombro_e=(4, 0, -7), ombro_d=(4, 0, 7), cotovelo_e=(-14, 0, 0), cotovelo_d=(-14, 0, 0))
    bpy.context.scene.frame_set(round(K.q(-9)))
    bpy.context.view_layer.update()
    bm = bmesh.new()
    peças = [o for o in r['raiz'].children_recursive if o.type == 'MESH']
    for o in peças:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
    me = bpy.data.meshes.new('robo_leve')
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(liso((.17, .175, .19), .38, .9))
    o = K.ligar(bpy.data.objects.new('tmp', me))
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = 5200 / max(1, len(me.polygons))
    bpy.context.view_layer.update()
    LEVE['corpo'] = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    LEVE['corpo'].materials.clear()
    LEVE['corpo'].materials.append(me.materials[0])
    LEVE['z'] = (r['cabeca'].matrix_world @ Vector((.043, -.128, .188)))
    bpy.data.objects.remove(o)
    for x in list(r['raiz'].children_recursive) + [r['raiz']]:
        bpy.data.objects.remove(x)
    return LEVE


def olhos_malha(mat, r=.021):
    """Par de olhos (esferinhas) na altura da cabeça do robô leve."""
    import bmesh
    p = leve()['z']
    me, bm = bpy.data.meshes.new('olhos'), bmesh.new()
    for s in (-1, 1):
        from mathutils import Matrix
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation((s * abs(p.x), p.y - .004, p.z)))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def por_malha(nome, me, pos, giro=0, pai=None, esc=1.0):
    o = K.ligar(bpy.data.objects.new(nome, me), pai)
    o.location, o.rotation_euler, o.scale = pos, (0, 0, G(giro)), (esc,) * 3
    return o


def fabrica():
    K.ceu(None, .06, cor=(.4, .5, .75))
    escuro = liso((.06, .063, .07), .45, .8)
    caixa('piso', (-5, -4, -.1), (5, 64, 0), T.placas((.20, .21, .23), 1.2, 1.2, 'z', .30, .85))
    for s in (-1, 1):
        a, b = sorted((s * 4.4, s * 4.8))
        caixa('lado', (a, -4, 0), (b, 64, 7), T.placas((.15, .16, .18), 1.6, 1.3, 'x', .42, .75))
        for k in range(17):
            y = -2 + k * 4
            caixa('pilar', (s * 4.15 - .16, y - .16, 0), (s * 4.15 + .16, y + .16, 7), escuro, None, .02)
        for z, rr in ((4.9, .10), (5.3, .07), (4.55, .05)):
            barra((s * 4.05, -4, z), (s * 4.05, 64, z), rr, liso((.22, .07, .04) if rr == .07 else (.14, .145, .155), .4, .8), None, 18)
        barra((s * 1.95, -4, 3.35), (s * 1.95, 64, 3.35), .075, escuro, None, 16)
        caixa('canaleta', (s * 1.15 - .05, -4, .0), (s * 1.15 + .05, 64, .012), liso((.45, .34, .04), .7))
    caixa('fim', (-5, 63.8, 0), (5, 64, 7), escuro)
    for s in (-1, 1):
        for k in range(8):
            cartaz(('procurado1', 'procurado2', 'procurado3')[(k + (s > 0)) % 3], s * 4.385, 2.55, 2 + k * 4, 1.25, (2, -3, 1)[k % 3], None, .05, False, -90 * s)
    caixa('teto', (-5, -4, 6.6), (5, 64, 6.8), escuro)
    for k in range(17):
        y = -2 + k * 4
        caixa('viga', (-4.4, y - .1, 5.9), (4.4, y + .1, 6.25), escuro, None, .02)
        if k % 2 == 0:
            caixa('calha', (-.14, y + 1.2, 5.5), (.14, y + 2.8, 5.58), escuro)
            caixa('tubo', (-.10, y + 1.25, 5.48), (.10, y + 2.75, 5.50), brilho((.75, .86, 1), 4))
            K.lampada('SPOT', (0, y + 2, 5.4), 620 if k < 8 else 320, (.66, .80, 1), (0, y + 2, 0), .08, 115, alcance=9, sombra=k < 6)
    lv, rr = leve(), random.Random(3)
    acende = [36.95, 37.75, 38.5, 39.62, 40.35]  # cinco pares: "Primeiro, fomos dez"
    todos = brilho((1, .02, .01), 1, True)
    K.forca(todos, [(30, 0), (41.05, .5), (41.12, 0), (41.2, 1)])
    om = olhos_malha(todos, .030)
    for i in range(27):
        y = 1.6 + i * 2.2
        for s in (-1, 1):
            x = s * 1.95
            barra((x, y, 3.35), (x, y, 2.28), .022, escuro, None, 10)
            caixa('gancho', (x - .22, y - .05, 2.16), (x + .22, y + .05, 2.28), liso((.42, .30, .03), .5, .3), None, .015)
            for q in (-1, 1):
                barra((x + q * .20, y, 2.2), (x + q * .20, y, 1.72), .016, escuro, None, 8)
            if i < 5:
                r = robo(f'linha{i}{"e" if s < 0 else "d"}', (x, y, .16), 1.9, -s * 24, None, 1.0)
                t = acende[i] + (.10 if s > 0 else 0)
                olho_proprio(r, [(30, 0), (t, 1.7), (t + .06, .2), (t + .12, 1.9), (t + .5, 1.7)])
                R.pose(r, 36, cabeca=(26, 0, 0), ombro_e=(5, 0, -8), ombro_d=(5, 0, 8))
                R.pose(r, t, cabeca=(26, 0, 0), tronco=(0, 0, 0))
                R.pose(r, t + .16, cabeca=(-7, 0, s * 10), tronco=(-4, 0, 0))
                R.pose(r, t + .34, cabeca=(0, 0, s * 4), tronco=(0, 0, 0))
                R.pose(r, t + 1.2, cabeca=(2, 0, -s * 8))
                R.pose(r, 41.7, cabeca=(0, 0, 0))
            else:
                por_malha('leve', lv['corpo'], (x, y, .16), -s * 24)
                por_malha('olhos', om, (x, y, .16), -s * 24)
    for s in (-1, 1):  # luz lateral nos primeiros robôs
        K.lampada('SPOT', (-s * 1.2, -2.2, 3.4), 520, (.68, .82, 1), (s * 1.95, 4.5, 1.2), .05, 50, alcance=14, nome='lateral')
        K.lampada('SPOT', (s * .2, 13, 3.6), 420, (1, .72, .45), (s * 1.95, 5, 1.3), .05, 55, alcance=14, nome='contra')
    vl = K.lampada('AREA', (0, 26, 2.2), 0, (1, .04, .02), (0, 8, 1.2), 4, alcance=30)
    K.energia(vl, [(30, 0), (41.2, 260)])
    for k in range(4):  # solda: clarões
        s = (-1) ** k
        l = K.lampada('POINT', (s * 2.4, 7.5 + k * 5.5, 1.6), 0, (.65, .82, 1), tam=.05, alcance=10, nome='solda')
        ch = [(30, 0)]
        for j in range(26):
            t = 36.3 + j * .2 + k * .06
            ch.append((t, rr.choice((0, 0, 0, 380, 620))))
        K.energia(l, ch)
    T.sonda((0, 5, 2.0), 8)
    return {}


TOMADAS_FABRICA = [
    {'nome': '16', 'ini': 36.4, 'fim': 41.6, 'passa': 'corte', 'lente': 24,
     'camera': [[36.0, [-1.25, .35, 1.82]], [37.3, [-1.05, .05, 1.80]], [38.4, [.1, -.35, 1.65]], [40.6, [-.15, -1.3, 1.75]], [42.0, [0, -1.9, 2.0]]], 'alvo': [[36.0, [-1.95, 1.6, 1.84]], [37.3, [-1.9, 1.8, 1.76]], [38.4, [.1, 5.0, 1.45]], [40.6, [0, 7, 1.35]], [42.0, [0, 9, 1.35]]], 'gira': [[36.0, -9], [38, 5], [42.0, -2]]}]


# ====================================================================== PÁTIO DO EXÉRCITO
NEVOA = (.120, .145, .185)


def neblina(m, d0=18, d1=150, cor=NEVOA, maximo=.96):
    """Ar com poeira: quanto mais longe da câmera, mais o material vira a cor da névoa."""
    if m.get('neblina') or not m.use_nodes:
        return m
    m['neblina'] = True
    n, l = m.node_tree.nodes, m.node_tree.links
    saida = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    de = saida.inputs['Surface'].links[0].from_socket
    cam, mr, em, mx = (n.new('ShaderNode' + k) for k in ('CameraData', 'MapRange', 'Emission', 'MixShader'))
    for k, v in (('From Min', d0), ('From Max', d1), ('To Min', 0), ('To Max', maximo)):
        mr.inputs[k].default_value = v
    mr.interpolation_type = 'SMOOTHERSTEP'
    em.inputs['Color'].default_value = (*cor, 1)
    l.new(cam.outputs['View Distance'], mr.inputs['Value'])
    l.new(mr.outputs[0], mx.inputs[0])
    l.new(de, mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], saida.inputs['Surface'])
    return m


ZB = 7.0


def patio():
    K.ceu_de_noite(tuple(c * 1.0 for c in NEVOA), (.022, .030, .050), (.075, .092, .125), .0, 55, .55)
    chao = neblina(K.textura('concrete_pavement', 5.0, (.42, .43, .46)), 25, 170)
    conc = K.textura('concrete_pavement', 2.6, (.62, .63, .66))
    escuro = liso((.055, .058, .065), .45, .8)
    caixa('chao', (-160, -20, -.2), (160, 260, 0), chao)
    # tropa: 7 blocos, com corredores
    lv = leve()
    neblina(lv['corpo'].materials[0], 16, 120)
    red = brilho((1, .02, .01), 1, True)
    neblina(red, 60, 230, NEVOA, .80)
    K.forca(red, [(40, .75), (53.37, 1.6), (53.50, .9), (53.62, 2.0), (54.2, 1.0)])
    om, rr, total = olhos_malha(red, .030), random.Random(9), 0
    for b in range(-3, 4):
        g = K.vazio('bloco', (b * 11.0, 0, 0))
        salto = [(40, (b * 11.0, 0, 0))]
        for t, h in ((53.37, .09), (53.62, .14), (56.0, .07), (56.5, .07), (57.0, .07)):
            salto += [(t - .12, (b * 11.0, 0, h)), (t, (b * 11.0, 0, 0)), (t + .05, (b * 11.0, 0, 0))]
        mover(g, salto, linear=True)
        for j in range(58):
            for i in range(9):
                x, y = (i - 4) * .98, 11 + j * 1.45 + (j // 10) * 1.6
                p = (x + rr.uniform(-.03, .03), y + rr.uniform(-.04, .04), 0)
                por_malha('s', lv['corpo'], p, rr.uniform(-2, 2), g)
                por_malha('o', om, p, 0, g, 1.0 if j < 14 else 1.5)
                total += 1
    print('EXERCITO', total)
    # fundo: fábrica, chaminés, morros, holofotes
    longe = neblina(T.placas((.20, .21, .23), 6, 4, 'y', .5, .4), 30, 260, NEVOA, .86)
    jan = neblina(brilho((.9, .55, .22), 1, True), 30, 300, NEVOA, .70)
    for x0, x1, y, h in ((-52, 46, 152, 15), (-30, 8, 158, 24), (52, 96, 150, 11), (-104, -60, 150, 12)):
        caixa('predio', (x0, y, 0), (x1, y + 14, h), longe)
        for k in range(int((x1 - x0) / 4)):
            for z in range(2, int(h) - 2, 4):
                if rr.random() < .62:
                    caixa('janela', (x0 + 1 + k * 4, y - .1, z), (x0 + 3 + k * 4, y, z + 1.6), jan)
    for x, h, rad in ((-66, 52, 2.4), (-74, 44, 2.0), (62, 38, 1.8)):
        barra((x, 162, 0), (x, 162, h), rad, longe, None, 32)
        fum = neblina(K.liso((.06, .065, .075), 1), 30, 260, NEVOA, .70)
        for k in range(9):
            o = esfera((x + k * 3.0, 162, h + 1 + k * 2.2), 2.2 + k * .85, fum, None, 20)
            o.scale.z = .7
            mover(o, [(40, (x + k * 3.0, 162, h + 1 + k * 2.2)), (58, (x + k * 3.0 + 4, 162, h + 2 + k * 2.2))])
    feixe, nn, ll, bb = K._base('feixe')
    saida = next(x for x in nn if x.type == 'OUTPUT_MATERIAL')
    tr, em, ad = nn.new('ShaderNodeBsdfTransparent'), nn.new('ShaderNodeEmission'), nn.new('ShaderNodeAddShader')
    em.inputs['Color'].default_value, em.inputs['Strength'].default_value = (.62, .76, 1, 1), .020
    ll.new(tr.outputs[0], ad.inputs[0])
    ll.new(em.outputs[0], ad.inputs[1])
    ll.new(ad.outputs[0], saida.inputs['Surface'])
    feixe.surface_render_method = 'BLENDED'
    for k, x in enumerate((-60, -22, 20, 58)):
        v = K.vazio('holofote', (x, 146, 2))
        o = K.malha('feixe', [(math.cos(a * math.pi / 12) * q, math.sin(a * math.pi / 12) * q, z) for q, z in ((.8, 0), (34, 480)) for a in range(24)], [(a, (a + 1) % 24, 24 + (a + 1) % 24, 24 + a) for a in range(24)], feixe, v, True)
        o.visible_shadow = False
        mover(v, [(40, (G(12), G(-22 + k * 12), 0)), (46, (G(18), G(10 - k * 10), 0)), (52, (G(8), G(-12 + k * 9), 0)), (58, (G(16), G(14 - k * 9), 0))], 'rotation_euler')
    # estandartes dos dois lados da tropa
    pano, aro = neblina(T.tecido((.045, .045, .05), .8), 25, 190), neblina(liso((.50, .02, .015), .6), 40, 260)
    olho = neblina(brilho((1, .03, .02), 1, True), 50, 260, NEVOA, .75)
    mastro = neblina(liso((.16, .165, .18), .4, .8), 25, 190)
    for s in (-1, 1):
        for k in range(9):
            x, y = s * 40.5, 10 + k * 14
            barra((x, y, 0), (x, y, 13), .12, mastro, None, 12)
            barra((x - s * 3.0, y, 12.6), (x, y, 12.6), .07, mastro, None, 10)
            caixa('pano', (min(x - s * .3, x - s * 2.9), y, 4.6), (max(x - s * .3, x - s * 2.9), y + .05, 12.6), pano)
            K.rosca((x - s * 1.6, y - .05, 9.4), .85, .09, aro, None, (G(90), 0, 0))
            barra((x - s * 1.6, y - .07, 9.4), (x - s * 1.6, y, 9.4), .40, olho, None, 28)
    # a sacada e a parede do quartel atrás dele
    caixa('sacada', (-5, -2.6, ZB - .45), (5, .95, ZB), conc, None, .03)
    caixa('mureta', (-5, .62, ZB), (5, .86, ZB + .86), conc, None, .03)
    caixa('corrimao', (-5.1, .55, ZB + .86), (5.1, .93, ZB + .98), T.placas((.24, .25, .27), 1.6, .6, 'z', .30, .9, False), None, .03)
    for x in (-3.6, -1.8, 1.8, 3.6):
        caixa('pilarete', (x - .13, .55, ZB), (x + .13, .93, ZB + .9), escuro, None, .02)
    caixa('quartel', (-22, -3.2, 0), (22, -2.6, 20), T.placas((.17, .18, .20), 2.2, 1.6, 'y', .42, .75))
    caixa('porta', (-1.2, -2.62, ZB), (1.2, -2.55, ZB + 2.7), escuro, None, .03)
    for s in (-1, 1):
        esfera((s * 1.55, -2.45, ZB + 2.45), .09, brilho((1, .72, .42), 6), None, 20)
        K.lampada('POINT', (s * 1.55, -2.2, ZB + 2.45), 60, (1, .70, .42), tam=.06, alcance=7)
    cartaz('procurado1', -1.95, ZB + 1.55, -2.585, .95, -2, None, .04, False, 180)
    cartaz('procurado2', 1.95, ZB + 1.55, -2.585, .95, 3, None, .04, False, 180)
    K.rosca((0, -2.5, ZB + 4.4), .95, .07, liso((.50, .02, .015), .5), None, (G(90), 0, 0))
    barra((0, -2.56, ZB + 4.4), (0, -2.48, ZB + 4.4), .48, brilho((1, .03, .02), .9), None, 40)
    # o comandante
    c = robo('comandante', (0, .02, ZB), 2.05, 180, None, 1.4)
    R.pose(c, 40, ombro_e=(-33, 0, -20), ombro_d=(-33, 0, 20), cotovelo_e=(-16, 0, 6), cotovelo_d=(-16, 0, -6), tronco=(9, 0, 0), cabeca=(4, 0, 0), coxa_e=(0, 0, -5), coxa_d=(0, 0, 5))
    for t, cab, tr in ((41.6, (6, 0, 0), (9, 0, 0)), (43, (2, 0, 10), (9, 0, 3)), (44.4, (2, 0, -10), (9, 0, -3)), (47.2, (8, 0, 0), (9, 0, 0)), (47.7, (0, 0, 5), (11, 0, 0)), (48.6, (6, 0, -5), (13, 0, 0)), (49.4, (-3, 4, 0), (12, 0, 0)), (50.4, (4, 0, 4), (12, 0, 0)),
                       (51.0, (-6, 0, 0), (2, 0, 0)), (51.25, (3, 0, 0), (13, 0, 0)), (52.3, (-2, 0, 0), (10, 0, 0)), (52.75, (5, 0, 0), (14, 0, 0)), (53.4, (0, 0, 0), (9, 0, 0)), (54.8, (8, 0, 0), (9, 0, 0)), (55.2, (-2, 0, 0), (12, 0, 0)), (56.6, (3, 0, 0), (14, 0, 0))):
        R.pose(c, t, cabeca=cab, tronco=tr)
    fala(c, 41.6, 57.0)
    # pelotão detalhado marchando (só na tomada da caçada)
    for i in range(6):
        x, y = (-1.9, -.65, .65, 1.9, -1.3, 1.3)[i], (16.0 if i < 4 else 17.9)
        r = robo(f'marcha{i}', (x, y, 0), 1.9, 0, None, 1.0)
        R.andar(r, 45.4, 47.8, .62, 1.05, True, 0)
        mover(r['raiz'], [(45.4, (x, y, 0)), (47.8, (x, y - 4.3, 0))], linear=True)
        K.mostrar(r['raiz'], [(45.7, 47.45)])
    # luz: lua fria por trás da tropa, refletores e o comandante recortado
    K.lampada('SUN', (30, 120, 60), 1.5, (.62, .76, 1), (0, 0, 0), .01)
    K.lampada('SPOT', (-3.2, -1.6, ZB + 3.6), 170, (1, .86, .72), (0, .1, ZB + 1.4), .03, 48, alcance=8, nome='comandante')
    K.lampada('SPOT', (3.6, 4.5, ZB + 3.0), 420, (.60, .75, 1), (0, 0, ZB + 1.6), .04, 40, alcance=10, nome='rosto')
    for s in (-1, 1):
        K.lampada('SPOT', (s * 16, 3, 14), 9000, (.80, .88, 1), (s * 6, 26, 0), .2, 78, alcance=70, nome='refletor')
    K.lampada('SPOT', (0, 8.5, 4.2), 900, (.75, .85, 1), (0, 14, 1.0), .05, 85, alcance=14, nome='marcha')
    T.sonda((0, .6, ZB + 1.6), 5)
    return {}


TOMADAS_PATIO = [
    {'nome': '17', 'ini': 41.6, 'fim': 44.2, 'passa': 'corte', 'lente': 26,
     'camera': [[41.2, [.35, -.95, ZB + 1.62]], [42.3, [.10, -1.75, ZB + 1.95]], [44.7, [-.10, -2.35, ZB + 2.35]]], 'alvo': [[41.2, [.05, .2, ZB + 1.60]], [42.3, [0, 10, ZB - .2]], [44.7, [0, 22, 4.6]]], 'gira': [[41.2, 6], [44.7, -2]]},
    {'nome': '18', 'ini': 45.78, 'fim': 47.4, 'passa': 'corte', 'lente': 22,
     'camera': [[45.4, [-.25, 9.6, .55]], [47.8, [.15, 8.9, .62]]], 'alvo': [[45.4, [0, 14, 1.35]], [47.8, [0, 13, 1.45]]], 'gira': [[45.4, -7], [47.8, 6]]},
    {'nome': '19', 'ini': 47.4, 'fim': 51.0, 'passa': 'corte', 'lente': 34,
     'camera': [[47.0, [1.25, 2.6, ZB + 1.45]], [49.4, [.45, 1.75, ZB + 1.68]], [51.5, [.12, 1.45, ZB + 1.74]]], 'alvo': [[47.0, [0, .1, ZB + 1.62]], [51.5, [0, .1, ZB + 1.76]]], 'gira': [[47.0, 7], [51.5, -4]]},
    {'nome': '20a', 'ini': 51.0, 'fim': 53.3, 'passa': 'corte', 'lente': 24,
     'camera': [[50.6, [-.95, -2.45, ZB + 2.0]], [53.7, [-.42, -1.75, ZB + 2.0]]], 'alvo': [[50.6, [.75, 6, ZB + .3]], [53.7, [.55, 10, ZB + .1]]], 'gira': [[50.6, -7], [53.7, 3]]},
    {'nome': '20b', 'ini': 53.3, 'fim': 54.95, 'passa': 'corte', 'lente': 24,
     'camera': [[52.9, [1.2, 7.6, 1.35]], [53.65, [.9, 7.9, 1.55]], [55.4, [.4, 6.2, 3.4]]], 'alvo': [[52.9, [.3, 14, 1.65]], [55.4, [0, 22, 1.6]]], 'gira': [[52.9, 8], [53.37, -4], [53.62, 5], [53.8, -3], [55.4, 0]]},
    {'nome': '20c', 'ini': 54.95, 'fim': 57.2, 'passa': 'corte', 'lente': 45,
     'camera': [[54.5, [.35, 1.75, ZB + 1.70]], [57.7, [.05, 1.12, ZB + 1.80]]], 'alvo': [[54.5, [0, .15, ZB + 1.78]], [57.7, [0, .15, ZB + 1.82]]], 'gira': [[54.5, -6], [57.7, 3]]}]

LUGARES = {'estande': (estande, TOMADAS_ESTANDE, .25), 'sala': (sala_escura, TOMADAS_SALA, .2), 'campo': (campo, TOMADAS_CAMPO, 0.0), 'quarto': (quarto, TOMADAS_QUARTO, .2),
           'fabrica': (fabrica, TOMADAS_FABRICA, .25), 'patio': (patio, TOMADAS_PATIO, .3)}
