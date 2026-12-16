"""Objetos 3D do cachorro-quente: comida, borracha que estica, trailer, berço, cama."""
import json
import math
import os
import random

import kit as K
import materiais as T
from kit import barra, brilho, caixa, esfera, mover

M155 = 1.55 / 1300  # metros por unidade do boneco de 1,55 m


def liso(*a, **k):
    return T.vivo(K.liso(*a, **k))


def torno(perfil, mat, pai=None, lados=24, eixo='x'):
    """Gira o perfil [(posição, raio)] em volta de um eixo: salsicha, pão, borracha."""
    v, f = [], []
    for x, r in perfil:
        for j in range(lados):
            a = 2 * math.pi * j / lados
            p = (x, r * math.cos(a), r * math.sin(a))
            v.append(p if eixo == 'x' else (p[1], p[2], p[0]))
    for i in range(len(perfil) - 1):
        for j in range(lados):
            k = (j + 1) % lados
            f.append((i * lados + j, i * lados + k, (i + 1) * lados + k, (i + 1) * lados + j))
    return K.malha('torno', v, f, mat, pai, True)


def capsula(L, r, mat, pai=None, curva=0.0):
    n = 14
    p = [(-L / 2 + r - r * math.cos(math.pi / 2 * i / n), max(1e-4, r * math.sin(math.pi / 2 * i / n))) for i in range(n + 1)]
    p += [(-L / 2 + r + (L - 2 * r) * i / 12, r) for i in range(1, 12)]
    p += [(L / 2 - r + r * math.sin(math.pi / 2 * i / n), max(1e-4, r * math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
    o = torno(p, mat, pai)
    if curva:
        for w in o.data.vertices:
            w.co.z += curva * (2 * w.co.x / L) ** 2
    return o


def massa(cor, queimado, nome):
    """Casca assada: mancha dourada, brilho de manteiga e poros."""
    k = ('massa', nome)
    if k not in K._mat:
        s = T.Nos(nome)
        n = s.ruido(9, 5, .6)
        c = s.cor(s.degrau(n, .35, .68), cor, queimado)
        K._mat[k] = s.fim(c, s.soma(.34, s.vezes(s.ruido(30, 3), .2)), s.ruido(60, 3), .003, 0, .35)
    return K._mat[k]


def cachorro_quente(pai=None, e=1.0):
    r = K.vazio('cachorro_quente', pai=pai)
    r.scale = (e,) * 3
    pao = massa((.86, .52, .20), (.50, .20, .05), 'pao')
    miolo = liso((.95, .84, .62), .8)
    for s in (-1, 1):
        a = capsula(.34, .047, pao, r, .010)
        a.location, a.rotation_euler = (0, s * .036, -.004), (math.radians(s * 14), 0, 0)
    b = capsula(.32, .036, miolo, r)
    b.location = (0, 0, -.006)
    capsula(.40, .027, massa((.62, .13, .05), (.36, .05, .02), 'salsicha'), r, .022).location = (0, 0, .034)
    for cor, f, z in (((.96, .70, .03), 0, .060), ((.75, .03, .015), math.pi, .0585)):  # mostarda e ketchup em zigue-zague
        m = K.liso(cor, .16, 0, .8)
        pts = [(-.165 + .33 * i / 40, .019 * math.sin(i * 1.15 + f), z + .022 * ((-.165 + .33 * i / 40) / .2) ** 2) for i in range(41)]
        for p, q in zip(pts, pts[1:]):
            barra(p, q, .0062, m, r, 8)
            esfera(q, .0062, m, r, 8)
    g = random.Random(2)
    for i in range(34):  # vinagrete e batata palha
        x, y = g.uniform(-.15, .15), g.choice((-1, 1)) * g.uniform(.020, .040)
        if i % 3:
            o = caixa('batata', (-.014, -.0022, -.0022), (.014, .0022, .0022), K.liso((.95, .74, .25), .5), r)
            o.location, o.rotation_euler = (x, y, .044 + g.uniform(0, .012)), (g.uniform(-.6, .6), g.uniform(-.6, .6), g.uniform(0, 3))
        else:
            caixa('tomate', (x - .004, y - .004, .042), (x + .004, y + .004, .050), K.liso(g.choice(((.8, .06, .04), (.2, .5, .08))), .3), r, .001)
    papel = T.vivo(K.liso((.93, .92, .88), .8))
    v, f = [], []
    for i in range(13):  # guardanapo por baixo
        for j in range(9):
            a = math.pi * (1.08 + .84 * j / 8)
            v.append((-.11 + .22 * i / 12, .094 * math.cos(a), .080 * math.sin(a) + .012 + .004 * math.sin(i * 2.1 + j)))
    for i in range(12):
        for j in range(8):
            f.append((i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j))
    K.malha('guardanapo', v, f, papel, r, True)
    return r


def pastel(pai=None, e=1.0):
    r = K.vazio('pastel', pai=pai)
    r.scale = (e,) * 3
    m = massa((.93, .62, .22), (.62, .30, .07), 'pastel')
    N, Q = 36, 9
    for lado in (-1, 1):
        v, f = [], []
        for i in range(N + 1):
            a = math.pi * i / N
            for j in range(Q + 1):
                u = j / Q
                x, z = .19 * math.cos(a) * u, -.15 * math.sin(a) * u
                alto = .036 * max(0, 1 - u ** 4) * math.sin(a) ** .5 * (1 + .25 * math.sin(7 * x * 10) * math.cos(z * 60))
                v.append((x, lado * (alto + .004), z))
        for i in range(N):
            for j in range(Q):
                f.append((i * (Q + 1) + j, i * (Q + 1) + j + 1, (i + 1) * (Q + 1) + j + 1, (i + 1) * (Q + 1) + j))
        K.malha('massa', v, f, m, r, True)
    for i in range(30):  # borda apertada com o garfo
        a = math.pi * i / 29
        o = capsula(.030, .0075, m, r)
        o.location, o.rotation_euler = (.197 * math.cos(a), 0, -.157 * math.sin(a)), (0, a, 0)
    return r


def espatula(pai=None, e=1.0):
    r = K.vazio('espatula', pai=pai)
    r.scale = (e,) * 3
    aco, mad = T.vivo(K.liso((.78, .79, .80), .18, 1.0)), liso((.34, .14, .05), .4, 0, .5)
    capsula(.15, .015, mad, r).location = (-.03, 0, 0)
    barra((.03, 0, 0), (.15, 0, .008), .0055, aco, r)
    for k in range(5):
        caixa('lamina', (.15, -.052 + k * .0235, .004), (.26, -.052 + k * .0235 + .0135, .009), aco, r)
    for x in (.145, .252):
        caixa('lamina', (x, -.052, .004), (x + .016, .0555, .009), aco, r, .002)
    for x in (-.07, 0):
        barra((x, -.016, 0), (x, .016, 0), .004, K.liso((.8, .6, .25), .3, 1), r)
    return r


def pontos(ator):
    return json.load(open(os.path.join(K.REC, 'atuacao', ator + '.json')))


def mundo_(x, y, m, frente):
    return (x * m, -frente, (1300 - y) * m)


def giro_de(boneco):
    return next(c for c in boneco.children if c.name.endswith('_giro'))


def prende(o, boneco, ator, qual, m, frente=.10, dx=0, dy=0, trechos=((-1, 99),), gira=None):
    """Cola o objeto na mão ('e', 'd'), entre as duas ('2') ou na boca ('b'), quadro a quadro."""
    o.parent = giro_de(boneco)
    i = dict(e=0, d=2, b=4)
    for q, p in pontos(ator).items():
        t = (int(q) - 1) / K.QPS
        if not any(a <= t <= b for a, b in trechos):
            continue
        x, y = ((p[0] + p[2]) / 2, (p[1] + p[3]) / 2) if qual == '2' else p[i[qual]:i[qual] + 2]
        o.location = mundo_(x + dx, y + dy, m, frente)
        o.keyframe_insert('location', frame=int(q))
        if gira:
            o.rotation_euler = gira(t)
            o.keyframe_insert('rotation_euler', frame=int(q))


def borracha(boneco, ator, m, trechos, frente=.135, e=1.35, fim_dx=-60, fim_dy=-30, solta=None):
    """A argola de borracha rosa: um elástico da boca até a comida na mão direita; fica fina quando estica. solta = segundo em que volta de uma vez."""
    g = giro_de(boneco)
    rosa = K.liso((.95, .20, .42), .12, 0, 1.0, .88)
    perfil = [(u / 24, .020 * (.50 + .95 * abs(2 * u / 24 - 1) ** 2.2)) for u in range(25)]
    t_ = torno(perfil, rosa, g, 20)
    anel = K.rosca((0, 0, 0), .040, .0095, rosa, g)
    for q, p in pontos(ator).items():
        t = (int(q) - 1) / K.QPS
        if not any(a - .05 <= t <= b + .05 for a, b in trechos):
            continue
        bx, by, _ = p[4], p[5], 0
        dx, dy = p[2] + fim_dx, p[3] + fim_dy
        if solta and t >= solta:  # volta feito elástico e fica balançando na boca
            k = math.exp(-(t - solta) * 11) * math.cos((t - solta) * 42)
            dx, dy = bx + 46 + (dx - bx) * k * .5, by + 52 + (dy - by) * k * .3
        a, b = mundo_(bx, by, m, frente), mundo_(dx, dy, m, frente)
        L = math.hypot(b[0] - a[0], b[2] - a[2]) + 1e-4
        ang = -math.atan2(b[2] - a[2], b[0] - a[0])
        fino = min(1.25, max(.50, .42 / math.sqrt(L))) * e
        t_.location, t_.rotation_euler, t_.scale = a, (0, ang, 0), (L, fino, fino)
        anel.location, anel.rotation_euler, anel.scale = b, (math.radians(70), ang, 0), (e * min(1.2, fino + .35),) * 3
        for o in (t_, anel):
            for pr in ('location', 'rotation_euler', 'scale'):
                o.keyframe_insert(pr, frame=int(q))
    for o in (t_, anel):
        K.mostrar(o, list(trechos))


def colcha(x0, x1, y0, y1, z, cor, alto=.07, gomo=.26, aba=.16):
    """Colcha com gomos e dobras que cai dos dois lados."""
    N, Q = 90, 70
    v, f = [], []
    for i in range(N + 1):
        for j in range(Q + 1):
            u, w = i / N, j / Q
            x, y = x0 - aba + (x1 - x0 + 2 * aba) * u, y0 - aba + (y1 - y0 + aba) * w
            fx, fy = max(0, x0 - x, x - x1), max(0, y0 - y)
            g = abs(math.sin(math.pi * x / gomo)) ** .45 * abs(math.sin(math.pi * y / gomo)) ** .45
            cai = 2.6 * max(fx, fy)
            v.append((x - (fx > 0) * (x - (x0 if x < x0 else x1)) * .72, y - (fy > 0) * (y - y0) * .72, z + alto * g * (1 if not cai else .5) + .02 * math.sin(x * 6 + y * 4) - cai))
    for i in range(N):
        for j in range(Q):
            f.append((i * (Q + 1) + j, (i + 1) * (Q + 1) + j, (i + 1) * (Q + 1) + j + 1, i * (Q + 1) + j + 1))
    return K.malha('colcha', v, f, T.tecido(cor), None, True)


def frasco(x, y, z, cor, pai=None):
    m = K.liso(cor, .22, 0, .6)
    torno([(0, .001), (0, .032), (.11, .034), (.135, .022), (.15, .012), (.185, .004), (.186, .0001)], m, pai, 18, 'z').location = (x, y, z)


def berco(x, y, cor):
    """Berço de maternidade: caixa transparente, pés de metal, colchão com gomos."""
    aco, vid = T.vivo(K.liso((.80, .82, .85), .2, 1)), K.liso((.75, .90, 1), .05, 0, .5, .16)
    r = K.vazio('berco', (x, y, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            barra((sx * .33, sy * .21, .06), (sx * .33, sy * .21, .66), .014, aco, r)
            esfera((sx * .33, sy * .21, .045), .042, liso((.05, .05, .06), .4), r, 14)
        barra((sx * .33, -.21, .20), (sx * .33, .21, .20), .010, aco, r)
    caixa('base', (-.36, -.24, .62), (.36, .24, .67), liso((.90, .92, .94), .4), r, .02)
    for a, b in (((-.36, -.25, .67), (.36, -.24, .90)), ((-.36, .24, .67), (.36, .25, .98)), ((-.37, -.25, .67), (-.36, .25, .94)), ((.36, -.25, .67), (.37, .25, .94))):
        o = caixa('acrilico', a, b, vid, r)
        o.visible_shadow = False
    barra((-.37, -.245, .905), (.37, -.245, .905), .009, aco, r)
    colcha(-.31, .31, -.20, .20, .70, cor, .035, .16, 0).parent = r
    return r
