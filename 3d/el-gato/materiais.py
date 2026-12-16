"""Superfícies com relevo, brilho e desgaste, feitas por nós (sem imagem): nenhuma parede ou piso é um bloco liso.

Medidas em metros. eixo = direção para onde a superfície olha ('x', 'y' ou 'z').
"""
import math

import bpy

import kit as K


class Nos:
    """Contas com nós: cada função aceita número ou saída de outro nó."""

    def __init__(s, nome):
        s.m, s.n, s.l, s.b = K._base(nome)
        s.co = s.n.new('ShaderNodeTexCoord').outputs['Object']

    def liga(s, v, e):
        if isinstance(v, (int, float)):
            e.default_value = v
        elif isinstance(v, tuple):
            e.default_value = (*v, 1) if len(e.default_value) == 4 and len(v) == 3 else v
        else:
            s.l.new(v, e)

    def c(s, op, a, b=0.0, d=0.0):
        x = s.n.new('ShaderNodeMath')
        x.operation = op
        for v, e in zip((a, b, d), x.inputs):
            s.liga(v, e)
        return x.outputs[0]

    def soma(s, a, b): return s.c('ADD', a, b)
    def sub(s, a, b): return s.c('SUBTRACT', a, b)
    def vezes(s, a, b): return s.c('MULTIPLY', a, b)
    def fr(s, a): return s.c('FRACT', a)
    def chao(s, a): return s.c('FLOOR', a)
    def menor(s, a, b): return s.c('MINIMUM', a, b)
    def modulo(s, a): return s.c('ABSOLUTE', a)

    def degrau(s, x, a, b, de=0.0, ate=1.0):
        """Passagem suave de `de` (em a) até `ate` (em b)."""
        r = s.n.new('ShaderNodeMapRange')
        r.interpolation_type = 'SMOOTHSTEP'
        for k, v in (('Value', x), ('From Min', a), ('From Max', b), ('To Min', de), ('To Max', ate)):
            s.liga(v, r.inputs[k])
        return r.outputs[0]

    def vetor(s, x, y, z=0.0):
        v = s.n.new('ShaderNodeCombineXYZ')
        for a, e in zip((x, y, z), v.inputs):
            s.liga(a, e)
        return v.outputs[0]

    def uv(s, eixo):
        q = s.n.new('ShaderNodeSeparateXYZ')
        s.l.new(s.co, q.inputs[0])
        a, b = {'x': ('Y', 'Z'), 'y': ('X', 'Z'), 'z': ('X', 'Y')}[eixo]
        return q.outputs[a], q.outputs[b]

    def ruido(s, escala, detalhe=4, rug=.55, vet=None, torcer=0.0):
        t = s.n.new('ShaderNodeTexNoise')
        s.l.new(vet or s.co, t.inputs['Vector'])
        for k, v in (('Scale', escala), ('Detail', detalhe), ('Roughness', rug), ('Distortion', torcer)):
            t.inputs[k].default_value = v
        return t.outputs[0]

    def sorte(s, vet):
        t = s.n.new('ShaderNodeTexWhiteNoise')
        s.l.new(vet, t.inputs['Vector'])
        return t.outputs['Value']

    def cor(s, fator, a, b, modo='MIX'):
        x = s.n.new('ShaderNodeMix')
        x.data_type, x.blend_type = 'RGBA', modo
        for k, v in (('Factor', fator), ('A', a), ('B', b)):
            s.liga(v, next(e for e in x.inputs if e.name == k and e.type == ('VALUE' if k == 'Factor' else 'RGBA')))
        return next(e for e in x.outputs if e.type == 'RGBA')

    def cinza(s, v):
        x = s.n.new('ShaderNodeCombineColor')
        for e in x.inputs:
            s.liga(v, e)
        return x.outputs[0]

    def fim(s, cor, rug, altura=None, fundo=.01, metal=0.0, verniz=0.0):
        s.liga(cor, s.b.inputs['Base Color'])
        s.liga(rug, s.b.inputs['Roughness'])
        s.liga(metal, s.b.inputs['Metallic'])
        s.liga(verniz, s.b.inputs['Coat Weight'])
        s.b.inputs['Coat Roughness'].default_value = .06
        if altura is not None:
            p = s.n.new('ShaderNodeBump')
            p.inputs['Strength'].default_value, p.inputs['Distance'].default_value = 1, fundo
            s.l.new(altura, p.inputs['Height'])
            s.l.new(p.outputs[0], s.b.inputs['Normal'])
        return s.m


def _guarda(f):
    def g(*a, **k):
        c = (f.__name__, a, tuple(sorted(k.items())))
        if c not in K._mat:
            K._mat[c] = f(*a, **k)
        return K._mat[c]
    return g


def _borda(s, u, v, w, h):
    """(distância até a junta em u, em v, número sorteado da peça), em metros."""
    a, b = s.c('DIVIDE', u, w), s.c('DIVIDE', v, h)
    fa, fb = s.fr(a), s.fr(b)
    du = s.vezes(s.menor(fa, s.sub(1.0, fa)), w)
    dv = s.vezes(s.menor(fb, s.sub(1.0, fb)), h)
    return du, dv, s.sorte(s.vetor(s.chao(a), s.chao(b), 3.0))


@_guarda
def placas(cor, w=.95, h=.62, eixo='y', rug=.42, metal=.55, rebites=True, junta=.005):
    """Chapas de metal: junta funda, quina que pega luz, rebites nos cantos, manchas de uso no brilho."""
    s = Nos('placas')
    u, v = s.uv(eixo)
    du, dv, sorte = _borda(s, u, v, w, h)
    d = s.menor(du, dv)
    chapa = s.degrau(d, junta, junta + .004)
    alt = s.degrau(d, junta * .5, junta + .014)
    uso = s.ruido(2.3, 6, .62)
    fino = s.ruido(38, 3, .6)
    tom = s.soma(s.soma(.80, s.vezes(sorte, .30)), s.vezes(s.sub(uso, .5), .55))
    c = s.cor(1.0, cor, s.cinza(tom), 'MULTIPLY')
    rg = s.soma(s.soma(rug - .16, s.vezes(uso, .30)), s.vezes(s.sub(fino, .5), .10))
    if rebites:
        x, y = s.sub(du, .042), s.sub(dv, .042)
        r = s.c('SQRT', s.soma(s.vezes(x, x), s.vezes(y, y)))
        reb = s.degrau(r, .0125, .008)
        c = s.cor(reb, c, tuple(min(1, q * 2.6 + .05) for q in cor))
        alt = s.soma(alt, s.vezes(reb, .6))
        rg = s.c('MULTIPLY_ADD', reb, -.18, rg)
    c = s.cor(chapa, tuple(q * .10 for q in cor), c)
    alt = s.soma(alt, s.vezes(fino, .025))
    return s.fim(c, s.c('MAXIMUM', rg, .12), alt, .012, metal)


@_guarda
def marmore(passo=.5, rug=.10):
    """Piso xadrez de mármore polido, com veios, rejunte e reflexo."""
    s = Nos('marmore')
    u, v = s.uv('z')
    u, v = s.soma(u, 50.013), s.soma(v, 50.013)
    du, dv, sorte = _borda(s, u, v, passo, passo)
    par = s.c('MODULO', s.soma(s.chao(s.c('DIVIDE', u, passo)), s.chao(s.c('DIVIDE', v, passo))), 2.0)
    vet = s.vetor(s.soma(u, s.vezes(sorte, 9.0)), v, s.vezes(sorte, 5.0))
    n = s.ruido(1.9, 7, .62, vet, 1.3)
    n2 = s.ruido(4.6, 5, .6, vet, .8)
    veio = s.soma(s.degrau(s.modulo(s.sub(n, .5)), .020, .0), s.vezes(s.degrau(s.modulo(s.sub(n2, .5)), .012, .0), .45))
    veio = s.vezes(veio, s.degrau(s.ruido(1.1, 2), .50, .68))
    claro = s.cor(s.vezes(veio, .55), s.cor(n, (.60, .60, .63), (.72, .72, .75)), (.34, .35, .40))
    escuro = s.cor(s.vezes(veio, .20), s.cor(n, (.008, .008, .011), (.026, .026, .034)), (.30, .31, .36))
    d = s.menor(du, dv)
    c = s.cor(s.degrau(d, .0025, .0045), (.10, .10, .115), s.cor(par, claro, escuro))
    rg = s.c('MULTIPLY_ADD', s.ruido(3.0, 5), .16, rug - .05)
    return s.fim(c, rg, s.degrau(d, .001, .007), .004, 0.0, .5)


@_guarda
def losangos(cor, passo=.21, eixo='y', rug=.62, fundo=.035):
    """Parede acolchoada em losangos, com costura funda."""
    s = Nos('losangos')
    u, v = s.uv(eixo)
    f = [s.fr(s.c('DIVIDE', s.soma(u, s.vezes(v, q)), passo * 1.414)) for q in (1.0, -1.0)]
    g = [s.sub(1.0, s.modulo(s.sub(s.vezes(x, 2.0), 1.0))) for x in f]
    m = s.menor(*g)
    alt = s.c('POWER', s.c('MAXIMUM', m, 0.0), .55)
    c = s.cor(s.degrau(m, .0, .16), tuple(q * .28 for q in cor), s.cor(s.ruido(5, 4), tuple(q * .85 for q in cor), tuple(min(1, q * 1.12) for q in cor)))
    return s.fim(c, s.c('MULTIPLY_ADD', s.ruido(60, 2), .2, rug - .1), s.soma(alt, s.vezes(s.ruido(160, 2), .02)), fundo)


@_guarda
def bolinhas(cor, passo=.10, rug=.55):
    """Piso de borracha com bolinhas em relevo e juntas a cada 1 m."""
    s = Nos('bolinhas')
    u, v = s.uv('z')
    b = s.c('DIVIDE', v, passo)
    a = s.soma(s.c('DIVIDE', u, passo), s.vezes(s.c('MODULO', s.modulo(s.chao(b)), 2.0), .5))
    x, y = s.sub(s.fr(a), .5), s.sub(s.fr(b), .5)
    r = s.c('SQRT', s.soma(s.vezes(x, x), s.vezes(y, y)))
    bo = s.degrau(r, .34, .24)
    du, dv, sorte = _borda(s, u, v, 1.0, 1.0)
    j = s.degrau(s.menor(du, dv), .003, .007)
    suj = s.ruido(1.6, 6, .65)
    c = s.cor(1.0, s.cor(bo, tuple(q * .78 for q in cor), tuple(min(1, q * 1.10) for q in cor)), s.cinza(s.soma(.72, s.vezes(suj, .52))), 'MULTIPLY')
    c = s.cor(j, tuple(q * .3 for q in cor), c)
    return s.fim(c, s.c('MULTIPLY_ADD', suj, .35, rug - .2), s.soma(bo, j), .006)


@_guarda
def borracha(cor, passo=.055, rug=.38):
    """Tapete de borracha trançada (dormitório): losanguinhos que brilham na luz rasante."""
    s = Nos('borracha')
    u, v = s.uv('z')
    g = [s.modulo(s.c('SINE', s.vezes(s.soma(u, s.vezes(v, q)), math.pi / passo))) for q in (1.0, -1.0)]
    m = s.vezes(*g)
    c = s.cor(s.degrau(m, .1, .7), tuple(q * .3 for q in cor), tuple(min(1, q * 1.5) for q in cor))
    return s.fim(c, s.c('MULTIPLY_ADD', s.ruido(3, 4), .3, rug - .15), m, .009, .15)


@_guarda
def carpete(cor, salpico, placa=.75):
    """Carpete em placas, com salpicos claros e pelo."""
    s = Nos('carpete')
    u, v = s.uv('z')
    du, dv, sorte = _borda(s, u, v, placa, placa)
    q = .019
    cel = s.sorte(s.vetor(s.chao(s.c('DIVIDE', u, q)), s.chao(s.c('DIVIDE', v, q * .8)), 1.0))
    pelo = s.ruido(170, 3, .7)
    base = s.cor(1.0, cor, s.cinza(s.soma(s.soma(.62, s.vezes(sorte, .30)), s.vezes(pelo, .55))), 'MULTIPLY')
    c = s.cor(s.vezes(s.degrau(cel, .935, .95), .45), base, salpico)
    j = s.degrau(s.menor(du, dv), .002, .008)
    return s.fim(s.cor(j, tuple(x * .45 for x in cor), c), .92, s.soma(s.vezes(pelo, .6), j), .007)


@_guarda
def canelado(cor, passo=.115, eixo='y', rug=.38, metal=.5, escala=.5):
    """Painéis canelados, cada um com as ranhuras numa direção (parede da cabine)."""
    s = Nos('canelado')
    u, v = s.uv(eixo)
    t = s.n.new('ShaderNodeTexVoronoi')
    t.distance, t.inputs['Scale'].default_value, t.inputs['Randomness'].default_value = 'MANHATTAN', escala, .8
    s.l.new(s.vetor(u, v), t.inputs['Vector'])
    sc = s.n.new('ShaderNodeSeparateColor')
    s.l.new(t.outputs['Color'], sc.inputs[0])
    an = s.vezes(s.chao(s.vezes(sc.outputs[0], 5.99)), math.pi / 6)
    k = s.soma(s.vezes(u, s.c('COSINE', an)), s.vezes(v, s.c('SINE', an)))
    f = s.modulo(s.sub(s.vezes(s.fr(s.c('DIVIDE', k, passo)), 2.0), 1.0))
    alt = s.degrau(f, .05, .95)
    c = s.cor(alt, tuple(q * .55 for q in cor), s.cor(s.ruido(2.5, 5), tuple(q * .85 for q in cor), tuple(min(1, q * 1.25) for q in cor)))
    return s.fim(c, s.c('MULTIPLY_ADD', s.ruido(4, 5), .25, rug - .12), alt, .016, metal)


@_guarda
def tecido(cor, rug=.62, dobras=1.0):
    """Náilon acolchoado: trama fina, amassados e um brilho de veludo na borda."""
    s = Nos('tecido')
    am = s.ruido(5.5, 5, .55, None, .9)
    trama = s.ruido(210, 2, .7)
    c = s.cor(am, tuple(q * .62 for q in cor), tuple(min(1, q * 1.28) for q in cor))
    m = s.fim(c, s.c('MULTIPLY_ADD', am, .22, rug - .12), s.soma(s.vezes(am, dobras), s.vezes(trama, .035)), .045)
    s.b.inputs['Sheen Weight'].default_value, s.b.inputs['Sheen Roughness'].default_value = .5, .4
    s.b.inputs['Sheen Tint'].default_value = (*[min(1, q * 1.5 + .15) for q in cor], 1)
    return m


def vivo(m, chave='vivo'):
    """Tira o ar de plástico liso de um material do kit.liso: brilho irregular e cor com leve desgaste."""
    if m.get(chave) or not m.use_nodes:
        return m
    m[chave] = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next((x for x in n if x.type == 'BSDF_PRINCIPLED'), None)
    if b is None or b.inputs['Roughness'].links or b.inputs['Base Color'].links or b.inputs['Alpha'].default_value < 1:
        return m
    rg, cor = b.inputs['Roughness'].default_value, tuple(b.inputs['Base Color'].default_value)[:3]
    co, t, f, r, x, bp = (n.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'TexNoise', 'MapRange', 'Mix', 'Bump'))
    t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Roughness'].default_value = 6, 6, .62
    f.inputs['Scale'].default_value, f.inputs['Detail'].default_value = 90, 2
    for q in (t, f):
        l.new(co.outputs['Object'], q.inputs['Vector'])
    l.new(t.outputs[0], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .3, .7
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = max(.04, rg * .62), min(1, rg * 1.3)
    l.new(r.outputs[0], b.inputs['Roughness'])
    x.data_type = 'RGBA'
    A, B = [e for e in x.inputs if e.type == 'RGBA'][:2]
    A.default_value, B.default_value = (*[q * .78 for q in cor], 1), (*[min(1, q * 1.16) for q in cor], 1)
    l.new(t.outputs[0], next(e for e in x.inputs if e.name == 'Factor' and e.type == 'VALUE'))
    l.new(next(e for e in x.outputs if e.type == 'RGBA'), b.inputs['Base Color'])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .35, .0015
    l.new(f.outputs[0], bp.inputs['Height'])
    l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def sonda(pos, alcance=6.0):
    """Captura o ambiente para os reflexos mostrarem o que está fora do quadro."""
    d = bpy.data.lightprobes.new('sonda', 'SPHERE')
    d.influence_distance = alcance
    o = bpy.data.objects.new('sonda', d)
    o.location = pos
    return K.ligar(o)


def recorte(de, para, forca, cor, furos, barras=(), cone=60, tam=.003, vao=.5, energia=None):
    """Luz recortada: um foco duro que passa por uma máscara e desenha a janela (ou a viga) na parede e no chão.

    furos = [(x, z, largura, altura, canto)] na parede de destino, em metros, a partir do ponto `para`.
    barras = [(x0, z0, x1, z1, grossura)]: vigas na frente da luz, também medidas no destino.
    """
    from mathutils import Matrix, Vector
    A, B = Vector(de), Vector(para)
    l = K.lampada('SPOT', de, forca, cor, para, tam, cone, nome='recorte')
    if energia:
        K.energia(l, energia)
    D = (B - A).length
    e = vao / D
    frente = (B - A).normalized()
    lado = frente.cross(Vector((0, 0, 1))).normalized()
    cima = lado.cross(frente)
    M = Matrix((lado, frente, cima)).transposed().to_4x4()
    M.translation = A + frente * vao
    preto = K.liso((0, 0, 0), 1)

    def pronto(o):
        o.matrix_world = M
        o.visible_camera = o.visible_glossy = o.visible_diffuse = False

    def ret(x, z, w, h, r, n=5):
        p = []
        for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
            p += [((x + cx + r * math.cos(math.radians(a0 + 90 * i / n))) * e, 0, (z + cz + r * math.sin(math.radians(a0 + 90 * i / n))) * e) for i in range(n + 1)]
        return p
    if furos:  # cada furo é a moldura de uma coluna da máscara
        fs = sorted(furos)
        lim = [-99] + [(a[0] + a[2] / 2 + b[0] - b[2] / 2) / 2 for a, b in zip(fs, fs[1:])] + [99]
        for (x, z, w, h, r), a, b in zip(fs, lim, lim[1:]):
            a, b = max(a, -D * 1.2), min(b, D * 1.2)
            dentro = ret(x, z, w, h, r)
            N = len(dentro)
            fora = []
            for i in range(N):
                sx, sz = (b if i < N / 4 or i >= N * 3 / 4 else a), (1 if i < N / 2 else -1) * D * 1.2
                fora.append((sx * e, 0, sz * e))
            pronto(K.malha('mascara', dentro + fora, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], preto))
    for x0, z0, x1, z1, g in barras:
        pronto(K.barra((x0 * e, 0, z0 * e), (x1 * e, 0, z1 * e), g * e / 2, preto, None, 6))
    return l
