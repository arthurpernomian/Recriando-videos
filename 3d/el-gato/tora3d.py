"""Tora viva com taco (o avatar do El Gato): desenho nosso, no clima do meme do boneco de madeira que bate à noite.
Usa as mesmas juntas e animações do robo3d: r = tora3d.criar('avatar', pos, 1.75, vira=0); R.vivo(r, t0, t1); R.pose(r, t, ombro_d=(...))."""
import math

import numpy as np

import kit as K
import materiais as T
import robo3d as R

JUNTAS = dict(R.JUNTAS)
for _l, _q in (('e', -1), ('d', 1)):
    JUNTAS['ombro_' + _l] = ('tronco', (_q * .262, -.01, .13))
    JUNTAS['coxa_' + _l] = ('quadril', (_q * .12, 0, -.05))
MD = {}


def madeira(cor, escura, nome='madeira', casca=0.0):
    k = ('tora', nome)
    if k not in K._mat:
        s = T.Nos(nome)
        mp = s.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1, 1, .085)
        s.l.new(s.co, mp.inputs['Vector'])
        veio = s.ruido(26, 6, .62, mp.outputs[0], 1.1)
        largo = s.ruido(7, 4, .6, mp.outputs[0], .6)
        racha = s.degrau(s.modulo(s.sub(s.ruido(13, 3, .5, mp.outputs[0], .9), .5)), .0, .035)
        f = s.soma(s.vezes(veio, .6), s.vezes(largo, .5))
        c = s.cor(s.degrau(f, .36, .72), escura, cor)
        c = s.cor(racha, tuple(q * .35 for q in escura), c)
        alt = s.soma(s.vezes(veio, .5 + casca), s.vezes(racha, .8))
        K._mat[k] = s.fim(c, s.c('MULTIPLY_ADD', veio, .35, .34), alt, .012 + .012 * casca)
    return K._mat[k]


def corpo(P):
    """Tora de pé, um pouco torta, com cara esculpida. Origem na junta do tronco (z = 1,06 m do chão)."""
    P = P.copy()
    z = P[..., 2]
    P[..., 0] -= .022 * np.sin(z * 3.1 + .6)  # leve curva
    x, y = P[..., 0], P[..., 1]
    a = np.arctan2(y, x)
    r = .232 + .018 * np.cos((z - .5) * 3.2) + .006 * np.sin(a * 9 + z * 5) + .004 * np.sin(a * 17 - z * 8)
    lado = np.hypot(x, y * 1.06) - r
    topo = z - (.865 + .035 * np.sin(a * 4 + 1) + .02 * np.sin(a * 11))
    base = -.285 - z
    d = np.maximum(np.maximum(lado, topo), base)
    d = R.une(d, R.elip(P, (0, 0, -.235), (.215, .20, .10)), .05)
    X = P.copy()
    X[..., 0] = np.abs(x)
    d = R.une(d, R.caps(X, (.035, -.232, .700), (.165, -.205, .738), .030), .022)  # sobrancelha de casca
    d = R.tira(d, R.elip(X, (.088, -.262, .585), (.083, .075, .083)), .012)       # buraco do olho
    d = R.une(d, R.elip(P, (0, -.262, .485), (.036, .060, .058)), .020)             # nariz
    d = R.une(d, R.elip(X, (.130, -.205, .420), (.050, .045, .042)), .028)          # bochecha
    u = np.clip(x / .125, -1, 1)
    boca = R.elip(np.stack([x, y, z - .030 * u ** 2], -1), (0, -.270, .345), (.125, .085, .036))
    d = R.tira(d, boca, .008)
    d = R.une(d, R.elip(P, (0, -.212, .262), (.075, .040, .032)), .03)              # queixo
    return d


def moldes():
    if MD:
        return MD
    clara, escura = madeira((.50, .285, .135), (.215, .105, .045)), madeira((.20, .105, .055), (.075, .038, .020), 'casca', 1.0)
    miolo, taco_m = T.vivo(K.liso((.62, .42, .22), .6)), T.vivo(K.liso((.36, .135, .045), .28, 0, .35))
    branco, iris, pup = K.liso((.93, .91, .86), .12, 0, .6), K.liso((.20, .085, .02), .2, 0, .5), K.liso((.004, .004, .005), .08, 0, .8)
    preto, fita = K.liso((.015, .008, .006), .8), T.vivo(K.liso((.42, .05, .04), .7))
    B, E, C, Ro = K.barra, K.esfera, K.caixa, K.rosca

    def por(nome, f):
        antes = set(K.bpy.data.objects)
        f()
        MD[nome] = R.juntar('tora_' + nome, [o for o in K.bpy.data.objects if o not in antes])

    def ponto():
        E((0, .05, 0), .004, preto, None, 6)

    def tronco():
        R.esculpir('tora', corpo, (-.36, -.40, -.36), (.36, .34, .96), .0062, clara)
        for q in (-1, 1):  # olhos grandes, um levemente mais aberto
            E((q * .088, -.205, .585), .074, branco, None, 32)
            o = E((q * .086, -.262, .583), .036, iris, None, 24)
            o.scale.y = .55
            o = E((q * .085, -.279, .583), .020, pup, None, 20)
            o.scale.y = .5
            E((q * .085 - .011, -.288, .596), .0055, K.brilho((1, 1, 1), 1.2), None, 10)
            p = R.esculpir('palpebra', lambda P, q=q: np.maximum(R.elip(P, (q * .088, -.203, .585), (.083, .083, .083)), (.585 + (.040 if q < 0 else .030)) - P[..., 2] - .10 * (P[..., 1] + .20)), (q * .088 - .1, -.32, .56), (q * .088 + .1, -.10, .69), .0045, clara)
            p.name = 'palpebra'
        C('fundo_boca', (-.105, -.185, .315), (.105, -.170, .385), preto)
        for i in range(6):  # dentes tortos de lasca
            x = -.075 + i * .030
            C('dente', (x - .012, -.212, .352 + .004 * (i % 2)), (x + .012, -.196, .376 + .012 * (x / .08) ** 2), miolo, None, .004)
        for k in range(7):  # anéis de crescimento no topo
            Ro((.005, .0, .842 + .004 * (k % 2)), .030 + k * .028, .0055, escura if k % 2 else miolo)
        for k in range(26):  # placas de casca nas costas e nos lados
            a = math.radians(-18 + (k * 137.5) % 216)
            z = -.20 + (k * .0413) % 1.0
            r = .238
            o = C('casca', (-.045, -.012, -.085), (.045, .016, .085), escura, None, .010)
            o.location = (r * math.cos(a), r * math.sin(a), z)
            o.rotation_euler = (0, math.radians((k * 53) % 17 - 8), a - math.pi / 2)
        B((.10, .06, .80), (.17, .08, 1.02), .014, escura, None, 8)  # galhinho com folhas
        B((.15, .075, .95), (.23, .05, 1.03), .008, escura, None, 8)
        fo = T.vivo(K.liso((.16, .34, .06), .5))
        for p, g in (((.185, .085, 1.06), 25), ((.255, .045, 1.055), -35), ((.13, .09, 1.03), 70)):
            o = E((0, 0, 0), 1, fo, None, 14)
            o.location, o.scale, o.rotation_euler = p, (.045, .008, .024), (.3, math.radians(g), .4)

    def galho(comp, r, junta):
        def f():
            E((0, 0, 0), r * 1.35, clara, None, 20)
            B((0, 0, 0), (0, 0, -comp), r, clara, None, 18)
            for z in (.35, .72):
                Ro((0, 0, -comp * z), r * 1.02, r * .13, escura)
            if junta:
                o = E((r * .7, -r * .4, -comp * .55), r * .42, escura, None, 12)
                o.scale.z = 1.5
        return f

    def mao(q, com_taco):
        def f():
            E((0, 0, -.02), .036, clara, None, 18)
            C('palma', (-.026, -.040, -.085), (.026, .040, -.02), clara, None, .014)
            for k in range(4):
                y = -.032 + k * .021
                B((0, y, -.08), (-q * .030, y, -.112), .0115, clara, None, 10)
                B((-q * .030, y, -.112), (-q * .052, y, -.085), .0105, clara, None, 10)
            B((-q * .01, -.040, -.04), (-q * .045, -.050, -.065), .012, clara, None, 10)
            if com_taco:  # segurado na mão, apontando para a frente do braço (fica em pé quando o antebraço sobe)
                eixo = [(-q * .036, y, -.078) for y in (.16, -.10, -.34, -.66, -.80, -.83)]
                for (a, b, r0) in zip(eixo, eixo[1:], (.018, .021, .034, .052, .046)):
                    B(a, b, r0, taco_m, None, 22)
                for p, r0 in zip(eixo[1:], (.0205, .030, .046, .0515, .028)):
                    E(p, r0, taco_m, None, 20)
                E(eixo[0], .027, taco_m, None, 18)
                for k in range(9):
                    Ro((-q * .036, .13 - k * .022, -.078), .0185, .0045, fita, None, (math.radians(90), 0, 0))
        return f

    def pe(q):
        def f():
            E((0, 0, 0), .038, clara, None, 18)
            C('pe', (-.045, -.13, -.11), (.045, .06, -.045), clara, None, .026)
            for k in range(4):
                E((-.033 + k * .022, -.135, -.092), .0165, clara, None, 12)
        return f
    for n in ('cabeca', 'queixo', 'pescoco', 'quadril'):
        por(n, ponto)
    por('tronco', tronco)
    for l, q in (('e', -1), ('d', 1)):
        por('ombro_' + l, galho(.31, .030, True))
        por('cotovelo_' + l, galho(.285, .027, False))
        por('mao_' + l, mao(q, q > 0))
        por('coxa_' + l, galho(.43, .042, True))
        por('joelho_' + l, galho(.43, .037, False))
        por('pe_' + l, pe(q))
    return MD


def criar(nome, pos, altura=1.75, pai=None, vira=0, aparece=None):
    r = R.criar(nome, pos, altura * 1.85 / 1.95, pai, vira, None, 0, moldes(), JUNTAS)
    R.pose(r, -9, ombro_d=(-18, 0, 10), cotovelo_d=(-98, 0, 0), ombro_e=(6, 0, -14), cotovelo_e=(-22, 0, 0))
    if aparece:
        K.mostrar(r['raiz'], aparece)
    return r
