"""Robô 3D de metal (desenho nosso: esqueleto de máquina com olhos vermelhos), com juntas para animar.

O crânio e o peito são esculpidos por campo de distância (formas que se fundem, com recortes para os olhos) e viram malha
pelo OpenVDB que já vem no Blender. O resto são hastes, pistões, vértebras e costelas. Cada osso vira uma malha só.
Frente do robô = -Y. Uso: r = criar('nome', pos, altura, vira=graus); pose(r, segundo, junta=(x, y, z) em graus); andar(r, t0, t1).
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit as K

MOLDES = {}
# junta: (junta mãe, posição em relação a ela), para um robô de 1,85 m
JUNTAS = {'quadril': (None, (0, 0, .97)), 'tronco': ('quadril', (0, 0, .09)), 'pescoco': ('tronco', (0, -.005, .47)), 'cabeca': ('pescoco', (0, -.01, .055)),
          'queixo': ('cabeca', (0, -.01, .105))}
for _l, _q in (('e', -1), ('d', 1)):
    JUNTAS.update({'ombro_' + _l: ('tronco', (_q * .235, 0, .395)), 'cotovelo_' + _l: ('ombro_' + _l, (_q * .015, 0, -.31)), 'mao_' + _l: ('cotovelo_' + _l, (0, 0, -.285)),
                   'coxa_' + _l: ('quadril', (_q * .105, 0, -.03)), 'joelho_' + _l: ('coxa_' + _l, (0, 0, -.43)), 'pe_' + _l: ('joelho_' + _l, (0, 0, -.43))})


# ------------------------------------------------------------------ escultura por campo de distância
def elip(P, c, r):
    p = (P - np.array(c)) / np.array(r)
    k0 = np.linalg.norm(p, axis=-1)
    k1 = np.linalg.norm(p / np.array(r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def caps(P, a, b, r):
    a, b = np.array(a), np.array(b)
    h = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[..., None]
    return np.linalg.norm(P - a - h * (b - a), axis=-1) - r


def une(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def tira(a, b, k):
    return -une(-a, b, k)


def esculpir(nome, campo, lo, hi, passo, mat):
    try:
        import openvdb as vdb
    except ImportError:
        import pyopenvdb as vdb
    lo, hi = np.array(lo), np.array(hi)
    n = np.ceil((hi - lo) / passo).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * passo for i in range(3)], indexing='ij'), -1)
    d = campo(g).astype(np.float32)
    grid = vdb.FloatGrid(float(passo * 4))
    grid.copyFromArray(np.clip(d, -passo * 4, passo * 4))
    pts, tri, quad = grid.convertToPolygons(0.0, 0.0)
    v = lo + pts * passo
    f = [tuple(int(i) for i in x) for x in tri] + [tuple(int(i) for i in x) for x in quad]
    o = K.malha(nome, [tuple(map(float, x)) for x in v], f, mat, None, True)
    return o


def cranio(P):
    P = P.copy()
    x = np.abs(P[..., 0])
    P[..., 0] = x  # simétrico
    d = elip(P, (0, .03, .255), (.112, .138, .108))
    d = une(d, elip(P, (0, -.045, .185), (.082, .088, .085)), .03)
    d = une(d, caps(P, (.0, -.128, .222), (.082, -.098, .236), .017), .014)   # sobrancelha de metal
    d = une(d, elip(P, (.070, -.088, .158), (.030, .032, .018)), .016)        # maçã do rosto
    d = une(d, caps(P, (.078, -.07, .155), (.104, .03, .165), .012), .012)    # arco até a orelha
    d = une(d, elip(P, (0, -.098, .128), (.046, .036, .026)), .014)           # maxilar de cima
    d = tira(d, elip(P, (.043, -.140, .188), (.031, .046, .022)), .007)       # órbitas
    d = tira(d, elip(P, (.008, -.150, .150), (.009, .034, .017)), .004)       # nariz
    d = tira(d, elip(P, (.088, -.062, .118), (.026, .062, .030)), .010)       # vão da bochecha
    d = tira(d, elip(P, (.128, -.02, .222), (.026, .060, .040)), .010)        # têmpora
    d = np.maximum(d, -(np.abs(P[..., 1] - .03) - .0022) if False else d)
    risco = np.maximum(np.abs(np.linalg.norm(P - np.array((0, .03, .255)), axis=-1) - .118) - .02, np.abs(P[..., 1] + .022) - .0022)
    return tira(d, np.where(P[..., 2] > .262, risco, 1.0), .002)


def mandibula(P):
    P = P.copy()
    P[..., 0] = np.abs(P[..., 0])
    d = caps(P, (.084, .022, .022), (.074, -.035, -.032), .0135)
    d = une(d, caps(P, (.074, -.035, -.032), (.034, -.105, -.046), .0135), .012)
    d = une(d, caps(P, (0, -.112, -.046), (.034, -.105, -.046), .017), .012)
    return une(d, elip(P, (0, -.094, -.022), (.042, .026, .014)), .010)


def peito(P):
    P = P.copy()
    P[..., 0] = np.abs(P[..., 0])
    d = elip(P, (.085, -.045, .345), (.112, .075, .078))
    d = une(d, elip(P, (0, .035, .36), (.17, .085, .085)), .03)
    d = une(d, caps(P, (.03, -.04, .42), (.225, -.0, .405), .026), .02)
    d = tira(d, elip(P, (0, -.125, .33), (.012, .06, .12)), .008)
    d = tira(d, caps(P, (.035, -.145, .318), (.165, -.115, .338), .006), .004)
    return tira(d, caps(P, (.05, -.142, .292), (.15, -.112, .306), .005), .004)


# ------------------------------------------------------------------ peças de cada osso
def juntar(nome, objs):
    """Uma malha só com tudo (modificadores aplicados)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm, mats = bmesh.new(), []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        ini = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        for f in bm.faces[ini:]:
            f.material_index = mats.index(m)
    out = bpy.data.meshes.new(nome)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    for o in objs:
        bpy.data.objects.remove(o)
    return out


def moldes():
    if MOLDES:
        return MOLDES
    cromo, escuro = K.liso((.62, .64, .68), .27, 1.0), K.liso((.075, .078, .088), .42, .9)
    medio = K.liso((.30, .31, .34), .35, 1.0)
    olho, aro = K.brilho((1, .035, .02), 14, True), K.liso((.02, .02, .022), .5, .6)
    next(x for x in olho.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 14
    B, E, C, R = K.barra, K.esfera, K.caixa, K.rosca

    def por(nome, f):
        antes = set(bpy.data.objects)
        f()
        MOLDES[nome] = juntar('robo_' + nome, [o for o in bpy.data.objects if o not in antes])

    def cabeca():
        esculpir('cranio', cranio, (-.15, -.19, .07), (.15, .20, .39), .0034, cromo)
        for s in (-1, 1):
            E((s * .043, -.112, .188), .0155, olho, None, 20)
            o = R((s * .043, -.121, .188), .0195, .004, aro, None, (math.radians(90), 0, 0))
            o.scale = (1.15, 1, 1)
            B((s * .098, .03, .185), (s * .125, .03, .185), .032, medio, None, 28)
            B((s * .124, .03, .185), (s * .131, .03, .185), .019, escuro, None, 20)
            B((s * .07, .06, .115), (s * .035, .03, .0), .007, medio, None, 10)
            B((s * .085, -.02, .165), (s * .080, .005, .12), .006, escuro, None, 10)
        for i in range(8):  # dentes de cima
            a = (i - 3.5) * .155
            x, y = .050 * math.sin(a) * 1.25, -.078 - .050 * math.cos(a)
            C('dente', (x - .0052, y - .004, .089), (x + .0052, y + .006, .111), cromo, None, .0025)
        E((0, -.07, .105), .038, escuro, None, 16)
        B((0, .03, .0), (0, .03, .14), .030, escuro, None, 18)

    def queixo():
        esculpir('mandibula', mandibula, (-.12, -.15, -.09), (.12, .06, .06), .0034, cromo)
        for i in range(8):
            a = (i - 3.5) * .155
            x, y = .048 * math.sin(a) * 1.25, -.072 - .050 * math.cos(a)
            C('dente', (x - .005, y - .004, -.022), (x + .005, y + .006, -.0175 + .012), cromo, None, .0025)
        for s in (-1, 1):
            B((s * .095, .022, .022), (s * .074, .022, .022), .014, medio, None, 18)

    def pescoco():
        for k in range(4):
            B((0, 0, -.045 + k * .026), (0, 0, -.028 + k * .026), .032 - .002 * (k % 2), medio if k % 2 else escuro, None, 20)
        for s in (-1, 1):
            B((s * .075, .02, -.05), (s * .04, -.01, .06), .008, cromo, None, 10)
            B((s * .075, .02, -.05), (s * .058, .005, .005), .013, escuro, None, 12)
            B((s * .035, .05, -.05), (s * .03, .04, .06), .007, escuro, None, 10)

    def tronco():
        esculpir('peito', peito, (-.29, -.16, .22), (.29, .16, .47), .0048, cromo)
        for k in range(9):  # coluna
            B((0, .045, .0 + k * .034), (0, .045, .022 + k * .034), .034, medio if k % 2 else escuro, None, 18)
        for k, (w, z) in enumerate(((.150, .245), (.138, .205), (.120, .165), (.098, .125))):  # costelas
            o = R((0, .012, z), 1, .075, cromo, None, (math.radians(-9), 0, 0))
            o.scale = (w, .095 - k * .006, .145)
        B((0, -.085, .12), (0, -.092, .27), .012, medio, None, 12)
        E((0, -.118, .375), .024, K.brilho((1, .035, .02), 1), None, 20)
        R((0, -.126, .375), .027, .006, aro, None, (math.radians(90), 0, 0))
        E((0, .0, .20), .075, escuro, None, 20)
        for s in (-1, 1):
            B((s * .06, .0, .02), (s * .085, .01, .14), .011, cromo, None, 12)
            B((s * .06, .0, .02), (s * .073, .005, .08), .017, escuro, None, 12)
            B((s * .16, .045, .32), (s * .10, .095, .14), .009, escuro, None, 10)

    def quadril():
        C('bacia', (-.085, -.05, -.02), (.085, .06, .06), medio, None, .022)
        for s in (-1, 1):
            o = E((s * .085, .01, .02), .062, cromo, None, 24)
            o.scale = (.75, 1, 1.1)
            B((s * .06, -.035, .05), (s * .105, -.03, -.03), .012, cromo, None, 12)
        C('placa', (-.04, -.066, -.06), (.04, -.04, .045), cromo, None, .012)
        B((0, .03, .0), (0, .04, .09), .036, escuro, None, 18)

    def haste(comp, r, s):
        """Osso duplo com pistão, do 0 até -comp."""
        E((0, 0, 0), r * 2.0, medio, None, 24)
        B((-r * 2.1, 0, 0), (r * 2.1, 0, 0), r * 1.35, escuro, None, 20)
        for q in (-1, 1):
            B((q * r * .85, 0, -r), (q * r * .62, 0, -comp + r), r * .62, cromo, None, 14)
        B((0, r * 1.5, -r * 1.2), (0, r * 1.15, -comp * .55), r * .66, escuro, None, 14)
        B((0, r * 1.15, -comp * .5), (0, r * .9, -comp + r * .6), r * .36, cromo, None, 12)
        for k in (.3, .62, .86):
            C('anel', (-r * 1.5, -r * .75, -comp * k - r * .3), (r * 1.5, r * .75, -comp * k + r * .3), medio, None, r * .2)

    def ombro(s):
        def f():
            haste(.31, .025, s)
            o = E((s * .012, 0, .012), .068, cromo, None, 28)
            o.scale = (.85, 1, .9)
            C('placa', (-.034, -.046, -.2), (.034, -.024, -.07), cromo, None, .012)
        return f

    def antebraco(s):
        def f():
            haste(.285, .021, s)
            C('placa', (-.032, -.042, -.19), (.032, -.02, -.05), cromo, None, .011)
        return f

    def mao(s):
        def f():
            E((0, 0, 0), .026, escuro, None, 18)
            C('palma', (-.018, -.045, -.092), (.018, .045, -.015), medio, None, .010)
            C('dorso', (s * .012 - .009, -.038, -.085), (s * .012 + .009, .038, -.022), cromo, None, .006)
            for k in range(4):
                y = -.036 + k * .024
                a, b, c = (0, y, -.094), (-s * .010, y * 1.12, -.132), (-s * .030, y * 1.12, -.162)
                E(a, .0115, escuro, None, 12)
                B(a, b, .0085, cromo, None, 10)
                E(b, .010, escuro, None, 12)
                B(b, c, .0072, cromo, None, 10)
                E(c, .0074, cromo, None, 10)
            a, b, c = (-s * .012, -.048, -.04), (-s * .022, -.074, -.072), (-s * .034, -.078, -.102)
            E(a, .013, escuro, None, 12)
            B(a, b, .0095, cromo, None, 10)
            E(b, .0105, escuro, None, 12)
            B(b, c, .008, cromo, None, 10)
            E(c, .008, cromo, None, 10)
        return f

    def coxa(s):
        def f():
            haste(.43, .031, s)
            C('placa', (-.05, -.062, -.30), (.05, -.034, -.09), cromo, None, .016)
        return f

    def canela(s):
        def f():
            haste(.43, .026, s)
            o = E((0, -.03, 0), .044, cromo, None, 24)
            o.scale = (.95, .7, 1.1)
            C('placa', (-.038, -.054, -.33), (.038, -.026, -.09), cromo, None, .014)
        return f

    def pe(s):
        def f():
            E((0, 0, 0), .036, escuro, None, 20)
            C('calcanhar', (-.038, .0, -.11), (.038, .075, -.035), medio, None, .014)
            C('peito_do_pe', (-.042, -.105, -.10), (.042, .03, -.045), cromo, None, .018)
            for k in (-1, 0, 1):
                C('dedo', (k * .030 - .013, -.175, -.11), (k * .030 + .013, -.095, -.065), cromo, None, .010)
        return f

    for nome, f in (('cabeca', cabeca), ('queixo', queixo), ('pescoco', pescoco), ('tronco', tronco), ('quadril', quadril)):
        por(nome, f)
    for lado, s in (('e', -1), ('d', 1)):
        for nome, f in (('ombro', ombro), ('cotovelo', antebraco), ('mao', mao), ('coxa', coxa), ('joelho', canela), ('pe', pe)):
            por(f'{nome}_{lado}', f(s))
    return MOLDES


# ------------------------------------------------------------------ robô na cena
def criar(nome, pos, altura=1.85, pai=None, vira=0, aparece=None, luz_olhos=1.2, md=None, juntas=None):
    """Devolve a raiz; as juntas ficam em raiz['j'] = nomes dos objetos. vira = graus (0 = olhando para -Y)."""
    md = md or moldes()  # outro corpo com as mesmas juntas: ver tora3d.py
    raiz = K.vazio(nome, pos, pai)
    corpo = K.vazio(nome + '_vira', pai=raiz)
    corpo.rotation_euler.z = math.radians(vira)
    corpo.scale = (altura / 1.85 * 1.0,) * 3
    js = {}
    for j, (mae, p) in (juntas or JUNTAS).items():
        o = bpy.data.objects.new(f'{nome}_{j}', md[j])
        K.ligar(o, js[mae] if mae else corpo)
        o.location = p
        js[j] = o
    js['cabeca'].scale = (1.12,) * 3
    if luz_olhos:
        l = K.lampada('POINT', (0, -.22, .19), luz_olhos, (1, .05, .03), tam=.03, pai=js['cabeca'], sombra=False, alcance=1.6, nome=nome + '_olhos')
        l.visible_glossy = False if hasattr(l, 'visible_glossy') else None
    raiz['robo'] = nome
    r = {'raiz': raiz, 'vira': corpo, **js}
    pose(r, -9, ombro_e=(6, 0, -9), ombro_d=(6, 0, 9), cotovelo_e=(-16, 0, 0), cotovelo_d=(-16, 0, 0))
    if aparece:
        K.mostrar(raiz, aparece)
    return r


def pose(r, t, **juntas):
    """Chave de rotação em graus. Valor com 3 números = (x, y, z). Nos braços o y abre para o lado."""
    for j, g in juntas.items():
        o = r[j]
        o.rotation_euler = [math.radians(x) for x in g]
        o.keyframe_insert('rotation_euler', frame=K.q(t))


def girar(r, chaves):
    K.mover(r['vira'], [(t, (0, 0, math.radians(g))) for t, g in chaves], 'rotation_euler')


def vivo(r, t0, t1, fase=0.0, passo=.5, forca=1.0):
    """Parado, mas ligado: a cabeça varre de um lado ao outro em trancos de máquina, o tronco compensa."""
    k, t = 0, t0
    alvos = (0, 22, 22, -4, -24, -24, 8, 0)
    while t <= t1:
        a = alvos[(k + int(fase * 8)) % 8] * forca
        pose(r, t, cabeca=(-2 + 3 * ((k + 1) % 2), 0, a), tronco=(1.5 * math.sin(k * 1.3 + fase), 0, a * .22), queixo=(2 + 3 * (k % 3 == 0), 0, 0))
        pose(r, t + passo * .62, cabeca=(-2 + 3 * ((k + 1) % 2), 0, a))
        t += passo
        k += 1


def andar(r, t0, t1, ciclo=.64, forca=1.0, bracos=True, fase=0.0):
    """Passo pesado: joelho dobra ao subir, o corpo cai em cada pisada."""
    n = max(2, round((t1 - t0) / ciclo * 8))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        w = 2 * math.pi * ((t - t0) / ciclo + fase)
        kw = {}
        for lado, f in (('e', 0), ('d', math.pi)):
            s, c = math.sin(w + f), math.cos(w + f)
            kw['coxa_' + lado] = (-26 * s * forca - 4, 0, 0)
            kw['joelho_' + lado] = ((8 + 46 * max(0, c) * forca), 0, 0)
            kw['pe_' + lado] = ((18 * s - 20 * max(0, c)) * forca, 0, 0)
            if bracos:
                kw['ombro_' + lado] = (24 * s * forca, 0, -9 if lado == 'e' else 9)
                kw['cotovelo_' + lado] = (-26 - 12 * s, 0, 0)
        kw['tronco'] = (5, 0, 6 * math.sin(w) * forca)
        kw['quadril'] = (0, 2.5 * math.sin(w) * forca, -5 * math.sin(w) * forca)
        pose(r, t, **kw)
        r['quadril'].location = (0, 0, .97 - .028 * abs(math.cos(w)) * forca)
        r['quadril'].keyframe_insert('location', frame=K.q(t))


def sentar(r, t=-9):
    pose(r, t, coxa_e=(-88, 0, 4), coxa_d=(-88, 0, -4), joelho_e=(80, 0, 0), joelho_d=(80, 0, 0), ombro_e=(-28, 0, -6), ombro_d=(-28, 0, 6), cotovelo_e=(-58, 0, 0), cotovelo_d=(-58, 0, 0))
