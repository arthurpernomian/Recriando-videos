"""Os 3 lugares do cachorro-quente: barraca na esquina (noite), maternidade e a casa do Beto. Metros; segundos da voz final."""
import importlib.util
import math
import os
import random

import kit as K
import materiais as T
import mundo
from kit import barra, brilho, caixa, esfera, modelo, mostrar, mover, placa, textura
from objetos import M155, berco, borracha, cachorro_quente, capsula, colcha, espatula, frasco, giro_de, liso, pastel, prende, torno

# casas, postes e árvores da cidade que já temos
_s = importlib.util.spec_from_file_location('cidade_base', os.path.join(os.path.dirname(os.path.abspath(K.__file__)), 'lugares.py'))
base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(base)

F = .12
G = math.radians
D = 50.2
K.RECUO = 300


def saltos(o, ts, prop='location'):
    for t in ts:
        K.saltar(o, t, prop)


# ====================================================================== A BARRACA
BX, BY = -.95, 4.45   # o Beto, na calçada
LX, MX, GY = .22, 1.42, 6.75  # Lucas e Marcão, dentro do trailer


def trailer():
    verm, creme = T.placas((.62, .05, .04), 1.1, .95, 'y', .30, .25), T.placas((.86, .78, .60), 1.1, .95, 'y', .34, .15)
    inox = T.placas((.55, .57, .6), .9, .9, 'y', .22, .9, False)
    inoxz = T.placas((.60, .62, .64), .9, .9, 'z', .18, .95, False)
    X0, X1, Y0, Y1, Z0, Z1 = -1.15, 2.75, 5.95, 8.0, F + .30, 3.02
    for a, b, m in (((X0, Y0, Z0), (X1, Y0 + .06, 1.16), verm), ((X0, Y0, 2.46), (X1, Y0 + .06, Z1), creme), ((X0, Y0, 1.16), (-.62, Y0 + .06, 2.46), creme), ((2.22, Y0, 1.16), (X1, Y0 + .06, 2.46), creme)):
        caixa('trailer', a, b, m, None, .015)
    for a, b in (((X0, Y0, Z0), (X0 + .06, Y1, Z1)), ((X1 - .06, Y0, Z0), (X1, Y1, Z1))):
        caixa('trailer', a, b, T.placas((.62, .05, .04), 1.1, .95, 'x', .3, .25))
    caixa('fundo', (X0, Y1 - .06, Z0), (X1, Y1, Z1), inox)
    caixa('piso', (X0, Y0, Z0 - .05), (X1, Y1, Z0), inoxz)
    caixa('teto', (X0 - .05, Y0 - .05, Z1), (X1 + .05, Y1 + .05, Z1 + .07), creme, None, .03)
    cromo = T.vivo(K.liso((.80, .81, .83), .15, 1))
    for z in (1.13, 2.46):
        barra((-.70, Y0 - .01, z), (2.30, Y0 - .01, z), .028, cromo)
    for x in (-.64, 2.24):
        barra((x, Y0 - .01, 1.13), (x, Y0 - .01, 2.46), .028, cromo)
    caixa('balcao', (-.78, 5.48, 1.10), (2.38, 6.2, 1.16), inoxz, None, .018)
    for x in (-.6, .8, 2.2):
        barra((x, 5.54, 1.10), (x, 5.95, .72), .018, cromo)
    for k in range(13):  # toldo listrado
        x = -.86 + k * .25
        m = T.tecido((.72, .035, .03) if k % 2 else (.90, .87, .80), .7)
        v = [(x, 5.98, 2.80), (x + .25, 5.98, 2.80), (x, 5.10, 2.50), (x + .25, 5.10, 2.50)]
        n = 8
        aba = [(x + .25 * i / n, 5.09, 2.50 - .13 * math.sin(math.pi * i / n) ** .6 - .02) for i in range(n + 1)]
        K.malha('toldo', v, [(0, 1, 3, 2)], m)
        K.malha('toldo', [(x, 5.10, 2.50), (x + .25, 5.10, 2.50)] + aba[::-1], [tuple(range(n + 3))], m)
    for k in range(9):  # lâmpadas na beirada do toldo
        x = -.80 + k * .385
        esfera((x, 5.16, 2.40), .038, brilho((1, .74, .38), 9), None, 12)
        barra((x, 5.16, 2.43), (x, 5.16, 2.47), .016, liso((.05, .05, .05), .4))
    for x in (-.2, .95, 2.0):
        K.lampada('POINT', (x, 5.1, 2.30), 26, (1, .70, .38), tam=.05, sombra=False, alcance=5, nome='lampada_toldo')
    # lá dentro: chapa com salsichas, prateleiras, panelas
    caixa('chapa', (-.45, 5.62, 1.16), (-.02, 6.1, 1.21), T.vivo(K.liso((.04, .04, .045), .28, .7)), None, .01)
    for k in range(5):
        o = capsula(.30, .024, liso((.55, .12, .05), .25, 0, .5))
        mover(o, [(0, (-.24, 5.69 + k * .083, 1.235))])
        mover(o, [(t, (math.radians(t * 26 + k * 40), 0, 0)) for t in (0, 25, 43, 51)], 'rotation_euler', True)
    for i, c in enumerate(((.82, .04, .03), (.95, .70, .05), (.94, .91, .80))):
        frasco(.50 + i * .10, 5.66, 1.16, c)
        frasco(1.92 + i * .10, 5.70, 1.16, c)
    caixa('porta_guardanapo', (.95, 5.60, 1.16), (1.12, 5.74, 1.30), cromo, None, .01)
    caixa('guardanapo', (.965, 5.615, 1.29), (1.105, 5.725, 1.335), liso((.93, .92, .88), .9))
    for z in (1.75, 2.15):
        caixa('prateleira', (-.9, 7.55, z), (2.5, 7.92, z + .03), inoxz)
        r = random.Random(int(z * 9))
        for k in range(15):
            x = -.80 + k * .225
            c = r.choice(((.8, .05, .04), (.95, .7, .08), (.92, .88, .75), (.15, .4, .1), (.5, .25, .1)))
            h = r.uniform(.13, .26)
            barra((x, 7.72, z + .03), (x, 7.72, z + .03 + h), .062, liso(c, .3, 0, .4), None, 20)
            barra((x, 7.72, z + .03 + h), (x, 7.72, z + .055 + h), .064, cromo, None, 20)
    for k, x in enumerate((-.55, .85, 2.05)):
        barra((x, 7.3, 2.9), (x, 7.3, 2.62), .006, cromo)
        torno([(0, .02), (.02, .05), (.12, .14)], liso((.7, .05, .04), .3, .3), None, 24, 'z').location = (x, 7.3, 2.50)
        esfera((x, 7.3, 2.53), .05, brilho((1, .80, .50), 10))
    K.lampada('AREA', (.8, 6.0, 2.42), 46, (1, .80, .56), (.8, 7.0, 1.6), 1.7, alcance=5, nome='luz_de_dentro')
    K.lampada('POINT', (.85, 7.3, 2.40), 42, (1, .76, .46), tam=.1, alcance=4.5)
    # letreiro: cachorro-quente gigante no teto, com lâmpadas em volta
    h = cachorro_quente(None, 4.6)
    h.location, h.rotation_euler = (.80, 6.15, 3.55), (G(60), 0, 0)
    mover(h, [(t, (G(60), G(4 if i % 2 else -4), 0)) for i, t in enumerate((0, 8, 16, 24, 43, 51))], 'rotation_euler')
    for s in (-.5, .5):
        barra((.8 + s, 6.2, 3.05), (.8 + s, 6.2, 3.5), .03, cromo)
    lig = [brilho((1, .78, .32), 8, True) for _ in range(2)]
    for i, m in enumerate(lig):
        K.forca(m, [(k * .4, 12 if (k + i) % 2 else 1.5) for k in range(0, 128)])
    for k in range(30):
        u = 2 * math.pi * k / 30
        esfera((.80 + 1.16 * math.cos(u), 6.0, 3.58 + .46 * math.sin(u)), .04, lig[k % 2], None, 10)
    K.lampada('SPOT', (.80, 4.4, 2.75), 170, (1, .82, .55), (.80, 6.15, 3.6), .1, 75, sombra=False, alcance=5, nome='luz_do_letreiro')
    for x in (-.55, 2.15):  # rodas e para-lama
        barra((x, 5.93, F + .24), (x, 6.14, F + .24), .25, liso((.025, .025, .028), .8), None, 32)
        barra((x, 5.91, F + .24), (x, 6.0, F + .24), .13, cromo, None, 24)


def barraca():
    K.ceu_de_noite((.09, .12, .28), (.010, .016, .06), (.12, .14, .22), nuvens=.8)
    K.lampada('SUN', (0, 0, 30), .75, (.55, .68, 1), (12, 16, 0), .02, nome='lua')
    asf, calc, grama = textura('asphalt_02', 4, (.62, .66, .80), .28), textura('concrete_pavement', 2.5), textura('leafy_grass', 3, (.55, .72, .5))
    mundo.bairro(base.casa, textura('asphalt_02', 4, (.75, .78, .9), .7), calc, grama)
    caixa('rua', (mundo.X0, -3.5, -.1), (94, 3.5, 0), asf)
    for i in range(40):
        caixa('faixa', (-80 + i * 4, -.07, 0), (-78 + i * 4, .07, .006), liso((.8, .78, .7), .8))
    caixa('lote', (-4.2, 5.3, -.05), (5.6, 10.4, F + .006), calc)
    for i, x in enumerate(range(-70, 71, 14)):
        if x:
            base.casa(x, 1, i * 2 + 1)
        base.casa(x + 3, -1, i * 3 + 2)
        if x:
            base.arvore(x + 7, 6.9, 4.0 + (i % 3) * .5, i + 20)
    for o in list(K.bpy.context.scene.objects):  # sem grama alta dentro do lote da barraca
        if o.type == 'MESH' and o.name.startswith('tufo') and -5.4 < o.location.x < 6.8 and 5 < o.location.y < 11.5:
            K.bpy.data.objects.remove(o)
    mundo_atras()
    for x, l in ((-5.2, 1), (6.2, 1), (-9, -1), (3, -1)):
        base.poste(x, l * 4.95, True)
    modelo('metal_trash_can', (3.35, 5.75, F), 10)
    modelo('fire_hydrant', (-3.5, 4.2, F), 90)
    modelo('painted_wooden_bench', (-3.1, 6.3, F), 0, 1.1)
    for x, y in ((3.3, 4.6), (2.5, 4.35)):  # banquinhos
        barra((x, y, F), (x, y, .72), .022, T.vivo(K.liso((.8, .8, .82), .2, 1)))
        barra((x, y, .72), (x, y, .80), .17, liso((.70, .05, .04), .35, 0, .5), None, 28)
        barra((x, y, F), (x, y, F + .025), .16, T.vivo(K.liso((.8, .8, .82), .25, 1)), None, 24)
    for k, (x, y, z) in enumerate(((-1.75, 6.4, 0), (-1.75, 6.4, .32), (-2.25, 6.5, 0))):  # caixotes
        for j in range(4):
            caixa('caixote', (x - .22, y - .17, F + z + .02 + j * .075), (x + .22, y + .17, F + z + .075 + j * .075), liso((.50, .28, .12), .75), None, .006)
    for k in range(6):
        esfera((-1.88 + (k % 3) * .13, 6.32 + (k // 3) * .14, F + .67), .062, liso((.75, .08, .04), .25, 0, .5), None, 16)
    barra((3.05, 6.3, F), (3.05, 6.3, F + .62), .17, liso((.10, .25, .55), .4, .3, .4), None, 28)  # botijão
    esfera((3.05, 6.3, F + .62), .17, liso((.10, .25, .55), .4, .3, .4), None, 24)
    for o in list(K.bpy.context.scene.objects):  # a câmera só olha para o norte: tira o que ela nunca vê
        x, y = o.location.x, o.location.y
        if o.parent is None and (x or y) and (y < -9 or y > 62 or abs(x) > 46):
            K.bpy.data.objects.remove(o)
        elif o.type == 'LIGHT' and o.data.type == 'POINT':
            o.data.use_shadow = False  # postes ao longe: a sombra deles não aparece e custa caro
    trailer()
    # mesinha do Beto, com os bebês no fim
    inox = T.placas((.62, .64, .66), .5, .5, 'z', .2, .9, False)
    tampo = barra((-2.02, 4.72, .80), (-2.02, 4.72, .84), .44, inox, None, 44)
    pe = barra((-2.02, 4.72, F), (-2.02, 4.72, .80), .035, T.vivo(K.liso((.75, .76, .78), .25, 1)))
    del tampo, pe
    frasco(-2.02, 4.95, .84, (.82, .04, .03))
    frasco(-1.90, 4.98, .84, (.95, .70, .05))

    # ---- luz dos bonecos
    lz = K.vazio('lz_beto', (-3.6, 1.0, 4.2))
    T.recorte((-3.4, .6, 4.1), (-.6, 5.6, 1.1), 2100, (1, .80, .54), [], [(-5, 1.75, 5, 2.15, .16), (-5, -.75, 5, -.45, .12), (1.65, -5, 1.15, 5, .14)], 60)
    K.lampada('SPOT', (1.6, 2.2, 3.2), 90, (.50, .64, 1), (BX, BY, 1.2), .3, 55, sombra=False, alcance=7, nome='contraluz_azul')
    K.lampada('AREA', (-.6, 1.2, 1.7), 24, (1, .88, .74), (BX, BY, 1.3), 1.6, alcance=6, nome='enchimento')
    ld = K.vazio('lz_dentro', (.8, 5.2, 2.9))
    K.lampada('SPOT', (.1, 4.9, 2.36), 62, (1, .84, .62), (LX, GY, 1.6), .04, 60, alcance=4, nome='rosto_lucas')
    K.lampada('SPOT', (1.5, 4.9, 2.36), 62, (1, .84, .62), (MX, GY, 1.6), .04, 60, alcance=4, nome='rosto_marcao')
    T.sonda((-.2, 4.2, 1.5), 6)
    T.sonda((.8, 6.9, 1.8), 2.2)

    # ---- gente
    b = K.boneco('cq_beto', 'leo-em-pe', 1.55, (BX, BY, F), aparece=[(0, 24.74)], sombra_luz=lz, luz=.20)
    b2 = K.boneco('cq_beto_fim', 'leo-em-pe', 1.55, (BX, BY, F), aparece=[(43.1, 50.4)], sombra_luz=lz, luz=.20)
    K.boneco('cq_lucas', 'leo-em-pe', 1.5, (LX, GY, F + .30), aparece=[(0, 24.74), (43.1, 50.4)], sombra_luz=ld, luz=.16)
    K.boneco('cq_marcao', 'leo-em-pe', 1.55, (MX, GY, F + .30), aparece=[(0, 24.74), (43.1, 50.4)], sombra_luz=ld, luz=.16)
    for n, x, y in (('cq_bebe1_fim', -2.24, 4.66), ('cq_bebe2_fim', -1.80, 4.60)):
        K.boneco(n, 'leo-em-pe', .98, (x, y, .84 - .47), aparece=[(43.1, 50.4)], sombra_luz=lz, luz=.20)

    # o cachorro-quente: nas duas mãos até a borracha puxar; depois vai com a mão direita
    c = cachorro_quente(None, 1.28)
    gira = lambda t: (G(38 + 5 * math.sin(t * 2.3)), G(-7 + 4 * math.sin(t * 1.7)), G(4 * math.sin(t * 1.3)))  # noqa: E731
    SOLO = [(2.40, 4.50), (5.15, 8.15), (10.85, 24.8)]
    duas = [(0, 2.40), (4.50, 5.15), (8.15, 10.85)]
    prende(c, b, 'cq_beto', '2', M155, .17, 0, -8, duas, gira)
    prende(c, b, 'cq_beto', 'd', M155, .17, 26, -12, SOLO, gira)
    mostrar(c, [(0, 24.74)])
    borracha(b, 'cq_beto', M155, [(2.36, 4.46), (10.83, 13.3)], solta=12.86)
    # o que ele engoliu desce pela camisa, aceso, e quica na barriga
    g = giro_de(b)
    bola = esfera((0, -.15, 1.1), .052, K.brilho((1, .30, .50), 1.0, True), g, 24)
    an = K.rosca((0, -.15, 1.1), .075, .010, K.brilho((1, .75, .82), 1.0, True), g, (G(90), 0, 0))
    for o in (bola, an):
        mover(o, [(23.70, (0, -.15, 1.20)), (23.95, (.012, -.15, 1.02)), (24.15, (-.01, -.15, .84)), (24.30, (0, -.15, .70)), (24.40, (0, -.15, .76)), (24.50, (0, -.15, .70)), (24.74, (0, -.15, .715))])
        mover(o, [(23.70, (.7, .7, .7)), (23.9, (1.2, 1, .85)), (24.28, (.9, 1, 1.15)), (24.34, (1.45, 1, .7)), (24.44, (.95, 1, 1.1)), (24.74, (1, 1, 1))], 'scale')
        mostrar(o, [(23.72, 24.74)])
    # o pastel
    p = pastel(None, 1.12)
    gp = lambda t: (G(8 + 5 * math.sin(t * 2.1)), G(6 * math.sin(t * 1.6)), G(5 * math.sin(t * 1.2)))  # noqa: E731
    prende(p, b2, 'cq_beto_fim', '2', M155, .17, 0, -10, [(43, 43.62), (44.95, 48.25)], gp)
    prende(p, b2, 'cq_beto_fim', 'd', M155, .17, -70, -10, [(43.62, 44.95)], gp)
    prende(p, b2, 'cq_beto_fim', 'd', M155, .17, 60, -40, [(48.25, 50.5)], gp)
    mostrar(p, [(43.1, 50.4)])
    borracha(b2, 'cq_beto_fim', M155, [(48.22, 50.4)], fim_dx=-30, fim_dy=-40)
    return {}


def mundo_atras():
    """Atrás do trailer: muro baixo, árvores e as janelas da rua de trás."""
    caixa('muro', (-4.2, 10.4, F), (5.6, 10.6, 1.7), textura('red_brick_03', 1.6, (.9, .8, .75)))
    caixa('muro', (-4.3, 10.35, 1.7), (5.7, 10.65, 1.78), liso((.55, .53, .5), .8))
    for i, (x, y, h) in enumerate(((-3.0, 12.2, 5.4), (-.4, 12.9, 4.8), (2.2, 12.3, 5.8), (4.6, 12.8, 5.0))):
        base.arvore(x, y, h, i + 60)


C1 = [-.50, 3.62, 1.30]  # colada na mordida: o mesmo lugar no começo e no fim do vídeo
TOMADAS_BARRACA = [
    {'nome': '01', 'ini': 0, 'fim': 4.22, 'passa': 'corte', 'lente': 24,
     'camera': [[-.5, C1], [.9, [-.66, 3.52, 1.33]], [2.2, [-.86, 3.30, 1.36]], [2.75, [-.62, 2.55, 1.42]], [4.7, [-.50, 2.75, 1.44]]],
     'alvo': [[-.5, [-.90, 4.3, 1.27]], [1.6, [-.95, 4.4, 1.33]], [2.2, [-.95, 4.4, 1.35]], [2.8, [-.74, 4.45, 1.32]], [4.7, [-.76, 4.45, 1.36]]],
     'gira': [[-.5, 12], [1.2, 6], [2.25, 2], [2.8, -9], [4.7, -3]]},
    {'nome': '02', 'ini': 4.22, 'fim': 8.18, 'passa': 'corte', 'lente': 24,
     'camera': [[3.8, [-1.35, 2.95, 1.52]], [5.85, [-1.00, 2.72, 1.45]], [6.25, [-.05, 4.10, 1.72]], [7.0, [.16, 4.72, 1.74]], [7.42, [1.05, 4.70, 1.74]], [8.6, [1.40, 4.95, 1.75]]],
     'alvo': [[3.8, [-.95, 4.45, 1.40]], [5.9, [-.92, 4.45, 1.38]], [6.28, [LX, GY, 1.72]], [7.12, [LX + .02, GY, 1.72]], [7.48, [MX, GY, 1.72]], [8.6, [MX, GY, 1.74]]],
     'gira': [[3.8, 8], [5.8, -5], [6.3, 7], [7.1, 3], [7.5, -7], [8.6, -2]]},
    {'nome': '03', 'ini': 8.18, 'fim': 13.0, 'passa': 'corte', 'lente': 24,
     'camera': [[7.7, [.9, -.9, 2.15]], [9.0, [-.2, 1.5, 1.65]], [9.7, [-.80, 2.95, 1.42]], [10.8, [-.80, 2.75, 1.40]], [11.5, [-.62, 2.55, 1.38]], [12.75, [-.30, 2.28, 1.40]], [13.4, [-.35, 2.4, 1.40]]],
     'alvo': [[7.7, [.35, 5.4, 1.65]], [9.0, [-.5, 4.6, 1.42]], [9.7, [-.95, 4.45, 1.34]], [10.8, [-.88, 4.45, 1.34]], [11.6, [-.70, 4.45, 1.36]], [12.75, [-.60, 4.45, 1.40]], [13.4, [-.7, 4.45, 1.38]]],
     'gira': [[7.7, -4], [9.6, 5], [10.8, 3], [12.2, -8], [12.8, -11], [13.0, 6], [13.4, 4]]},
    {'nome': '04', 'ini': 13.0, 'fim': 20.30, 'passa': 'corte', 'lente': 24,
     'camera': [[12.5, [-.12, 4.35, 1.66]], [14.7, [.14, 4.78, 1.73]], [15.15, [1.0, 4.55, 1.72]], [16.40, [1.30, 4.72, 1.73]], [16.62, [1.42, 5.10, 1.70]], [17.5, [1.40, 5.02, 1.72]], [18.0, [.72, 3.95, 1.75]], [19.2, [.30, 4.55, 1.76]], [20.8, [.20, 4.82, 1.75]]],
     'alvo': [[12.5, [LX, GY, 1.68]], [14.75, [LX, GY, 1.72]], [15.2, [MX, GY, 1.70]], [17.5, [MX, GY, 1.76]], [18.0, [.82, GY, 1.70]], [19.1, [LX + .05, GY, 1.72]], [20.8, [LX, GY, 1.73]]],
     'gira': [[12.5, 7], [14.7, 2], [15.2, -6], [16.4, -2], [16.6, 11], [17.4, 7], [18.0, -3], [20.8, 6]]},
    {'nome': '05', 'ini': 20.30, 'fim': 24.74, 'passa': 'corte', 'lente': 24,
     'camera': [[19.9, [-.2, 1.7, 1.62]], [21.6, [-.85, 2.30, 1.50]], [22.9, [-1.06, 2.72, 1.42]], [23.6, [-.98, 2.95, 1.36]], [24.3, [-.95, 3.10, 1.02]], [25.2, [-.95, 3.02, .98]]],
     'alvo': [[19.9, [-.40, 5.0, 1.50]], [21.6, [-.85, 4.5, 1.42]], [22.9, [-.95, 4.45, 1.38]], [23.6, [-.95, 4.45, 1.32]], [24.25, [-.95, 4.45, 1.04]], [25.2, [-.95, 4.45, 1.02]]],
     'gira': [[19.9, -7], [21.6, 6], [23.0, -4], [23.6, 5], [25.2, -3]]},
    {'nome': '12', 'ini': 43.20, 'fim': D, 'passa': 'fim', 'lente': 24,
     'camera': [[42.7, [-.6, .15, 1.95]], [44.4, [-1.15, 1.85, 1.58]], [45.8, [-1.02, 2.65, 1.42]], [47.9, [-.82, 3.02, 1.38]], [48.35, [-.60, 2.62, 1.40]], [49.1, [-.56, 2.58, 1.40]], [49.75, [-.66, 2.95, 1.36]], [50.6, C1]],
     'alvo': [[42.7, [-.5, 5.0, 1.55]], [44.4, [-1.22, 4.5, 1.28]], [45.8, [-.98, 4.45, 1.34]], [47.9, [-.95, 4.45, 1.35]], [48.4, [-.74, 4.45, 1.33]], [49.2, [-.76, 4.45, 1.36]], [50.6, [-.90, 4.3, 1.30]]],
     'gira': [[42.7, 5], [44.6, -5], [46.5, 3], [47.9, 0], [48.4, -10], [49.3, -5], [50.6, 10]]},
]


# ====================================================================== A MATERNIDADE
CX, CY = -.62, 1.62  # o Beto na cama


def clinica():
    K.ceu(None, .62, cor=(.52, .58, .64))
    azul, branco = T.placas((.42, .64, .66), .22, .22, 'y', .14, 0.0, False), liso((.93, .90, .82), .75)
    azulx = T.placas((.42, .64, .66), .22, .22, 'x', .14, 0.0, False)
    X, Y, Z = 2.6, 2.95, 2.95
    caixa('piso', (-X, -4, -.1), (X, Y, 0), T.placas((.60, .66, .66), .6, .6, 'z', .16, 0.0, False))
    caixa('teto', (-X, -4, Z), (X, Y, Z + .1), T.placas((.74, .76, .76), .9, .9, 'z', .6, 0.0, False))
    K.lampada('AREA', (.2, -.4, 2.9), 62, (1, .95, .86), (.2, .6, 0), 2.6, alcance=7, nome='teto')
    for a, b in (((-X, Y, 0), (1.02, Y + .1, 1.35)), ((2.35, Y, 0), (X, Y + .1, 1.35)), ((-X, Y - .012, 1.35), (1.02, Y + .1, 1.39)), ((2.35, Y - .012, 1.35), (X, Y + .1, 1.39))):
        caixa('azulejo', a, b, azul if b[2] < 1.36 else liso((.10, .34, .38), .4))
    for a, b in (((-X, Y, 1.39), (1.02, Y + .1, Z)), ((2.35, Y, 1.39), (X, Y + .1, Z)), ((1.02, Y, 2.22), (2.35, Y + .1, Z))):
        caixa('parede', a, b, branco)
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .1)))
        caixa('azulejo', (a, -4, 0), (b, Y, 1.35), azulx)
        caixa('parede', (a, -4, 1.35), (b, Y, Z), branco)
    # porta dos pais, com o corredor aceso atrás
    mad = liso((.50, .30, .15), .45, 0, .4)
    for a, b in (((.94, Y - .05, 0), (1.04, Y + .12, 2.28)), ((2.33, Y - .05, 0), (2.43, Y + .12, 2.28)), ((.94, Y - .05, 2.20), (2.43, Y + .12, 2.30))):
        caixa('batente', a, b, mad, None, .012)
    caixa('corredor', (.3, 4.9, 0), (3.2, 5.0, 2.6), liso((.95, .84, .62), .8))
    caixa('corredor', (.3, 4.86, 0), (3.2, 4.9, 1.1), liso((.30, .62, .58), .6))
    caixa('quadro', (1.75, 4.84, 1.35), (2.35, 4.9, 1.95), liso((.85, .25, .22), .6), None, .02)
    caixa('corredor', (.6, Y, -.1), (2.9, 5, 0), T.placas((.60, .66, .66), .6, .6, 'z', .16, 0.0, False))
    # cama
    aco = T.vivo(K.liso((.82, .84, .86), .2, 1))
    caixa('colchao', (-1.14, .42, .50), (-.10, 2.75, .70), T.tecido((.85, .88, .90), .7), None, .05)
    caixa('estrado', (-1.16, .40, .42), (-.08, 2.8, .50), aco, None, .02)
    for x in (-1.12, -.12):
        for y in (.46, 2.7):
            barra((x, y, 0), (x, y, .45), .022, aco)
        barra((x, .5, .82), (x, 1.5, .82), .014, aco)
    caixa('cabeceira', (-1.2, 2.74, .5), (-.04, 2.82, 1.32), liso((.62, .42, .24), .4, 0, .4), None, .04)
    caixa('travesseiro', (-1.02, 2.02, .70), (-.22, 2.66, 1.02), T.tecido((.92, .93, .95), .7), None, .10)
    colcha(-1.18, -.06, .36, 1.50, .78, (.10, .42, .62))
    # monitor do ultrassom
    r = K.vazio('monitor', (-1.92, 1.45, 0))
    r.rotation_euler.z = G(38)
    caixa('carrinho', (-.26, -.18, .08), (.26, .18, .95), liso((.84, .86, .88), .35), r, .03)
    caixa('teclado', (-.25, -.36, .92), (.25, -.10, .97), liso((.20, .22, .25), .4), r, .02)
    for k in range(18):
        caixa('tecla', (-.22 + (k % 6) * .075, -.34 + (k // 6) * .07, .97), (-.165 + (k % 6) * .075, -.29 + (k // 6) * .07, .985), liso(((.75, .78, .8), (.1, .6, .5), (.8, .5, .1))[k % 7 % 3], .4), r, .006)
    barra((0, .05, .95), (0, .05, 1.25), .03, aco, r)
    caixa('tela', (-.36, -.02, 1.16), (.36, .07, 1.72), liso((.05, .055, .065), .3), r, .03)
    caixa('vidro', (-.32, -.028, 1.20), (.32, -.02, 1.68), K.liso((.006, .010, .016), .15), r)
    fan, n = [], 22
    cinza = brilho((.36, .46, .52), .55)
    for i in range(n + 1):
        u = G(-142 + 104 * i / n)
        fan.append((.36 * math.cos(u), -.034, 1.665 + .42 * math.sin(u)))
    K.malha('leque', [(0, -.034, 1.655)] + fan, [(0, i, i + 1) for i in range(1, n + 1)], cinza, r)
    w = random.Random(4)
    for k in range(46):  # chuvisco do ultrassom
        u, d = G(w.uniform(-138, -42)), w.uniform(.10, .39)
        o = esfera((d * math.cos(u), -.036, 1.65 + d * math.sin(u)), w.uniform(.006, .016), brilho(w.choice(((.20, .28, .32), (.60, .74, .80), (.10, .14, .17))), .6), r, 8)
        o.scale.y = .2
        mover(o, [(24 + j * .5, (1 + .5 * ((j + k) % 2), .2, 1)) for j in range(10)], 'scale')
    for s in (-1, 1):  # os dois pontinhos, pulando
        o = K.vazio('gemeo', (s * .085, -.05, 1.40), r)
        bb = brilho((1, .98, .92), 1.6)
        esfera((0, 0, .025), .042, bb, o).scale = (1, .3, 1.05)
        esfera((0, 0, -.035), .032, bb, o).scale = (1.1, .3, 1)
        mover(o, [(24 + j * .17 + (s > 0) * .08, (s * .085, -.05, 1.40 + (.030 if j % 2 else 0))) for j in range(30)])
        K.mover(o, [(24, (.4, .4, .4)), (27.6, (.5, .5, .5)), (27.85, (1.5, 1.5, 1.5)), (28.05, (1.15, 1.15, 1.15))], 'scale')
    K.lampada('AREA', (-1.75, 1.15, 1.45), 9, (.60, .85, 1), (-.6, 1.4, 1.2), .5, alcance=3)
    # o que enche a sala
    modelo('wall_clock', (-.62, Y - .02, 2.28), 0, 1.4)
    modelo('potted_plant_01', (-2.2, 2.5, 0), 0)
    barra((.12, 2.55, 0), (.12, 2.55, 2.05), .014, aco)  # suporte do soro
    barra((-.06, 2.55, 2.05), (.30, 2.55, 2.05), .010, aco)
    caixa('soro', (-.10, 2.52, 1.70), (.04, 2.57, 2.00), K.liso((.75, .90, 1), .08, 0, .6, .5), None, .02)
    caixa('mural', (.30, Y - .05, 1.55), (.88, Y - .01, 2.15), liso((.52, .34, .18), .9), None, .01)
    for k, c in enumerate(((.95, .85, .3), (.9, .4, .4), (.4, .7, .9), (.5, .85, .5), (.95, .95, .9))):
        caixa('papel', (.35 + (k % 3) * .17, Y - .062, 1.62 + (k // 3) * .25), (.48 + (k % 3) * .17, Y - .052, 1.80 + (k // 3) * .25), liso(c, .9))
    for k in range(3):  # bexigas dos recém-nascidos
        x, y, z = 2.18 + k * .12 - .1, 2.2 - k * .22, 2.0 + (k % 2) * .28
        e = esfera((x, y, z), .15, K.liso(((.95, .25, .30), (.15, .60, .35), (.98, .78, .20))[k], .12, 0, .8), None, 28)
        mover(e, [(36 + j * 1.1, (x + .02 * (-1) ** j, y, z + .03 * (-1) ** (j + k))) for j in range(8)])
        barra((x, y, z - .15), (2.2, 2.0, .9), .003, liso((.9, .9, .9), .6))
        for o in (e,):
            mostrar(o, [(36, 43.4)])
    # ---- luz: persiana listrando a parede e foco redondo na cama
    T.recorte((2.3, -2.6, 2.7), (-.7, 2.9, 1.5), 900, (1, .93, .80), [(0, .1, 2.9, 2.1, .03)], [(-3, -1.0 + k * .24, 3, -1.0 + k * .24, .085) for k in range(10)] + [(0, -3, 0, 3, .07)], 70)
    K.lampada('SPOT', (-.5, .3, 2.85), 120, (1, .95, .86), (-.6, 1.7, .9), .03, 62, alcance=5, nome='foco_da_cama')
    esfera((-.5, .3, 2.93), .16, brilho((1, .96, .88), 5))
    K.lampada('AREA', (.2, -2.4, 1.9), 60, (.92, .95, 1), (0, 1.5, 1.1), 2.0, alcance=8, nome='enchimento')
    K.lampada('POINT', (1.7, 3.7, 2.2), 60, (.75, .90, 1), tam=.15, alcance=5, nome='corredor')
    T.sonda((0, .3, 1.4), 5)
    lz = K.vazio('lz', (2.3, -2.6, 2.7))
    # ---- gente
    K.boneco('cq_beto_cama', 'leo-em-pe', 1.5, (CX, CY, .20), aparece=[(24.6, 28.7), (36.2, 43.3)], sombra_luz=lz, luz=.18)
    med = K.boneco('cq_medica', 'leo-em-pe', 1.55, (.62, 1.35, 0), aparece=[(24.6, 28.7), (36.2, 41.26)], sombra_luz=lz, luz=.18)
    mover(med, [(28.7, (.62, 1.35, 0)), (36.2, (.10, .75, 0))])
    K.saltar(med, 28.7)
    # ---- os dois berços
    for n, x, cor, al in (('cq_bebe1', -.42, (.80, .20, .18), 1.12), ('cq_bebe2', .52, (.14, .42, .20), 1.12)):
        q = berco(x, -.62, cor)
        for o in [q] + list(q.children_recursive):
            pass
        mostrar(q, [(36, 43.4)])
        K.boneco(n, 'leo-em-pe', al, (x, -.60, .74 - .50), aparece=[(36.2, 43.3)], sombra_luz=lz, luz=.18)
    b1 = K.bpy.data.objects['cq_bebe1']
    e = espatula(None, 1.25)
    prende(e, b1, 'cq_bebe1', 'd', 1.12 / 1300, .05, 0, 0, [(36, 43.4)], lambda t: (G(70), G(-62 + 10 * math.sin(t * 5)), 0))
    mostrar(e, [(36.2, 43.3)])
    # ---- os pais na porta
    for n, x, y, v in (('cq_lucas_b', 1.36, 2.35, -1), ('cq_marcao_b', 2.02, 2.15, 1)):
        o = K.boneco(n, 'leo-em-pe', 1.5 if v < 0 else 1.55, (x, y, 0), aparece=[(41.1, 43.3)], sombra_luz=lz, luz=.18)
        mover(o, [(41.0, (x - v * .3, y + .5, 0)), (41.45, (x, y, 0)), (42.82, (x, y, 0)), (43.22, (x + v * .12, y + .1, -.80))])
    K.lampada('SPOT', (1.2, .2, 2.7), 85, (1, .90, .76), (1.7, 2.3, 1.2), .04, 55, alcance=5, nome='foco_dos_pais')
    return {}


TOMADAS_CLINICA = [
    {'nome': '06', 'ini': 24.74, 'fim': 28.40, 'passa': 'fusao', 'lente': 24,
     'camera': [[24.3, [-1.62, 1.02, 1.42]], [24.95, [-1.50, .80, 1.42]], [25.6, [-.30, -1.20, 1.45]], [27.0, [-.12, -.95, 1.42]], [27.75, [-.45, -.35, 1.36]], [29.0, [-.58, .22, 1.34]]],
     'alvo': [[24.3, [-1.95, 1.45, 1.43]], [24.95, [-1.92, 1.45, 1.42]], [25.6, [.08, 1.45, 1.22]], [27.0, [.10, 1.45, 1.24]], [27.75, [-.60, 1.6, 1.28]], [29.0, [-.62, 1.6, 1.28]]],
     'gira': [[24.3, -10], [25.0, -4], [25.6, 6], [27.2, -3], [27.8, 8], [29, 4]]},
    {'nome': '10', 'ini': 36.22, 'fim': 41.26, 'passa': 'corte', 'lente': 24,
     'camera': [[35.8, [.30, -3.3, 2.35]], [37.1, [.05, -2.75, 1.60]], [37.75, [-.36, -2.05, 1.20]], [39.05, [-.45, -1.88, 1.16]], [39.55, [.42, -1.98, 1.18]], [41.6, [.54, -1.78, 1.17]]],
     'alvo': [[35.8, [0, .2, 1.25]], [37.1, [0, -.5, 1.05]], [37.75, [-.40, -.6, 1.10]], [39.05, [-.40, -.6, 1.10]], [39.55, [.52, -.6, 1.10]], [41.6, [.52, -.6, 1.12]]],
     'gira': [[35.8, 6], [37.1, -4], [37.9, 7], [39.0, 3], [39.6, -7], [41.6, -2]]},
    {'nome': '11', 'ini': 41.26, 'fim': 43.20, 'passa': 'corte', 'lente': 24,
     'camera': [[40.9, [1.15, -.95, 1.50]], [42.3, [1.50, -.30, 1.42]], [42.75, [1.62, -.10, 1.38]], [43.7, [1.66, -.02, 1.22]]],
     'alvo': [[40.9, [1.55, 2.3, 1.28]], [42.3, [1.68, 2.3, 1.28]], [42.85, [1.68, 2.3, 1.24]], [43.7, [1.68, 2.3, .85]]],
     'gira': [[40.9, -8], [42.3, 3], [42.5, 9], [43.7, 5]]},
]


# ====================================================================== A CASA
def casa_beto():
    K.ceu(None, .62, cor=(.60, .58, .52))
    papel, barrado = liso((.80, .60, .34), .9), T.placas((.50, .30, .16), .55, 1.1, 'y', .45, 0.0, False)
    X, Y, Z = 3.3, 3.6, 2.9
    caixa('piso', (-X, -3.6, -.1), (X, Y, 0), textura('laminate_floor_02', 2, (1.05, .85, .65), .3))
    caixa('teto', (-X, -3.6, Z), (X, Y + 2, Z + .1), liso((.84, .80, .72), .9))
    PX0, PX1 = 1.02, 1.62  # vão da porta, estreito
    for a, b in (((-X, Y, 0), (PX0, Y + .14, Z)), ((PX1, Y, 0), (X, Y + .14, Z)), ((PX0, Y, 2.12), (PX1, Y + .14, Z))):
        caixa('parede', a, b, papel)
    for a, b in (((-X, Y - .02, 0), (PX0 - .1, Y, .95)), ((PX1 + .1, Y - .02, 0), (X, Y, .95))):
        caixa('barrado', a, b, barrado)
        caixa('friso', (a[0], Y - .05, .95), (b[0], Y, 1.01), liso((.40, .22, .10), .4, 0, .4), None, .01)
    r = random.Random(3)
    for i in range(22):  # flores do papel de parede
        for j in range(6):
            x, z = -X + .15 + i * .31 + (j % 2) * .155, 1.18 + j * .31
            if PX0 - .16 < x < PX1 + .16:
                continue
            e = esfera((x, Y, z), .045, liso((.92, .80, .52), .9), None, 10)
            e.scale = (1, .05, 1)
    for s in (-1, 1):
        a, b = sorted((s * X, s * (X + .1)))
        caixa('parede', (a, -3.6, 0), (b, Y, Z), papel)
    # atrás da porta: o corredor
    caixa('corredor', (.2, Y + 1.5, 0), (2.5, Y + 1.6, Z), liso((.40, .52, .50), .9))
    caixa('corredor', (.2, Y, -.1), (2.5, Y + 1.6, 0), textura('laminate_floor_02', 2, (.85, .7, .55), .4))
    K.lampada('POINT', (1.3, Y + .9, 2.3), 34, (1, .80, .55), tam=.1, alcance=4)
    # o batente treme quando ele empurra
    bat = K.vazio('batente', (0, 0, 0))
    mad = liso((.86, .84, .78), .45, 0, .3)
    for a, b in (((PX0 - .11, Y - .07, 0), (PX0 + .01, Y + .16, 2.16)), ((PX1 - .01, Y - .07, 0), (PX1 + .11, Y + .16, 2.16)), ((PX0 - .13, Y - .08, 2.10), (PX1 + .13, Y + .16, 2.24))):
        caixa('batente', a, b, mad, bat, .015)
    mover(bat, [(30, (0, 0, 0)), (31.10, (0, 0, 0))] + [(31.15 + k * .07, (.016 * (-1) ** k * (1.6 if k > 8 else 1), 0, .006 * (k % 2))) for k in range(20)] + [(32.7, (0, 0, 0))])
    for k in range(26):  # reboco caindo
        x, t = r.choice((PX0 - r.uniform(.06, .30), PX1 + r.uniform(.06, .30))), r.choice((31.18, 31.6, 31.95, 32.2)) + r.uniform(0, .15)
        o = caixa('reboco', (-.014, -.014, -.010), (.014, .014, .010), liso((.80, .62, .40), .9))
        mover(o, [(t, (x, Y - .10, 2.2)), (t + .48, (x + r.uniform(-.06, .06), Y - r.uniform(.1, .5), .012))], linear=True)
        mover(o, [(t, (0, 0, 0)), (t + .48, (r.uniform(-7, 7), r.uniform(-7, 7), 1))], 'rotation_euler')
        mostrar(o, [(t, 33.2)])
    # calendário com as folhas voando
    cal = K.vazio('calendario', (-1.35, Y - .06, 1.72))
    caixa('base', (-.24, -.01, -.30), (.24, .02, .34), liso((.70, .06, .05), .5), cal, .01)
    for k in range(9):
        f = K.vazio('folha', (0, -.018 - .004 * (9 - k), .16), cal)
        caixa('papel', (-.21, -.001, -.40), (.21, .001, .04), liso((.94, .93, .88), .9), f)
        for i in range(30):
            x, z = -.165 + (i % 6) * .066, -.05 - (i // 6) * .068
            caixa('dia', (x - .022, -.003, z - .020), (x + .022, -.001, z + .020), liso((.75, .10, .08) if i % 6 == 0 else (.32, .34, .38), .8), f)
        if k < 7:
            t = (28.42, 30.22, 30.32, 30.42, 30.52, 32.62, 32.74)[k]
            mover(f, [(27, (0, -.018 - .004 * (9 - k), .16)), (t, (0, -.018 - .004 * (9 - k), .16)), (t + .30, (.35 * (-1) ** k, -.55, .50)), (t + .75, (1.1 * (-1) ** k, -1.6, -.2))])
            mover(f, [(27, (0, 0, 0)), (t, (0, 0, 0)), (t + .25, (-1.6, .3, 0)), (t + .75, (-4.2, 1.4, .8))], 'rotation_euler')
            mostrar(f, [(27, t + .75)])
    for z in (.30,):
        barra((-.2, -.04, z), (.2, -.04, z), .012, T.vivo(K.liso((.8, .8, .8), .2, 1)), cal)
    # móveis
    modelo('sofa_03', (-1.55, 2.55, 0), 0)
    modelo('throw_pillows_01', (-.95, 2.45, .46), 10, .8)
    modelo('wooden_bookshelf_worn', (2.55, 3.25, 0), 0)
    modelo('book_encyclopedia_set_01', (2.3, 3.22, 1.05), 0)
    modelo('boombox', (2.55, 3.2, 1.50), -10, .8)
    modelo('potted_plant_04', (.45, 3.2, 0), 0, 1.2)
    modelo('wall_clock', (.35, Y - .02, 2.25), 0, 1.4)
    modelo('potted_plant_01', (-3.0, 3.1, 0), 0)
    modelo('modern_coffee_table_01', (-1.55, 1.15, 0), 0)
    modelo('modern_ceiling_lamp_01', (.9, 1.9, 1.80), 0)
    caixa('tapete', (-2.9, .1, .004), (.3, 2.0, .022), textura('dirty_carpet', 1.5, (1.5, .6, .5), .95), None, .01)
    caixa('tapete', (-2.7, .28, .012), (.1, 1.82, .026), textura('dirty_carpet', 1.5, (2.2, 1.9, 1.4), .95))
    for k in range(5):  # embalagens de cachorro-quente na mesa
        o = caixa('embalagem', (-.10, -.05, 0), (.10, .05, .05), liso(((.80, .10, .08), (.92, .88, .80))[k % 2], .7), None, .012)
        o.location, o.rotation_euler = (-1.95 + k * .20, 1.12 + .08 * (k % 2), .43 + .05 * (k == 3)), (0, 0, k * 1.3)
    # balde do enjoo
    bal = K.vazio('balde', (.52, 1.60, 0))
    torno([(0, .001), (0, .13), (.28, .17), (.29, .18), (.28, .165), (.02, .12)], liso((.12, .38, .72), .3, 0, .5), bal, 30, 'z')
    # ---- luz: sol da manhã pela janela, com os caixilhos no chão e na parede
    T.recorte((-2.9, -2.9, 2.75), (.3, 3.4, 1.0), 2300, (1, .86, .62), [(-.75, .15, 5.0, 2.7, .04)], [(1.75, -3, 1.75, 3, .12), (-2.45, -3, -2.45, 3, .12), (-5, .62, 5, .62, .12)], 66)
    K.lampada('AREA', (.8, -2.4, 2.0), 56, (.92, .94, 1), (-.2, 2, 1.1), 2.0, alcance=8, nome='enchimento')
    K.lampada('SPOT', (2.6, .3, 2.6), 60, (.60, .74, 1), (.4, 2.4, 1.2), .2, 60, alcance=6, nome='contraluz')
    T.sonda((-.2, 1.4, 1.4), 5)
    lz = K.vazio('lz', (-2.9, -2.9, 2.75))
    # ---- gente
    K.boneco('cq_beto_casa', 'leo-em-pe', 1.55, (-.15, 1.72, 0), aparece=[(28.2, 30.5)], sombra_luz=lz, luz=.18)
    g = K.boneco('cq_gravido', 'leo-em-pe', 1.6, (1.32, Y - .10, 0), aparece=[(30.2, 33.1)], sombra_luz=lz, luz=.18)
    mover(g, [(30.0, (1.32, Y + .95, 0)), (30.95, (1.32, Y + .10, 0)), (31.12, (1.32, Y - .10, 0)), (31.35, (1.32, Y - .085, 0)), (31.5, (1.32, Y - .14, 0)), (31.75, (1.32, Y - .10, 0)), (31.95, (1.32, Y - .17, 0)), (32.3, (1.32, Y - .12, 0)), (33.2, (1.32, Y - .13, 0))])
    s = K.boneco('cq_gravido_sofa', 'leo-em-pe', 1.5, (-1.55, 2.08, .16), aparece=[(32.6, 36.6)], sombra_luz=lz, luz=.18)
    del s
    # ---- o desejo: cachorro-quente gigante, girando num halo de luz
    h = cachorro_quente(None, 2.5)
    mover(h, [(33, (-1.40, 1.75, 3.6)), (34.30, (-1.40, 1.75, 3.5)), (34.85, (-1.42, 1.72, 2.02)), (35.05, (-1.42, 1.72, 2.14)), (35.6, (-1.44, 1.70, 2.07)), (36.7, (-1.45, 1.68, 2.12))])
    mover(h, [(34, (G(50), 0, G(-300))), (35.0, (G(50), G(-8), G(12))), (35.5, (G(50), G(8), G(-14))), (36.0, (G(50), G(-8), G(14))), (36.8, (G(50), G(8), G(-10)))], 'rotation_euler')
    mostrar(h, [(34.3, 36.6)])
    for k in range(16):  # brilhinhos em volta
        u = 2 * math.pi * k / 16
        e = esfera((0, 0, 0), .022, brilho((1, .85, .40), 7), None, 10)
        c = lambda t, q: (-1.43 + (.72 + .06 * math.sin(q * 3)) * math.cos(u + t), 1.82, 2.08 + (.36 + .04 * math.cos(q * 2)) * math.sin(u + t))  # noqa: E731
        mover(e, [(34.75 + j * .3, c(j * .28, j + k)) for j in range(7)])
        mover(e, [(34.75 + j * .15, (1 + .9 * ((j + k) % 2),) * 3) for j in range(14)], 'scale')
        mostrar(e, [(34.85, 36.6)])
    q = K.lampada('POINT', (-1.45, 1.2, 1.95), 0, (1, .72, .36), tam=.15, alcance=5, nome='luz_do_desejo')
    K.energia(q, [(0, 0), (34.75, 0), (34.85, 16), (35.2, 22), (35.5, 15), (35.9, 22)])
    return {}


TOMADAS_CASA = [
    {'nome': '07', 'ini': 28.40, 'fim': 30.20, 'passa': 'corte', 'lente': 24,
     'camera': [[27.9, [-1.20, 2.55, 1.74]], [28.6, [-1.00, 2.10, 1.70]], [29.15, [-.25, .18, 1.50]], [30.7, [-.02, .42, 1.40]]],
     'alvo': [[27.9, [-1.35, 3.5, 1.72]], [28.6, [-1.22, 3.5, 1.68]], [29.15, [-.15, 1.75, 1.32]], [30.7, [-.10, 1.75, 1.28]]],
     'gira': [[27.9, -8], [28.6, -3], [29.2, 7], [30.7, -4]]},
    {'nome': '08', 'ini': 30.20, 'fim': 32.78, 'passa': 'corte', 'lente': 24,
     'camera': [[29.8, [.55, .95, 1.75]], [31.05, [1.12, 1.35, 1.45]], [31.3, [1.22, 1.55, 1.38]], [32.2, [1.36, 1.72, 1.32]], [33.3, [1.42, 1.60, 1.36]]],
     'alvo': [[29.8, [1.15, 3.7, 1.35]], [31.1, [1.32, 3.6, 1.18]], [33.3, [1.32, 3.6, 1.16]]],
     'gira': [[29.8, 5], [31.05, -4], [31.2, 6], [31.6, -5], [32.0, 6], [32.4, -2], [33.3, 2]]},
    {'nome': '09', 'ini': 32.78, 'fim': 36.22, 'passa': 'corte', 'lente': 24,
     'camera': [[32.4, [-2.15, -.35, 1.45]], [34.0, [-1.72, .12, 1.32]], [34.7, [-1.60, -.35, 1.40]], [35.3, [-1.42, -.95, 1.50]], [36.7, [-1.30, -.60, 1.52]]],
     'alvo': [[32.4, [-1.55, 2.1, 1.05]], [34.1, [-1.55, 2.1, 1.16]], [34.75, [-1.50, 2.0, 1.48]], [35.3, [-1.48, 1.9, 1.56]], [36.7, [-1.48, 1.9, 1.60]]],
     'gira': [[32.4, 8], [34.1, -3], [34.8, 7], [35.5, -4], [36.7, 3]]},
]

LUGARES = {'barraca': (barraca, TOMADAS_BARRACA, .25), 'clinica': (clinica, TOMADAS_CLINICA, .12), 'casa': (casa_beto, TOMADAS_CASA, .20)}
