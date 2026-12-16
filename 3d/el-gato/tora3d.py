"""Avatar do El Gato: boneco de madeira polida, com cara de gente, pela imagem que o usuário mandou (16/12/2026).
Corpo e cara esculpidos por campo de distância (robo3d.esculpir), com juntas, olhos que giram e braços que vão até um ponto (IK).
r = criar('avatar', pos, 1.75, vira=0); maos(r, t, 'reza'); olhar(r, t, x, z); R.pose(r, t, tronco=(x, y, z))."""
import math

import numpy as np
from mathutils import Matrix, Vector

import kit as K
import materiais as T
import robo3d as R
from robo3d import caps, elip, tira, une

BR, AN = .235, .225  # braço e antebraço
OMBRO = (.150, .004, .405)
JUNTAS = {'quadril': (None, (0, 0, .86)), 'tronco': ('quadril', (0, 0, .06)), 'cabeca': ('tronco', (0, 0, .5)), 'queixo': ('cabeca', (0, 0, 0)), 'pescoco': ('tronco', (0, 0, .4))}
for _l, _q in (('e', -1), ('d', 1)):
    JUNTAS.update({'olho_' + _l: ('tronco', (_q * .0515, -.0865, .676)), 'ombro_' + _l: ('tronco', (_q * OMBRO[0], OMBRO[1], OMBRO[2])),
                   'cotovelo_' + _l: ('ombro_' + _l, (0, 0, -BR)), 'mao_' + _l: ('cotovelo_' + _l, (0, 0, -AN)),
                   'coxa_' + _l: ('quadril', (_q * .075, 0, -.03)), 'joelho_' + _l: ('coxa_' + _l, (0, 0, -.35)), 'pe_' + _l: ('joelho_' + _l, (0, 0, -.40))})
MD = {}


def madeira():
    """Madeira clara e polida: veio fino na vertical e verniz."""
    k = ('tora', 'polida')
    if k not in K._mat:
        s = T.Nos('madeira_polida')
        mp = s.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1, 1, .045)
        s.l.new(s.co, mp.inputs['Vector'])
        fino, largo = s.ruido(95, 4, .6, mp.outputs[0], .5), s.ruido(17, 5, .6, mp.outputs[0], .9)
        f = s.soma(s.vezes(fino, .45), s.vezes(largo, .6))
        c = s.cor(s.degrau(f, .36, .70), (.235, .062, .012), (.60, .205, .052))
        K._mat[k] = s.fim(c, s.c('MULTIPLY_ADD', fino, .16, .24), fino, .0012, 0.0, .45)
    return K._mat[k]


def corpo(P):
    X = P.copy()
    X[..., 0] = np.abs(P[..., 0])
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    r = np.interp(z, (-.10, .20, .34, .40, .455, .49, .54, .60, .70, .84), (.127, .125, .121, .110, .091, .088, .096, .105, .107, .112))
    d = np.hypot(x, y * 1.04) - r
    d = -une(-d, (z + .085), .020)      # base reta com a quina macia
    d = -une(-d, (.832 - z), .014)      # topo reto
    d = une(d, elip(X, (.128, .004, .395), (.056, .052, .060)), .045)      # ombro
    # cara
    d = une(d, caps(X, (.012, -.101, .722), (.072, -.083, .728), .0105), .020)     # osso da sobrancelha
    d = tira(d, elip(X, (.0515, -.106, .676), (.0395, .036, .0375)), .010)         # órbita
    d = une(d, caps(P, (0, -.104, .712), (0, -.130, .606), .0115), .016)            # ponte do nariz
    d = une(d, elip(P, (0, -.134, .594), (.0185, .020, .0165)), .012)
    d = une(d, elip(X, (.0165, -.121, .588), (.0105, .0125, .0100)), .008)         # asa do nariz
    d = tira(d, elip(X, (.0085, -.134, .5785), (.0045, .006, .0045)), .002)
    d = une(d, elip(X, (.061, -.079, .594), (.030, .026, .030)), .026)             # bochecha
    d = une(d, elip(P, (0, -.092, .505), (.034, .022, .020)), .026)                 # queixo
    u = np.clip(X[..., 0] / .050, 0, 1)
    zb = .5515 + .0185 * u ** 2                                                     # linha do sorriso
    fundo = -.1075 + .016 * u ** 2
    labio = np.hypot(y - fundo, z - zb - .0065) - .0080 * (1 - .65 * u)
    labio2 = np.hypot(y - fundo - .001, z - zb + .0072) - .0088 * (1 - .75 * u)
    fora = X[..., 0] - .050
    d = une(d, np.maximum(labio, fora), .007)
    d = une(d, np.maximum(labio2, fora + .008), .007)
    d = tira(d, np.maximum(np.hypot(y - fundo + .009, z - zb) - .0042, fora - .003), .003)
    d = tira(d, caps(X, (.027, -.126, .597), (.056, -.107, .557), .0032), .007)    # dobra do riso
    return d


def osso(comp, r0, r1, barriga=0.0, junta=0.0, frente=0.0):
    def f(P):
        z = np.clip(-P[..., 2] / comp, 0, 1)
        r = r0 + (r1 - r0) * z + barriga * np.sin(np.clip((z - .05) / .75, 0, 1) * math.pi) ** 1.3
        eixo = np.zeros_like(P)
        eixo[..., 2] = np.clip(P[..., 2], -comp, 0)
        eixo[..., 1] = -frente * np.sin(z * math.pi)
        d = np.linalg.norm(P - eixo, axis=-1) - r
        if junta:
            d = une(d, elip(P, (0, -.006, 0), (junta, junta * 1.05, junta * .95)), .02)
        return d
    return f


def mao(q):
    """Dedos para -Z, palma para o meio do corpo (-q em X)."""
    def f(P):
        d = elip(P, (0, 0, -.045), (.0155, .034, .050))
        d = une(d, caps(P, (0, 0, 0), (0, 0, -.02), .0235), .02)
        for i, (y, c) in enumerate(((-.0255, .066), (-.0085, .078), (.0085, .074), (.0245, .058))):
            d = une(d, caps(P, (0, y, -.080), (0, y * 1.06, -.088 - c), .0082 - .0004 * i), .006)
        return une(d, caps(P, (-q * .004, -.028, -.030), (-q * .012, -.046, -.088), .0088), .012)
    return f


def pe(P):
    d = caps(P, (0, .012, -.035), (0, -.050, -.055), .030)
    d = une(d, elip(P, (0, .030, -.052), (.028, .032, .026)), .02)
    d = une(d, elip(P, (0, -.105, -.063), (.043, .060, .0175)), .028)
    for i in range(5):
        x = -.036 + i * .0185
        c = .048 - .0065 * i if i else .050
        d = une(d, caps(P, (x, -.140, -.066), (x * 1.12, -.150 - c * .62, -.069), .0135 - .0013 * i), .005)
    return np.maximum(d, -(P[..., 2] + .080))


def moldes():
    if MD:
        return MD
    m = madeira()
    branco, iris, pup = K.liso((.90, .88, .84), .06, 0, 1), K.liso((.10, .030, .010), .12, 0, 1), K.liso((.003, .003, .004), .05, 0, 1)
    sob = T.vivo(K.liso((.085, .026, .008), .5))
    E, B = K.esfera, K.barra

    def por(nome, f):
        antes = set(K.bpy.data.objects)
        f()
        MD[nome] = R.juntar('av_' + nome, [o for o in K.bpy.data.objects if o not in antes])

    def ponto():
        E((0, .02, 0), .003, m, None, 6)

    def tronco():
        R.esculpir('corpo', corpo, (-.215, -.18, -.12), (.215, .15, .86), .0034, m)
        for q in (-1, 1):
            c = (q * .0515, -.0865, .676)
            R.esculpir('palpebra', lambda P, c=c, q=q: np.maximum(np.maximum(elip(P, c, (.0372,) * 3), -elip(P, c, (.0345,) * 3)), (c[2] + (.0265 if q < 0 else .0250)) - P[..., 2] - .25 * (P[..., 1] - c[1]) - .010),
                       (c[0] - .042, c[1] - .042, c[2] - .03), (c[0] + .042, c[1] + .042, c[2] + .042), .0016, m)
            pts = [(q * (.014 + .062 * k / 8), -.1135 + .030 * (k / 8) ** 2, .722 + .0165 * math.sin(k / 8 * math.pi * .78 + .25)) for k in range(9)]
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                B(a, b, .0046 * (1 - .07 * k), sob, None, 10)
                E(a, .0046 * (1 - .07 * k), sob, None, 10)

    def olho():
        E((0, 0, 0), .0338, branco, None, 36)
        for r, y, mat, a in ((.0185, -.0278, iris, .42), (.0105, -.0332, pup, .26)):
            o = E((0, y, 0), r, mat, None, 28)
            o.scale.y = a
        E((-.0065, -.0358, .0070), .0030, K.brilho((1, 1, 1), 1.6), None, 10)
    for n in ('cabeca', 'queixo', 'pescoco', 'quadril'):
        por(n, ponto)
    por('tronco', tronco)
    for l, q in (('e', -1), ('d', 1)):
        por('olho_' + l, olho)
        por('ombro_' + l, lambda: R.esculpir('braco', osso(BR, .040, .027, .009, .046), (-.075, -.075, -BR - .05), (.075, .075, .07), .0040, m))
        por('cotovelo_' + l, lambda: R.esculpir('antebraco', osso(AN, .029, .020, .006, .032), (-.055, -.055, -AN - .04), (.055, .055, .05), .0036, m))
        por('mao_' + l, lambda q=q: R.esculpir('mao', mao(q), (-.045, -.075, -.19), (.045, .055, .035), .0024, m))
        por('coxa_' + l, lambda: R.esculpir('coxa', osso(.35, .040, .030, .004, .0), (-.06, -.06, -.41), (.06, .06, .06), .0042, m))
        por('joelho_' + l, lambda: R.esculpir('canela', osso(.40, .031, .025, .006, .043), (-.065, -.07, -.44), (.065, .065, .06), .0042, m))
        por('pe_' + l, lambda: R.esculpir('pe', pe, (-.075, -.23, -.10), (.075, .085, .02), .0030, m))
    return MD


def criar(nome, pos, altura=1.75, pai=None, vira=0, aparece=None):
    r = R.criar(nome, pos, altura * 1.85 / 1.75, pai, vira, None, 0, moldes(), JUNTAS)
    r['cabeca'].scale = (1, 1, 1)
    for l, q in (('e', -1), ('d', 1)):
        for j in ('ombro_', 'cotovelo_', 'mao_'):
            r[j + l].rotation_mode = 'QUATERNION'
        R.pose(r, -9, **{'coxa_' + l: (0, -q * 12, 0), 'joelho_' + l: (3, q * 5, 0), 'pe_' + l: (-2, q * 7, q * 16)})
    r['quadril'].location.z = .853
    maos(r, -9, 'reza')
    if aparece:
        K.mostrar(r['raiz'], aparece)
    return r


POSES = {  # mão (x para fora, y para trás, z no espaço do tronco), dedos (direção), palma (normal, para o meio), cotovelo (para onde cai)
    'reza': ((.0165, -.150, .330), (0, -.10, 1), (-1, 0, 0), (1, .25, -.55)),
    'abre': ((.185, -.215, .330), (.25, -.35, .9), (-1, -.25, 0), (1, .2, -.5)),
    'larga': ((.420, -.120, .420), (.75, -.25, .62), (-.6, -.7, 0), (.5, .3, -1)),
    'solto': ((.215, -.020, -.040), (.08, -.1, -1), (-1, 0, 0), (1, .6, 0)),
    'reza_baixo': ((.0165, -.175, .285), (0, -.30, .95), (-1, 0, 0), (1, .2, -.5)),
}


def maos(r, t, pose, dx=0.0, dy=0.0, dz=0.0, so=None, esfrega=0.0):
    """Leva as mãos até a pose no segundo t. esfrega: uma mão sobe e a outra desce (esfregando)."""
    for l, q in (('e', -1), ('d', 1)):
        if so and l != so:
            continue
        (mx, my, mz), dedos, palma, cai = POSES[pose]
        S = Vector((q * OMBRO[0], OMBRO[1], OMBRO[2]))
        H = Vector((q * (mx + dx), my + dy, mz + dz + q * esfrega))
        v = H - S
        D = min(v.length, BR + AN - .002)
        a = (BR ** 2 - AN ** 2 + D ** 2) / (2 * D)
        h = math.sqrt(max(0, BR ** 2 - a ** 2))
        u = v.normalized()
        p = Vector((q * cai[0], cai[1], cai[2]))
        p = (p - u * p.dot(u)).normalized()
        C = S + u * a + p * h

        def base(dirz, ref):
            z = -dirz.normalized()
            x = (ref - z * ref.dot(z)).normalized()
            return Matrix((x, z.cross(x), z)).transposed()
        plano = u.cross(p).normalized()
        Ru, Rf = base(C - S, plano * -q), base(H - C, plano * -q)
        Rh = base(Vector((q * dedos[0], dedos[1], dedos[2])), Vector((-q * palma[0] * q * q, 0, 0)) if pose.startswith('reza') else Vector((-q * palma[0], palma[1], palma[2])))
        if pose.startswith('reza'):  # palma encosta na outra: o X da mão aponta para fora
            Rh = base(Vector((0, dedos[1], dedos[2])), Vector((1, 0, 0)))
        for j, m in (('ombro_', Ru), ('cotovelo_', Ru.inverted() @ Rf), ('mao_', Rf.inverted() @ Rh)):
            o = r[j + l]
            o.rotation_quaternion = m.to_quaternion().make_compatible(o.rotation_quaternion) if hasattr(Matrix().to_quaternion(), 'make_compatible') and False else m.to_quaternion()
            antes = o.get('qa')
            if antes and sum(x * y for x, y in zip(antes, o.rotation_quaternion)) < 0:
                o.rotation_quaternion.negate()
            o['qa'] = list(o.rotation_quaternion)
            o.keyframe_insert('rotation_quaternion', frame=K.q(t))


def olhar(r, t, x=0.0, z=0.0, torto=0.0):
    """Graus: x para a direita dele, z para cima. torto = quanto cada olho foge para um lado."""
    for l, q in (('e', -1), ('d', 1)):
        R.pose(r, t, **{'olho_' + l: (-z, 0, x + q * torto)})
