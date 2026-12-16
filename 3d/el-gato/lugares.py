"""Os lugares do El Gato. Metros; tempos em segundos da voz final. A rua corre em X; a casa do Léo fica ao norte (+Y)."""
import math
import random

import kit as K
import materiais as T
import mundo
import robo3d as R
import tora3d
from kit import barra, brilho, caixa, esfera, modelo, mostrar, mover, placa, textura

def liso(*a, **k):
    return T.vivo(K.liso(*a, **k))


F = 0.12  # altura da calçada, dos quintais e do piso da casa
PRETO = (0.006, 0.006, 0.008)


# ====================================================== CARRO PRETO
def carro(pai):
    """Sedã preto oco (dá para filmar por dentro). Frente em +X local; origem no chão, no meio."""
    tinta, escuro, borr = K.liso(PRETO, 0.25, 0.0, 1.0), liso((0.03, 0.03, 0.035), 0.8), liso((0.012, 0.012, 0.012), 0.9)
    cromo, banco = liso((0.75, 0.75, 0.78), 0.2, 1.0), liso((0.16, 0.05, 0.05), 0.7)
    base = K.prisma('lataria', [(-2.2, .36), (-2.25, .6), (-2.2, .88), (-2.05, .97), (-1.4, 1.0), (.98, .98), (1.95, .86), (2.2, .74), (2.25, .55), (2.2, .36)],
                    'y', -.9, .9, tinta, pai)
    K.chanfro(base, .07, 4)
    cortes = [caixa('c', (-1.38, -.8, .44), (.98, .8, 1.3), escuro, pai)]
    for x in (-1.4, 1.38):
        c = K.barra((x, -1.2, .36), (x, 1.2, .36), .41, borr, pai, 32)
        cortes.append(c)
    K.furar(base, cortes)

    def cabine(d, mat, nome):
        b = [(-1.5 + d, -.84 + d), (1.02 - d, -.84 + d), (1.02 - d, .84 - d), (-1.5 + d, .84 - d)]
        a = [(-.98 + d, -.66 + d), (.34 - d, -.66 + d), (.34 - d, .66 - d), (-.98 + d, .66 - d)]
        return K.malha(nome, [(x, y, .94) for x, y in b] + [(x, y, 1.47 - d) for x, y in a],
                       [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, pai)
    teto = cabine(0, tinta, 'cabine')
    K.chanfro(teto, .05, 3)
    dentro = K.malha('c', [(-1.43, -.78, .8), (.95, -.78, .8), (.95, .78, .8), (-1.43, .78, .8), (-.93, -.61, 1.42), (.29, -.61, 1.42), (.29, .61, 1.42), (-.93, .61, 1.42)],
                     [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], escuro, pai)
    K.furar(teto, [dentro, caixa('c', (-2, -.55, 1.03), (2, .55, 1.37), tinta, pai),
                   K.prisma('c', [(-1.26, 1.03), (-.3, 1.03), (-.3, 1.36), (-.94, 1.36)], 'y', -2, 2, tinta, pai),
                   K.prisma('c', [(-.2, 1.03), (.76, 1.03), (.32, 1.36), (-.2, 1.36)], 'y', -2, 2, tinta, pai)])
    v = cabine(.035, liso((.25, .35, .4), 0.05, 0, 0, .10), 'vidro')
    v.visible_shadow = False
    for x in (-1.4, 1.38):
        for s in (-1, 1):
            r = K.vazio('roda', (x, s * .78, .36), pai)
            d = r.driver_add('rotation_euler', 1).driver
            var = d.variables.new()
            var.name, var.targets[0].id, var.targets[0].data_path = 'x', pai, 'location.x'
            d.expression = 'x/-0.36'
            barra((0, -.11, 0), (0, .11, 0), .36, borr, r, 32)
            barra((0, s * .10, 0), (0, s * .125, 0), .23, cromo, r, 24)
            for g in range(5):
                a = g * 2 * math.pi / 5
                barra((math.cos(a) * .05, s * .128, math.sin(a) * .05), (math.cos(a) * .2, s * .128, math.sin(a) * .2), .025, borr, r, 8)
    for s in (-1, 1):
        caixa('farol', (2.12, s * .72 - .16, .62), (2.27, s * .72 + .16, .74), brilho((1, .93, .75), 14), pai, .02)
        caixa('lanterna', (-2.27, s * .7 - .18, .72), (-2.16, s * .7 + .18, .84), brilho((1, .02, .02), 9), pai, .02)
        caixa('friso', (-2.1, s * .905 - .008, .56), (2.1, s * .905 + .008, .59), cromo, pai)
        caixa('macaneta', (-.95, s * .91 - .012, .84), (-.78, s * .91 + .012, .87), cromo, pai, .008)
        caixa('espelho', (.6, s * 1.0 - .1, .98), (.72, s * 1.0 + .08, 1.1), tinta, pai, .03)
        caixa('assento', (-.1, s * .38 - .27, .44), (.5, s * .38 + .27, .62), banco, pai, .06)
        caixa('encosto', (-.2, s * .38 - .27, .5), (-.06, s * .38 + .27, 1.0), banco, pai, .06)
        K.lampada('SPOT', (2.35, s * .7, .7), 260, (1, .9, .7), (9, s * .9, 0), .08, 60, pai, 'farol')
        K.lampada('POINT', (-2.4, s * .7, .78), 6, (1, .05, .03), tam=.1, pai=pai, sombra=False, alcance=4)
    caixa('assento', (-1.05, -.72, .44), (-.5, .72, .6), banco, pai, .06)
    caixa('encosto', (-1.3, -.72, .5), (-1.1, .72, 1.0), banco, pai, .06)
    caixa('grade', (2.2, -.42, .5), (2.27, .42, .7), cromo, pai, .02)
    caixa('painel', (.72, -.78, .72), (.96, .78, .95), escuro, pai, .04)
    vol = K.rosca((.56, .38, .86), .16, .018, escuro, pai, (0, math.radians(-65), 0))
    vol.name = 'volante'


# ====================================================== CIDADE
arvore = mundo.arvore


def poste(x, y, aceso=True):
    modelo('street_lamp_01', (x, y, F), 90)
    if aceso:
        esfera((x, y, F + 3.45), .2, brilho((1, .72, .38), 6))
        K.lampada('POINT', (x, y, F + 3.0), 330, (1, .66, .34), tam=.15, alcance=16, nome='poste')


def telhado(x0, x1, y0, y1, z, alt, mat, parede, beiral=.45):
    ym = (y0 + y1) / 2
    K.prisma('oitao', [(y0, z), (y1, z), (ym, z + alt)], 'x', x0, x1, parede)
    e, g = beiral, beiral * alt / ((y1 - y0) / 2)
    for a, b in ((y0 - e, ym), (y1 + e, ym)):
        K.prisma('telhado', [(a, z - g), (b, z + alt), (b, z + alt + .14), (a, z - g + .14)], 'x', x0 - e, x1 + e, mat)


CORES_CASA = [(.86, .70, .50), (.55, .70, .78), (.80, .52, .45), (.66, .76, .56), (.88, .84, .74), (.62, .56, .72)]


def casa(x, lado, semente):
    """Casa baixa de enfeite. lado = +1 (norte da rua) ou -1 (sul)."""
    r = random.Random(semente)
    w, d, h = r.uniform(7.5, 9.5), r.uniform(6, 7.5), r.uniform(2.8, 3.2)
    yf = 8.6 + r.uniform(0, 1.2)
    cor = CORES_CASA[semente % len(CORES_CASA)]
    par = textura('weathered_plank_siding', 2.4, tuple(c * 3 for c in cor)) if semente % 2 else liso(tuple(c * .8 for c in cor), .9)
    Y = lambda y: lado * y  # noqa: E731
    cx = lambda n, a, b, m, rd=0: caixa(n, (x + a[0], min(Y(a[1]), Y(b[1])), a[2]), (x + b[0], max(Y(a[1]), Y(b[1])), b[2]), m, None, rd)  # noqa: E731
    cx('parede', (-w / 2, yf, F), (w / 2, yf + d, F + h), par)
    ys = sorted((Y(yf), Y(yf + d)))
    telhado(x - w / 2, x + w / 2, ys[0], ys[1], F + h, r.uniform(1.5, 2.1), textura(('clay_roof_tiles_02', 'grey_roof_tiles_02')[semente % 2], 1.8), par)
    branco, px = liso((.8, .78, .72), .6), r.choice((-1, 1)) * w * .08
    cx('porta', (px - .5, yf - .05, F), (px + .5, yf, F + 2.1), liso(r.choice(((.35, .09, .06), (.08, .2, .28), (.25, .14, .07))), .5))
    cx('degrau', (px - .9, yf - .7, 0), (px + .9, yf, F + .1), textura('concrete_pavement', 2))
    for wx in (-w * .32, w * .32):
        acesa = r.random() < .55
        v = brilho(r.choice(((1, .68, .32), (1, .8, .5), (.5, .65, 1))), r.uniform(1.2, 2.4)) if acesa else liso((.03, .04, .06), .12)
        cx('vidro', (wx - .65, yf - .03, F + 1), (wx + .65, yf, F + 2.15), v)
        for a, b in (((-.73, 1 - .08), (.73, 1)), ((-.73, 2.15), (.73, 2.23)), ((-.73, 1), (-.65, 2.15)), ((.65, 1), (.73, 2.15)), ((-.03, 1), (.03, 2.15)), ((-.65, 1.55), (.65, 1.6))):
            cx('caixilho', (wx + a[0], yf - .08, F + a[1]), (wx + b[0], yf, F + b[1]), branco)
    cx('chamine', (w * .22, yf + d * .6, F + h), (w * .22 + .6, yf + d * .6 + .6, F + h + 2.3), textura('red_brick_03', 1.5))
    for i in range(3):
        modelo('shrub_03', (x - w / 2 + .3 + i * 1.1, Y(yf - .5), F), r.uniform(-20, 20), 1.6)


def casa_do_leo():
    """A mesma casa por fora e por dentro: sala (a oeste) e corredor (a leste), que sai na porta da frente."""
    fora, papel = textura('weathered_plank_siding', 2.4, (3.0, 2.5, 1.6)), liso((.30, .42, .50), .9)
    corr, madeira, branco = liso((.45, .36, .28), .9), liso((.20, .10, .05), .5), liso((.82, .80, .74), .6)
    c = caixa('casa_do_leo', (-5, 9, 0), (5, 17, F + 2.9), fora)
    K.furar(c, [caixa('c', (-4.85, 9.15, F), (1.5, 16.85, 2.8), papel), caixa('c', (1.65, 9.15, F), (3.6, 16.85, 2.8), corr),
                caixa('c', (1.3, 12.4, F), (1.8, 13.5, 2.3), branco), caixa('c', (2.1, 8.8, F), (3.15, 9.3, 2.3), branco),
                caixa('c', (-3.2, 8.8, 1.1), (-.8, 9.3, 2.3), branco)])
    telhado(-5, 5, 9, 17, F + 2.9, 2.3, textura('clay_roof_tiles_02', 1.8), fora)
    caixa('piso', (-4.85, 9.15, F - .05), (3.6, 16.85, F + .012), textura('laminate_floor_02', 2, (.85, .72, .6), .62))
    caixa('soleira', (2.1, 8.6, 0), (3.15, 9.15, F + .012), madeira)
    for a, b in (((-3.28, 8.93, 1.0), (-.72, 9.1, 1.1)), ((-3.28, 8.93, 2.3), (-.72, 9.02, 2.4)), ((-3.28, 8.93, 1.1), (-3.2, 9.02, 2.3)), ((-.8, 8.93, 1.1), (-.72, 9.02, 2.3))):
        caixa('caixilho', a, b, branco)
    caixa('peitoril', (-3.3, 8.72, 1.04), (-.7, 9.1, 1.1), branco)
    for x0, x1, y0, y1 in ((-4.85, 1.5, 16.82, 16.85), (-4.85, -4.82, 9.15, 16.85), (1.47, 1.5, 9.15, 12.4), (1.47, 1.5, 13.5, 16.85), (3.57, 3.6, 9.15, 16.85), (1.65, 1.68, 9.15, 12.4), (1.65, 1.68, 13.5, 16.85)):
        caixa('rodape', (x0, y0, F), (x1, y1, F + .14), branco)
    for y in (12.36, 13.5):
        caixa('batente', (1.44, y, F), (1.71, y + .05, 2.35), madeira)
    caixa('batente', (1.44, 12.36, 2.3), (1.71, 13.55, 2.38), madeira)
    # a porta da frente, aberta para dentro
    p = K.vazio('porta_da_frente', (3.13, 9.2, F))
    caixa('folha', (0, 0, 0), (.05, 1.0, 2.15), liso((.35, .09, .06), .45), p)
    K.lampada('POINT', (2.6, 8.3, 2.5), 45, (1, .75, .45), tam=.1, alcance=8, nome='varanda')
    esfera((2.6, 8.8, 2.55), .09, brilho((1, .75, .45), 8))
    # móveis
    modelo('sofa_03', (-1.7, 16.25, F), 0)
    modelo('throw_pillows_01', (-1.2, 16.15, F + .45), 10, .8)
    modelo('ClassicConsole_01', (-4.5, 13.2, F), 90)
    modelo('television_02', (-4.45, 13.2, F + .95), 90, 1.7)
    modelo('wooden_bookshelf_worn', (.75, 16.5, F), 0)
    modelo('book_encyclopedia_set_01', (.4, 16.5, F + 1.05), 0)
    modelo('potted_plant_01', (-4.3, 16.2, F), 0)
    modelo('mid_century_lounge_chair', (-4.0, 10.3, F), 140)
    modelo('wall_clock', (-3.6, 16.83, 2.0), 0, 1.5)
    modelo('modern_ceiling_lamp_01', (-1.7, 13.0, 1.72), 0)
    modelo('throw_pillows_01', (-3.3, 14.5, F), 40)
    modelo('fire_alarm', (1.75, 11, 2.2), 90)
    caixa('tapete', (-4.0, 11.2, F + .01), (.6, 14.9, F + .03), textura('dirty_carpet', 1.5, (1.3, .5, .45), .95), None, .01)
    caixa('tapete', (-3.8, 11.4, F + .02), (.4, 14.7, F + .034), textura('dirty_carpet', 1.5, (2.2, 1.9, 1.4), .95))
    caixa('tapete', (-3.65, 11.55, F + .025), (.25, 14.55, F + .038), textura('dirty_carpet', 1.5, (1.3, .5, .45), .95))


def celular(pos, giro, t_acende, apaga=99, escala=1.0):
    p = K.vazio('celular', pos)
    p.rotation_euler, p.scale = (0, 0, math.radians(giro)), (escala,) * 3
    caixa('corpo', (-.085, -.17, 0), (.085, .17, .018), liso((.02, .02, .025), .3), p, .008)
    m = K.imagem('pecas/tela-olho.png').copy()
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    m.node_tree.links.remove(b.links[0])
    b.default_value = (.01, .01, .012, 1)
    K.forca(m, [(0, 0), (t_acende, .9), (apaga, 0)])
    placa('tela', .15, .31, m, (0, 0, .02), (math.radians(-90), 0, 0), p)
    luz = K.lampada('POINT', (0, 0, .16), 0, (1, .06, .04), tam=.05, pai=p, alcance=3)
    K.energia(luz, [(0, 0), (t_acende, 5), (apaga, 0)])


def ondas(x, y, z, quando, alvo):
    """Aparelho gigante em cima de um telhado: solta argolas e um pulso de luz que voa até a torre."""
    r = random.Random(int(x * 7 + y))
    cor = brilho((1, .16, .10), 1)
    for k in range(6):
        t = quando + k * .6
        a = K.rosca((x, y, z), 1, .075, cor)
        mover(a, [(t, (.3, .3, .3)), (t + 1.1, (4.6, 4.6, 2.2))], 'scale')
        mostrar(a, [(t, t + 1.0)])
        p = esfera((x, y, z), .5, brilho((1, .16, .10), 1))
        meio = tuple((a_ + b_) / 2 for a_, b_ in zip((x, y, z), alvo))
        mover(p, [(t, (x, y, z)), (t + .75, (meio[0], meio[1], max(z, alvo[2]) + r.uniform(1, 4))), (t + 1.5, alvo)])
        mostrar(p, [(t, t + 1.45)])


def igreja(x, y):
    par, tel = liso((.85, .82, .74), .85), textura('clay_roof_tiles_02', 1.8)
    caixa('nave', (x, y - 3.2, F), (x + 10, y + 3.2, 4.2), par)
    K.prisma('telhado', [(y - 3.7, 3.9), (y + 3.7, 3.9), (y, 6.6)], 'x', x - .3, x + 10.3, tel)
    caixa('torre', (x - 2, y - 1.4, F), (x + .8, y + 1.4, 8.2), par)
    K.malha('agulha', [(x - 2.3, y - 1.7, 8.2), (x + 1.1, y - 1.7, 8.2), (x + 1.1, y + 1.7, 8.2), (x - 2.3, y + 1.7, 8.2), (x - .6, y, 11.6)],
            [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tel)
    ouro = liso((.8, .6, .2), .3, 1)
    barra((x - .6, y, 11.4), (x - .6, y, 12.6), .05, ouro)
    barra((x - .6, y - .35, 12.2), (x - .6, y + .35, 12.2), .05, ouro)
    caixa('porta', (x - 2.06, y - .7, F), (x - 2, y + .7, 2.5), liso((.22, .1, .05), .5))
    barra((x - 2.08, y, 4.6), (x - 2, y, 4.6), .7, brilho((1, .7, .35), 2.2), None, 32)
    barra((x - 2.08, y, 6.9), (x - 2, y, 6.9), .35, brilho((1, .7, .35), 1.2), None, 24)


def torre(x, y, h):
    aco = liso((.45, .45, .48), .5, .8)
    for s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        barra((x + s[0] * 2.4, y + s[1] * 2.4, 0), (x + s[0] * .3, y + s[1] * .3, h), .09, aco, None, 6)
    n = 8
    for i in range(n):
        a, b = 2.4 - 2.1 * i / n, 2.4 - 2.1 * (i + 1) / n
        z0, z1 = h * i / n, h * (i + 1) / n
        cant = lambda w, z: [(x - w, y - w, z), (x + w, y - w, z), (x + w, y + w, z), (x - w, y + w, z)]  # noqa: E731
        p, s = cant(a, z0), cant(b, z1)
        for j in range(4):
            barra(p[j], s[(j + 1) % 4], .045, aco, None, 5)
            barra(s[j], s[(j + 1) % 4], .045, aco, None, 5)
    esfera((x, y, h + .5), .9, brilho((1, .05, .03), 12))
    K.lampada('POINT', (x, y, h + .5), 900, (1, .08, .05), tam=.5, alcance=40)
    for z in (h * .35, h * .7):
        esfera((x, y, z), .3, brilho((1, .05, .03), 12))


def cidade():
    K.ceu_de_noite((.07, .10, .24), (.008, .013, .05), (.10, .12, .19), nuvens=.8)
    K.lampada('SUN', (0, 0, 30), .65, (.55, .68, 1), (14, 22, 0), .02, nome='lua')
    asf, calc, grama = textura('asphalt_02', 4, (.75, .78, .9), .7), textura('concrete_pavement', 2.5), textura('leafy_grass', 3, (.55, .72, .5))
    mundo.bairro(casa, asf, calc, grama)
    caixa('rua', (mundo.X0, -3.5, -.1), (26, 3.5, 0), asf)
    for i in range(34):
        caixa('faixa', (-108 + i * 4, -.07, 0), (-106 + i * 4, .07, .006), liso((.8, .78, .7), .8))
    caixa('praca', (26, -5.4, -.1), (64, 5.4, F - .005), grama)
    caixa('caminho', (26, -2.4, 0), (38, 2.4, F + .01), calc)
    igreja(38, 0)
    torre(66, 10, 26)
    for i, (x, y) in enumerate(((28, 7), (29, -7), (34, 10), (34, -10), (48, 8), (49, -9))):
        arvore(x, y, 4.6, i)
    for x, g in ((29, 180), (33, 180)):
        modelo('painted_wooden_bench', (x, 3.1, F), 0, 1.3)
        modelo('painted_wooden_bench', (x, -3.1, F), g, 1.3)
    for i, x in enumerate(range(-154, 25, 14)):
        if x == -42:
            continue  # travessa
        if x != 0:
            casa(x, 1, i * 2 + 1)
        casa(x + 3, -1, i * 3 + 2)
        arvore(x + 7, 6.9, 4.0 + (i % 3) * .5, i + 20)
        if i % 2:
            arvore(x - 4.6, -7.2, 4.3, i + 40)
    for i, x in enumerate(range(-80, 25, 14)):
        if x == -38:
            continue
        poste(x + 2.2, 4.9, True)
        poste(x + 6, -4.9, i % 2 == 0)
    modelo('fire_hydrant', (6.4, 4.6, F), 90)
    modelo('metal_trash_can', (-4.2, 5.8, F), 10)
    caixa('entrada', (2.0, 5.3, 0), (3.3, 8.7, F + .008), calc)
    casa_do_leo()

    # ---- o carro: parado na esquina (cena 1), na porta (9), arrancando (10) e andando (14)
    c, segue = K.vazio('carro'), K.vazio('segue_carro')
    c.rotation_euler.z = math.pi
    carro(c)
    for o in (c, segue):
        mover(o, [(0, (9, 2.45, 0)), (20, (2.4, 2.45, 0)), (34.75, (2.4, 2.45, 0)), (36.3, (-4, 2.1, 0)), (38.95, (-32, 1.8, 0)),
                  (55.22, (24, 1.8, 0)), (59.0, (14, 1.8, 0)), (60.4, (9.5, 1.9, 0)), (63, (8.6, 2.0, 0))])
        for t in (0, 38.95):
            K.saltar(o, t)
    K.lampada('POINT', (0, 0, 1.36), 7, (1, .25, .18), tam=.1, pai=segue, alcance=2.5, nome='luz_da_cabine').data.specular_factor = .1

    # ---- bonecos
    lua = K.vazio('luz_rua', (4, 14, 4))
    for i, (p, v) in enumerate((((6.0, 2.0, 0), -50), ((7.1, .9, 0), -62))):
        r = R.criar(f'robo_rua_{i}', p, 1.9, vira=v, aparece=[(-1, 6)])
        if i:
            R.vivo(r, -.4 + .13, 4.3, .5)
        else:  # encara a câmera: levanta a cara, trava, inclina a cabeça e rosna
            for t0, c, tr, qx in ((-.5, (16, 0, 5), 5, 1), (.02, (14, 0, 4), 5, 1), (.20, (-3, 0, 0), 2, 2), (.30, (1, 0, 0), 4, 2), (.62, (2, 0, 0), 6, 3), (.72, (3, -4, -1), 7, 11),
                                  (.95, (3, -5, -1), 8, 4), (1.25, (4, -5, -1), 9, 15), (1.45, (2, -4, 0), 6, 6), (2.2, (0, 0, 10), 2, 3), (3.2, (-2, 0, -20), 2, 3), (4.2, (-2, 0, -8), 2, 4)):
                R.pose(r, t0, cabeca=c, tronco=(tr, 0, 0), queixo=(qx, 0, 0))
            testa = liso((.50, .52, .56), .25, 1.0)
            for q in (-1, 1):  # placas da testa: descem para dentro e fazem a cara feia
                b = K.vazio('placa_testa', (q * .043, -.128, .212), r['cabeca'])
                K.chanfro(K.prisma('placa', [(-q * .033, .000), (q * .010, -.003), (q * .036, .004), (q * .038, .013), (q * .006, .0175), (-q * .030, .014)], 'y', -.010, .013, testa, b), .0035, 4)
                mover(b, [(-.5, (0, math.radians(q * 4), 0)), (.34, (0, math.radians(q * 4), 0)), (.46, (math.radians(-8), math.radians(-q * 25), 0)), (6, (math.radians(-8), math.radians(-q * 21), 0))], 'rotation_euler')
                mover(b, [(-.5, (q * .043, -.126, .216)), (.34, (q * .043, -.126, .216)), (.46, (q * .041, -.133, .2035)), (6, (q * .041, -.133, .205))])
        R.pose(r, 4.6, cabeca=(-2, 0, 18 - 40 * i))
        R.pose(r, 4.73, cabeca=(7, 0, -6 + 4 * i), tronco=(5, 0, 0), queixo=(9, 0, 0))
    olho = next(m for m in R.MOLDES['cabeca'].materials if m.name.startswith('brilho') or any(x.type == 'BSDF_PRINCIPLED' and x.inputs['Emission Strength'].default_value > 10 for x in m.node_tree.nodes))
    K.forca(olho, [(-1, .25), (0, .6), (.07, 2.6), (.13, .5), (.20, 3.6), (.34, 1.7), (.46, 3.2), (.8, 1.9), (4.6, 5), (6, 14)])
    for pos, e, c, al in (((5.15, 1.75, 1.25), 34, (1, .16, .08), (5.95, 1.95, 1.82)), ((5.75, 1.05, 2.35), 44, (.72, .84, 1), (5.95, 1.95, 1.85)), ((6.5, 2.5, 2.15), 30, (.45, .6, 1), (5.95, 1.95, 1.85))):
        l = K.lampada('SPOT', pos, 0, c, al, .03, 60, alcance=3, nome='luz_da_cara')
        K.energia(l, [(-1, e * .2), (.02, e * .2), (.2, e), (1.5, e), (2.1, 0)])
    K.lampada('SPOT', (3.0, -1.0, 2.6), 160, (.75, .85, 1), (6.6, 1.5, 1.2), .3, 50, alcance=9, nome='recorte_dos_robos')
    lz = K.vazio('luz_da_sala', (-1.7, 13.0, 1.7))
    ls = K.lampada('POINT', (-1.7, 13.0, 1.66), 95, (1, .78, .52), tam=.12, alcance=9, nome='lampada_da_sala')
    K.energia(ls, [(0, 95), (22.45, 0), (22.62, 95), (22.8, 0), (23.1, 95), (23.4, 22), (28.2, 5), (30.8, 30)])
    # luar entrando pela janela da sala: desenha os caixilhos no tapete e na parede
    T.recorte((-2.9, 5.6, 4.4), (-1.7, 13.6, .3), 900, (.45, .6, 1), [], [(0, -3, 0, 3, .14), (-3, .1, 3, .1, .14)], 40, energia=[(0, 700), (28.2, 1400)])
    T.sonda((-1.7, 12.8, 1.3), 5)
    enc = K.lampada('AREA', (-1.7, 9.6, 2.5), 26, (.75, .82, 1), (-1.7, 14, .5), 2.0, alcance=9, nome='enchimento_sala')
    K.energia(enc, [(0, 26), (22.45, 5), (22.62, 26), (22.8, 5), (23.1, 26), (23.4, 9), (30.8, 22)])
    K.boneco('leo_sala', 'leo-sentado', .95, (-1.7, 14.15, F + .03), aparece=[(11, 28.26)], sombra_luz=K.vazio('lz', (-1.7, 11, 1.7)),
             caras=[(11, 'confiante'), (15.5, 'nervoso'), (18.14, 'rindo'), (20.72, 'gritando'), (21.66, 'assustado')])
    K.boneco('amigo_1', 'amigo-1', .95, (-2.85, 13.45, F + .03), aparece=[(11, 34.8)], sombra_luz=lz)
    K.boneco('amigo_2', 'amigo-2', .95, (-.55, 13.45, F + .03), aparece=[(11, 28.26)], sombra_luz=lz)
    # a garrafa gira e para apontando para o Léo
    g = K.vazio('garrafa', (-1.7, 12.9, F + .085))
    vd = liso((.05, .35, .12), .12, 0, .5)
    barra((0, -.17, 0), (0, .07, 0), .05, vd, g, 20)
    barra((0, .07, 0), (0, .13, 0), .035, vd, g, 20)
    barra((0, .13, 0), (0, .21, 0), .02, vd, g, 16)
    barra((0, .2, 0), (0, .225, 0), .024, liso((.8, .1, .08), .4), g, 16)
    mover(g, [(11.0, (0, 0, math.radians(-2000))), (15.0, (0, 0, 0))], 'rotation_euler')
    mostrar(g, [(11, 21.66)])
    for i, (x, y, gi, t) in enumerate(((-2.75, 11.95, 20, 24.5), (-2.3, 12.5, -35, 24.85), (-1.9, 12.15, 10, 25.2), (-1.45, 12.6, -15, 25.55), (-.6, 12.45, 40, 25.9), (-2.4, 13.4, 70, 26.1), (-1.08, 12.95, 0, 26.35))):
        celular((x, y, F + .04), gi, t)
    # passos no corredor: contraluz da rua, robôs entrando
    contra = K.lampada('SPOT', (2.62, 4.3, 2.0), 0, (1, .45, .3), (2.62, 15, .6), .05, 50, nome='contraluz')
    K.energia(contra, [(0, 0), (28.2, 1500), (30.84, 500), (34.82, 0)])
    for i, (x, atraso) in enumerate(((2.24, 0), (3.02, .45))):
        r = R.criar(f'robo_corredor_{i}', (x, 6, F), 1.86, vira=180, aparece=[(28.2, 30.84)])
        mover(r['raiz'], [(27.9, (x, 6.5 - atraso, F)), (31.1, (x, 13.2 - atraso, F))], linear=True)
        R.andar(r, 27.9, 31.1, .66, 1.0, fase=i * .5)
        R.pose(r, 28, cabeca=(6, 0, 0), queixo=(4, 0, 0))
        R.pose(r, 29.4, cabeca=(6, 0, 14 - 28 * i))
        R.pose(r, 30.3, cabeca=(10, 0, -8 + 16 * i), queixo=(12, 0, 0))
    # a sombra deles cresce na parede do corredor (é o que a frase cita): o mesmo robô, achatado e preto
    breu = liso((.004, .003, .006), 1)
    for i, (y, atraso) in enumerate(((10.2, 0), (9.0, .2))):
        r = R.criar(f'sombra_{i}', (3.555 - i * .004, y, F), 1.85, vira=215, luz_olhos=0)
        for o in r['raiz'].children_recursive:
            o.visible_shadow = False
            for m in getattr(o, 'material_slots', ()):
                m.link, m.material = 'OBJECT', breu
        mover(r['raiz'], [(28.0, (3.555 - i * .004, y, F)), (30.9, (3.555 - i * .004, y + 3.8, F))], linear=True)
        mover(r['raiz'], [(28.0, (.006, .42, .34)), (30.9, (.006, 1.25, .9))], 'scale')
        R.andar(r, 28.0, 31.0, .66, 1.1, fase=i * .5)
        mostrar(r['raiz'], [(28.2, 30.84)])
    # a porta voa
    p = K.vazio('porta_da_sala', (1.58, 12.95, F + 1.08))
    caixa('folha', (-.03, -.53, -1.07), (.03, .53, 1.07), liso((.36, .2, .1), .5), p)
    for z in (-.5, .5):
        caixa('almofada', (-.045, -.36, z - .36), (.045, .36, z + .36), liso((.28, .15, .07), .5), p, .01)
    esfera((-.07, .42, -.05), .045, liso((.8, .65, .25), .25, 1), p)
    tremor = [(30.9 + k * .09, (1.58 - (.05 if k % 2 else 0), 12.95, F + 1.08)) for k in range(8)]
    mover(p, [(0, (1.58, 12.95, F + 1.08))] + tremor + [(31.68, (1.58, 12.95, F + 1.08)), (32.35, (-3.1, 13.9, 1.75)), (32.9, (-4.2, 14.3, .5))])
    mover(p, [(0, (0, 0, 0)), (31.68, (0, 0, 0)), (32.35, (.5, -2.2, .9)), (32.9, (.6, -3.1, 1.2))], 'rotation_euler')
    rnd = random.Random(5)
    for _ in range(22):
        l = caixa('lasca', (-.02, -.02, -.1), (.02, .02, .1), liso((.45, .27, .14), .7))
        a = (1.5, 12.95 + rnd.uniform(-.4, .4), rnd.uniform(.4, 2.0))
        b = (rnd.uniform(-2.4, .6), 12.95 + rnd.uniform(-1.6, 1.6), rnd.uniform(.5, 2.2))
        mover(l, [(31.68, a), (32.1, b), (32.6, (b[0] - .5, b[1], F + .04))])
        mover(l, [(31.68, (0, 0, 0)), (32.6, (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 2))], 'rotation_euler')
        mostrar(l, [(31.68, 34.82)])
    # os robôs arrastam o Léo até o carro
    K.boneco('leo_susto', 'leo-sentado', .95, (-.45, 13.0, F + .03), aparece=[(30.84, 32.72)], caras=[(30.84, 'assustado')], sombra_luz=lz)
    b = R.criar('robo_puxa', (3, 13, F), 1.86, vira=-90, aparece=[(31.75, 34.82)])
    mover(b['raiz'], [(31.75, (2.7, 13.1, F)), (32.55, (.45, 13.45, F)), (32.95, (.4, 13.45, F)), (33.6, (1.6, 13.0, F)), (33.95, (2.9, 11.3, F)), (34.35, (2.95, 7.8, F)), (34.75, (2.5, 4.1, F))])
    R.andar(b, 31.75, 32.5, .5, 1.1, bracos=False)
    R.pose(b, 32.65, coxa_e=(-18, 0, 0), coxa_d=(14, 0, 0), joelho_e=(26, 0, 0), joelho_d=(10, 0, 0), pe_e=(-8, 0, 0), pe_d=(-20, 0, 0), tronco=(24, 0, 0))
    R.andar(b, 33.0, 34.8, .5, 1.1, bracos=False, fase=.25)
    for t, a, c in ((31.75, 10, -20), (32.2, -30, -50), (32.6, -72, -14), (33.0, -60, -40), (33.5, 46, -18), (34.8, 52, -12)):
        R.pose(b, t, ombro_d=(a, 0, 12), cotovelo_d=(c, 0, 0), ombro_e=(-a * .5, 0, -12), cotovelo_e=(-35, 0, 0))
    R.girar(b, [(31.75, -84), (32.95, -84), (33.35, 70), (33.75, 40), (34.1, 2), (34.8, -10)])
    R.pose(b, 32.0, cabeca=(0, 0, 0), queixo=(4, 0, 0))
    R.pose(b, 32.6, cabeca=(14, 0, 0), queixo=(16, 0, 0))
    R.pose(b, 33.2, cabeca=(0, 0, 20), queixo=(3, 0, 0))
    leo = K.boneco('leo_arrastado', 'leo-arrastado', 1.45, (0, 13, F), aparece=[(32.72, 34.82)], sombra_luz=lz)
    mover(leo, [(32.72, (-.35, 12.75, F)), (33.0, (-.3, 12.72, F)), (33.62, (1.15, 12.75, F + .08)), (34.0, (2.2, 11.6, F)), (34.4, (2.2, 8.2, F + .1)), (34.62, (2.6, 5.0, .6)), (34.84, (3.1, 2.9, .45))])
    b = R.criar('robo_abre', (3, 13, F), 1.9, vira=-90, aparece=[(31.75, 34.82)])
    mover(b['raiz'], [(31.75, (2.6, 12.6, F)), (32.5, (1.0, 12.35, F)), (33.0, (1.05, 12.4, F)), (33.45, (2.4, 12.5, F)), (34.2, (2.6, 6.6, F)), (34.75, (1.3, 4.1, F))])
    R.andar(b, 31.75, 32.5, .5, 1.1)
    R.pose(b, 32.65, coxa_e=(0, 0, 0), coxa_d=(0, 0, 0), joelho_e=(4, 0, 0), joelho_d=(4, 0, 0), pe_e=(0, 0, 0), pe_d=(0, 0, 0), tronco=(3, 0, 10))
    R.andar(b, 33.05, 34.8, .5, 1.1)
    R.girar(b, [(31.75, -86), (32.9, -70), (33.3, 60), (33.7, 6), (34.2, 0), (34.75, -25)])
    for t, g in ((31.75, 0), (32.4, 24), (32.75, -24), (33.1, 0)):
        R.pose(b, t, cabeca=(4, 0, g), queixo=(5, 0, 0))
    # dentro do carro
    for i, y in enumerate((-.38, .38)):
        r = R.criar(f'robo_carro_{i}', (.02, y, .03), 1.22, segue, vira=90, aparece=[(34.8, 63)], luz_olhos=.5)
        R.sentar(r)
        R.vivo(r, 34.6 + i * .2, 37.2, i * .5, .45, .6)
        R.pose(r, 37.75, cabeca=(0, 0, -10), tronco=(0, 0, 0))
        R.pose(r, 38.05, cabeca=(0, 0, -72 if not i else 20), tronco=(0, 0, -18 if not i else 0), queixo=(8, 0, 0))
        R.vivo(r, 55.0 + i * .2, 57.3, i * .5, .5, .5)
        R.pose(r, 57.6, cabeca=(0, 0, 0), tronco=(0, 0, 0))
        R.pose(r, 57.75, cabeca=(10, 0, (24, -24)[i]), tronco=(6, 0, 0), queixo=(8, 0, 0))
        R.pose(r, 59.9, cabeca=(10, 0, (20, -20)[i]), tronco=(6, 0, 0), queixo=(2, 0, 0))
        R.pose(r, 60.3, cabeca=(4, 0, (60, 40)[i]), tronco=(10, 0, (8, 10)[i]), queixo=(10, 0, 0))
    K.boneco('leo_carro_a', 'leo-em-pe', 1.3, (.78, -.32, .07), segue, .35, aparece=[(34.8, 39.3)], caras=[(34.8, 'assustado'), (35.5, 'confuso')])
    K.boneco('leo_carro_b', 'leo-em-pe', 1.3, (.78, 0, 0), segue, .35, aparece=[(55.1, 63)], caras=[(55.1, 'confuso'), (57.1, 'assustado')])
    # o avatar do El Gato parado na calçada, batendo o taco na mão; some no fim
    av = tora3d.criar('avatar_rua', (9.95, 3.85, F), 1.72, vira=-8, aparece=[(54, 62.05)])
    for k in range(7):
        tora3d.maos(av, 58.6 + k * .28, 'reza', esfrega=.025 if k % 2 else -.025)
    for b in (60.72, 61.08, 61.44):  # três palmas secas: tung, tung, tung
        tora3d.maos(av, b - .17, 'abre', dx=-.05)
        tora3d.maos(av, b, 'reza', dy=-.02)
        tora3d.maos(av, b + .07, 'reza')
        R.pose(av, b - .17, tronco=(-3, 0, 0))
        R.pose(av, b, tronco=(5, 0, 0))
    R.girar(av, [(54, -24), (60.5, -18), (61.4, 2), (63, 4)])
    for t0, x, z in ((58, 22, 0), (60.6, 22, 0), (60.7, 2, 1), (61.7, 2, 1), (61.8, 2, 8)):
        tora3d.olhar(av, t0, x, z)
    K.lampada('SPOT', (8.0, 1.9, 3.4), 190, (1, .76, .48), (9.95, 3.85, 1.2), .04, 50, alcance=7, nome='luz_do_avatar')
    K.lampada('POINT', (10.9, 4.9, 2.2), 26, (.45, .6, 1), tam=.1, alcance=4, nome='contraluz_do_avatar')

    # caixa de som na janela (cena 1) e os aparelhos gigantes da cena 13
    modelo('boombox', (-2.0, 8.93, 1.1), 0, 1.0)
    topo = (66, 10, 26.5)
    ap = [(-14, 11, 'cel'), (-11, -11, 'boombox'), (0, 12.6, 'alarm'), (3, -11, 'cel'), (14, 11, 'boombox'), (17, -11, 'alarm'), (-28, 11, 'alarm'), (-25, -11, 'cel')]
    for i, (x, y, tipo) in enumerate(ap):
        z = 6.9
        if tipo == 'cel':
            p = K.vazio('aparelho', (x, y, z))
            caixa('corpo', (-.75, -.07, -1.4), (.75, .07, 1.4), liso((.02, .02, .025), .3), p, .06)
            placa('tela', 1.3, 2.6, K.imagem('pecas/tela-olho.png', .9), (0, -.08, 0), pai=p)
            p.rotation_euler.z = math.radians(-70)
        elif tipo == 'boombox':
            p = modelo('boombox', (x, y, z - 1), -70, 4.6)
        else:
            p = modelo('alarm_clock_01', (x, y, z - 1.1), -70, 14)
        mostrar(p, [(50, 55.25)])
        ondas(x, y, z + .2, 50.0 + (i * .37) % 1.5, topo)
    return {'segue': segue}


OLHO_ROBO, OLHO_CAM = [.06, -.46, 1.214], [.06, -.495, 1.214]  # o olho do robô do carro em 38,9 s (medido na cena)
TOMADAS_CIDADE = [
    {'nome': '01', 'ini': 0, 'fim': 5.42, 'passa': 'fusao', 'lente': 26,
     'camera': [[-.5, [5.700, 1.748, 1.800]], [0, [5.695, 1.744, 1.802]], [.5, [5.665, 1.718, 1.80]], [1.3, [5.585, 1.650, 1.785]], [1.75, [4.85, .75, 1.62]], [2.25, [3.6, -1.5, 1.35]], [3.6, [-2.0, -4.3, 3.0]], [6.6, [-8.2, -5.6, 5.4]]], 'gira': [[-.5, 9], [.5, 7], [1.3, -7], [2.1, 5], [3.6, -2], [6.6, 3]],
     'alvo': [[-.5, [5.97, 1.975, 1.842]], [.5, [5.965, 1.98, 1.838]], [.95, [5.935, 2.005, 1.825]], [1.3, [5.935, 2.005, 1.815]], [2.25, [6.5, 1.8, 1.25]], [3.6, [5.7, 3.2, 1.1]], [6.6, [5.4, 3.4, 1.0]]]},
    {'nome': '03', 'ini': 11.44, 'fim': 20.72, 'passa': 'corte', 'lente': 24,
     'camera': [[10.8, [-3.3, 11.2, 2.6]], [13.2, [-2.8, 10.7, 1.9]], [15.6, [-.9, 11.1, 1.15]], [18.2, [-1.0, 12.2, .9]], [21.4, [-1.75, 12.95, .78]]],
     'alvo': [[10.8, [-1.7, 13.0, .15]], [14.0, [-1.7, 13.1, .2]], [15.9, [-1.7, 14.1, .72]], [21.4, [-1.7, 14.15, .85]]]},
    {'nome': '05', 'ini': 20.72, 'fim': 21.66, 'passa': 'corte', 'lente': 24,
     'camera': [[20.4, [-2.0, 13.2, .78]], [22.0, [-1.5, 13.5, .92]]], 'alvo': [[20.4, [-1.7, 14.15, .86]], [22.0, [-1.7, 14.15, .85]]]},
    {'nome': '06', 'ini': 21.66, 'fim': 28.26, 'passa': 'corte', 'lente': 24,
     'camera': [[21.4, [-1.6, 12.5, .95]], [22.3, [-1.1, 10.4, 1.5]], [23.6, [-2.4, 10.2, 1.1]], [24.9, [-3.0, 11.3, .62]], [26.5, [-1.75, 11.95, .48]], [28.8, [-1.0, 12.55, .42]]],
     'alvo': [[21.4, [-1.7, 14.1, .75]], [23.3, [-1.7, 13.6, .5]], [24.6, [-2.2, 12.5, .12]], [26.3, [-1.2, 12.85, .14]], [28.8, [-1.07, 13.0, .14]]]},
    {'nome': '08', 'ini': 28.26, 'fim': 30.84, 'passa': 'corte', 'lente': 24,
     'camera': [[27.6, [2.2, 16.4, 0.34]], [31.4, [2.5, 15.6, 0.46]]],
     'alvo': [[27.6, [2.95, 9.6, 1.25]], [31.4, [2.95, 10.5, 1.35]]]},
    {'nome': '09', 'ini': 30.84, 'fim': 34.82, 'passa': 'corte', 'lente': 22,
     'camera': [[30.4, [-2.9, 12.0, 1.0]], [32.6, [-2.3, 12.3, 1.2]], [33.4, [-.9, 12.7, 1.35]], [33.95, [1.5, 12.95, 1.4]], [34.25, [2.5, 12.1, 1.4]], [34.65, [2.6, 9.4, 1.45]], [35.2, [2.6, 7.0, 1.6]]],
     'alvo': [[30.4, [1.6, 12.95, 1.15]], [33.3, [1.5, 12.95, 1.0]], [33.85, [2.8, 11.6, 1.0]], [34.15, [2.6, 7.0, .95]], [35.2, [2.5, 2.6, .85]]]},
    {'nome': '10', 'ini': 34.82, 'fim': 38.92, 'passa': 'corte', 'lente': 26, 'pai': 'segue',
     'camera': [[34.3, [4.6, -4.4, 2.0]], [36.2, [2.2, -3.0, 1.3]], [37.6, [.95, -1.6, 1.06]], [38.35, [.06, -1.3, 1.19]], [38.95, OLHO_CAM]],
     'alvo': [[34.3, [0, 0, .7]], [36.0, [.74, -.3, .95]], [37.6, [.78, -.32, .97]], [38.3, OLHO_ROBO], [39.5, OLHO_ROBO]]},
    {'nome': '13', 'ini': 50.34, 'fim': 55.22, 'passa': 'corte', 'lente': 24,
     'camera': [[49.6, [-40, -18, 27]], [52.6, [-12, -9, 25]], [56.0, [22, 3, 25]]], 'alvo': [[49.6, [-6, 2, 1]], [52.6, [34, 5, 1]], [55.4, [66, 10, 21]]]},
    {'nome': '14', 'ini': 55.22, 'fim': 62.5, 'passa': 'fim', 'lente': 24, 'pai': 'segue',
     'camera': [[54.7, [-1.75, .25, 1.3]], [57.4, [-1.2, -.1, 1.2]], [59.3, [-.85, -.05, 1.12]], [60.5, [.3, .16, 1.12]], [63.2, [.6, .42, 1.13]]],
     'alvo': [[54.7, [.7, 0, .95]], [57.4, [.3, .05, 1.0]], [59.2, [-.2, .36, 1.07]], [60.4, [.6, 2.0, 1.2]], [63.2, [1.1, 2.0, 1.28]]]},
]


# ====================================================== ESCOLA
def escola():
    K.ceu('lilienstein', .55, 100)
    par, faixa, teto = liso((.86, .82, .66), .9), liso((.25, .52, .50), .8), T.placas((.78, .77, .72), 1.2, .6, 'z', .6, 0.0, False)
    piso = textura('floor_tiles_06', 2.4, (.95, .92, .85), .6)
    L, Y1, H = 1.9, 24, 3.1
    caixa('piso', (-L, -4, -.1), (L, Y1, 0), piso)
    caixa('teto', (-L, -4, H), (L, Y1, H + .1), teto)
    for s in (-1, 1):
        a, b = sorted((s * L, s * (L + .15)))
        caixa('parede', (a, -4, 0), (b, Y1, H), par)
        a, b = sorted((s * L, s * (L - .012)))
        caixa('barrado', (a, -4, 0), (b, Y1, 1.15), faixa)
    caixa('fundo', (-L, -4.1, 0), (L, -4, H), par)
    fim = caixa('fundo', (-L, Y1, 0), (L, Y1 + .15, H), par)
    K.furar(fim, [caixa('c', (-.95, Y1 - 1, 0), (.95, Y1 + 1, 2.5), faixa)])
    caixa('patio', (-30, Y1, -.1), (30, Y1 + 40, -.01), textura('leafy_grass', 3, (.7, .9, .6)))
    for x in (-.95, -.03, .89):
        caixa('porta', (x, Y1 + .05, 0), (x + .06, Y1 + .1, 2.5), faixa)
    caixa('porta', (-.95, Y1 + .05, 1.0), (.95, Y1 + .1, 1.08), faixa)
    # armários (com um vão para o cartaz à direita)
    cores = [(.12, .30, .52), (.14, .36, .60)]
    metal = liso((.6, .6, .62), .35, 1)
    for s in (-1, 1):
        for i in range(44):
            y = 1.0 + i * .46
            if (s == 1 and 7.2 < y < 9.3) or 13.6 < y < 15.4:
                continue
            m = liso(cores[(i + (s > 0)) % 2], .45, .3)
            xf = s * (L - .42)
            a, b = sorted((xf, s * L))
            caixa('armario', (a, y, .08), (b, y + .44, 1.98), m, None, .012)
            a, b = sorted((xf - s * .012, xf))
            for k in range(4):
                caixa('fresta', (a, y + .1, 1.62 + k * .06), (b, y + .34, 1.64 + k * .06), liso((.03, .08, .16), .6))
            a, b = sorted((xf - s * .03, xf))
            caixa('trinco', (a, y + .35, 1.0), (b, y + .385, 1.14), metal)
    for s in (-1, 1):  # portas de sala
        a, b = sorted((s * L, s * (L - .05)))
        caixa('porta_sala', (a, 14.0, 0), (b, 15.0, 2.15), liso((.45, .25, .12), .5))
        caixa('visor', (a - .004, 14.35, 1.35), (b + .004, 14.65, 1.85), brilho((.8, .9, 1), 1.2))
    placa('cartaz', 1.50, 1.40, K.imagem('pecas/cartaz-foto.png', .16), (L - .03, 8.35, 1.58), (0, 0, math.radians(-90)))
    modelo('wall_clock', (-L + .02, 14.5, 2.5), 90, 1.6)
    modelo('fire_alarm', (L - .02, 10, 2.45), -90, 1.6)
    modelo('potted_plant_01', (-1.5, 23.2, 0), 0)
    for y in range(1, 24, 4):
        caixa('luminaria', (-.6, y, H - .06), (.6, y + .34, H - .01), brilho((1, .97, .9), 5), None, .01)
        K.lampada('AREA', (0, y + .17, H - .1), 24, (1, .96, .88), (0, y + .17, 0), 1.0, alcance=9)
    K.lampada('SUN', (0, 40, 20), 3.0, (1, .9, .72), (-3, 14, 0), .03, nome='sol')
    # sol de lado, cortado em faixas pelas janelas que ficam atrás da câmera
    T.recorte((-1.2, -3.2, 2.9), (.5, 12, .4), 14000, (1, .86, .62), [], [(-9, 1.9, 9, .9, .7), (-1.9, -6, -.6, 6, .34), (1.1, -6, 2.4, 6, .34)], 60)
    T.sonda((0, 11, 1.5), 8)
    lz = K.vazio('lz', (0, 22, 3))
    K.boneco('leo_escola', 'leo-em-pe', 1.5, (.05, 12.6, 0), caras=[(0, 'confiante'), (9.7, 'nervoso')], sombra_luz=lz)
    for n, (x, y) in (('aluno-1', (-.78, 11.4)), ('aluno-2', (.85, 11.0))):
        b = K.boneco(n, n, 1.55, (x * .85, y + .3, 0), sombra_luz=lz)
        for t in (7.9, 10.0):
            mover(b, [(t, (x * .85, y + .3, 0)), (t + .15, (x * .85, y + .3, .09)), (t + .32, (x * .85, y + .3, 0))])
    return {}


TOMADAS_ESCOLA = [
    {'nome': '02', 'ini': 5.42, 'fim': 11.44, 'passa': 'fusao', 'lente': 24,
     'camera': [[4.6, [-.95, .2, 1.95]], [6.6, [-.75, 4.6, 1.75]], [8.4, [.45, 7.6, 1.45]], [12.6, [-.2, 11.1, 1.15]]],
     'alvo': [[4.6, [.3, 6.5, 1.5]], [6.5, [1.5, 8.6, 1.6]], [8.4, [.3, 12.0, 1.25]], [12.6, [.05, 12.6, 1.15]]]}]


# ====================================================== SALA DAS TELAS
def telas():
    K.ceu(None, .02, cor=(.2, .3, .6))
    esc = liso((.035, .04, .055), .55)
    caixa('piso', (-6, -6, -.1), (6, 5, 0), liso((.03, .035, .05), .5))
    caixa('fundo', (-6, 4.6, 0), (6, 5, 6), esc)
    for s in (-1, 1):
        a, b = sorted((s * 5, s * 5.2))
        caixa('lado', (a, -6, 0), (b, 5, 6), esc)
    caixa('teto', (-6, -6, 5.2), (6, 5, 5.4), esc)
    r = random.Random(3)
    tons = [(.1, .55, 1), (.1, .9, .8), (.25, .4, 1), (.6, .3, 1)]
    ms = []
    for i in range(6):  # telas com barras e pontos que mudam (sem texto)
        ms.append([K.brilho(tons[r.randrange(4)], f, True) for f in (.10, 2.2)])
    for lin in range(4):
        for col in range(7):
            x, z = -4.2 + col * 1.4, .75 + lin * 1.1
            if 2 <= col <= 4 and 1 <= lin <= 2:
                continue
            fundo, barra_ = r.choice(ms)
            caixa('moldura', (x - .64, 4.36, z - .47), (x + .64, 4.6, z + .47), liso((.012, .012, .016), .35), None, .03)
            caixa('tela', (x - .58, 4.34, z - .41), (x + .58, 4.37, z + .41), fundo)
            tipo = r.randrange(3)
            for k in range(7):
                if tipo == 0:
                    b = caixa('b', (-.05, 0, 0), (.05, .01, .6), barra_)
                    b.location = (x - .45 + k * .15, 4.325, z - .33)
                    mover(b, [(38 + j * .5, (1, 1, r.uniform(.15, 1))) for j in range(15)], 'scale')
                elif tipo == 1:
                    caixa('b', (x - .5, 4.325, z + .28 - k * .1), (x - .5 + r.uniform(.2, .95), 4.335, z + .31 - k * .1), barra_)
                else:
                    esfera((x + r.uniform(-.45, .45), 4.33, z + r.uniform(-.3, .3)), .03, barra_, None, 10)
    # tela grande com as duas IAs: duas esferas de luz, sem nome nem logo
    caixa('moldura', (-2.1, 4.2, 1.35), (2.1, 4.5, 3.5), liso((.012, .012, .016), .3), None, .05)
    caixa('tela', (-2.0, 4.17, 1.45), (2.0, 4.21, 3.4), brilho((.04, .09, .25), .5))
    for s, cor, fim in ((-1, (.15, .5, 1), 99), (1, (1, .45, .12), 43.35)):
        m = K.brilho(cor, 6, True)
        o = esfera((s * .98, 2.45, 1.55), .17, m, None, 40)
        mover(o, [(38 + k * .6, (1 + (.08 if k % 2 else 0),) * 3) for k in range(13)], 'scale')
        an = K.rosca((s * .98, 2.45, 1.55), .26, .011, m, None, (math.radians(90), 0, 0))
        mover(an, [(38, (math.radians(70), 0, 0)), (46, (math.radians(110), 0, 9))], 'rotation_euler')
        luz = K.lampada('POINT', (s * .98, 2.2, 1.6), 34, cor, tam=.4, alcance=9)
        if s > 0:
            K.forca(m, [(0, 6), (43.0, .5), (43.1, 6), (43.2, .3), (43.28, 4), (fim, .0)])
            K.energia(luz, [(0, 34), (43.0, 3), (43.1, 34), (43.2, 2), (43.28, 20), (fim, 0)])
    raio = barra((-.82, 2.45, 1.55), (.82, 2.45, 1.55), .02, brilho((.6, .85, 1), 14))
    mostrar(raio, [(42.9, 43.35)])
    # o olho vermelho por onde a câmera sai (continua o olho do robô da cena 10)
    esfera((0, 4.0, 3.22), .07, brilho((1, .03, .03), 9), None, 24)
    modelo('metal_office_desk', (0, 2.3, 0), 0, 1.15)
    modelo('classic_laptop', (-.85, 2.3, .91), 10, .8)
    modelo('boombox', (.9, 2.35, .91), -15, .8)
    for s in (-1, 1):
        for k in range(5):
            caixa('servidor', (s * 4.2 - .4, -3 + k * 1.2, 0), (s * 4.2 + .4, -2 + k * 1.2, 2.3), liso((.02, .022, .03), .4), None, .03)
            for j in range(9):
                esfera((s * 3.79, -2.85 + k * 1.2 + (j % 3) * .3, .5 + j * .19), .018, brilho(r.choice(((1, .05, .05), (.1, 1, .4), (.1, .5, 1))), 8), None, 8)
    K.lampada('AREA', (0, 3.9, 2.4), 60, (.3, .5, 1), (0, 0, .8), 3.2, alcance=12)
    K.lampada('AREA', (2.5, -3, 4.5), 160, (.6, .5, 1), (0, 1, 1), 1.5, alcance=12)
    # covil do El Gato: as fotos dele, inteiras, no telão; o avatar (tora com taco) na mesa, de costas, e vira no fim
    for x, w, h, f in ((-1.34, .92, 1.412, 'foto3'), (0, 1.56, 1.349, 'foto1'), (1.34, .92, 1.429, 'foto4')):
        caixa('moldura_foto', (x - w / 2 - .035, 4.08, 2.42 - h / 2 - .035), (x + w / 2 + .035, 4.12, 2.42 + h / 2 + .035), liso((.02, .02, .025), .3, .6), None, .015)
        placa('foto', w, h, K.imagem(f'pecas/covil-{f}.png', .92), (x, 4.07, 2.42))
    K.lampada('AREA', (0, 3.7, 2.4), 45, (1, .85, .75), (0, 0, 1), 1.6, alcance=8)
    av = tora3d.criar('avatar', (.05, 1.25, 0), 1.72, vira=180)
    R.girar(av, [(38, 174), (42.45, 186), (42.85, 26), (43.05, 12), (46, 18)])
    for k in range(13):  # esfrega as mãos, tramando, olhando as telas
        t0 = 38.6 + k * .3
        tora3d.maos(av, t0, 'reza', esfrega=.028 if k % 2 else -.028)
        R.pose(av, t0, tronco=(4 + 2 * (k % 2), 0, (5, 1, -5, -2)[k % 4]))
    tora3d.maos(av, 42.6, 'reza')
    tora3d.maos(av, 42.9, 'abre')
    tora3d.maos(av, 43.02, 'abre', dx=.03)
    tora3d.maos(av, 43.12, 'reza', dy=-.03)  # bate palma: a IA laranja apaga
    tora3d.maos(av, 43.24, 'reza', dz=-.012)
    for k in range(6):
        tora3d.maos(av, 43.5 + k * .26, 'reza', esfrega=.022 if k % 2 else -.022)
    for t0, g in ((42.6, (3, 0, 0)), (42.95, (-6, 0, 0)), (43.12, (7, 0, 0)), (43.35, (3, 0, 0)), (45, (6, 0, -3))):
        R.pose(av, t0, tronco=g)
    for t0, x, z, tt in ((42.8, 0, 0, 0), (43.1, 0, 2, 0), (43.5, 0, 2, 0), (43.58, 20, 2, 0), (43.95, 20, 2, 0), (44.03, -3, 3, -3), (45, -3, 3, -3)):
        tora3d.olhar(av, t0, x, z, tt)
    K.lampada('SPOT', (-1.3, -2.4, 2.6), 260, (1, .80, .58), (0, 1.25, 1.1), .03, 45, alcance=7, nome='luz_do_avatar')
    T.recorte((2.6, -2.6, 4.4), (-.3, 2.6, .2), 420, (.75, .7, 1), [], [(-9, .9, 9, .2, .25), (-1.2, -5, -.6, 5, .2), (1.0, -5, 1.6, 5, .2)], 60)
    T.sonda((0, 1, 2), 6)
    return {}


TOMADAS_TELAS = [
    {'nome': '11', 'ini': 38.92, 'fim': 44.18, 'passa': 'fusao', 'lente': 24,
     'camera': [[38.85, [0, 3.905, 3.22]], [39.6, [.2, 2.9, 3.0]], [41.2, [1.3, -1.6, 1.95]], [42.9, [.3, -2.5, 1.65]], [43.6, [-.1, -1.2, 1.45]], [45.4, [-.35, -.75, 1.42]]],
     'alvo': [[38.85, [0, 4.0, 3.22]], [39.7, [0, 4.0, 3.1]], [41.2, [0, 2.6, 1.8]], [42.9, [.05, 2.6, 1.75]], [43.6, [.05, 1.6, 1.42]], [45.4, [.05, 1.5, 1.42]]]}]


# ====================================================== PLANETA
def planeta():
    K.ceu_de_noite((.012, .016, .05), (.006, .008, .03), (.03, .04, .07), 1.4)
    m, n, l, b = K._base('terra')
    co, t = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexImage')
    t.image = K.bpy.data.images.load(K.os.path.join(K.REC, 'terra.jpg'))
    t.projection = 'SPHERE'
    l.new(co.outputs['Object'], t.inputs['Vector'])
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .65
    p = esfera((0, 0, 0), 2, m, None, 96)
    mover(p, [(43.5, (math.radians(12), 0, math.radians(150))), (51, (math.radians(12), 0, math.radians(250)))], 'rotation_euler', True)
    # atmosfera: casca que só aparece na borda
    a, n, l, b = K._base('ar')
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = .25
    rp = n.new('ShaderNodeMapRange')
    rp.inputs['From Min'].default_value, rp.inputs['From Max'].default_value = .0, 1.0
    rp.inputs['To Max'].default_value = .55
    l.new(lw.outputs['Facing'], rp.inputs['Value'])
    l.new(rp.outputs['Result'], b.inputs['Alpha'])
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (.2, .5, 1, 1), 1.3
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    a.surface_render_method = 'BLENDED'
    esfera((0, 0, 0), 2.07, a, None, 96).visible_shadow = False
    K.lampada('SUN', (-6, -8, 4), 4.2, (1, .95, .88), (0, 0, 0), .01)
    K.lampada('SUN', (6, 4, 2), .5, (.4, .55, 1), (0, 0, 0), .01)
    # radar: argolas e um leque vermelho girando
    v = brilho((1, .05, .04), 5)
    for ra in (2.5, 2.9, 3.3):
        K.rosca((0, 0, 0), ra, .010, v)
    g = K.vazio('radar')
    N = 26
    for i in range(N):
        x0, x1 = -i * math.radians(2.2), -(i + 1) * math.radians(2.2)
        mm, nn, ll, bb = K._base('leque')
        bb.inputs['Base Color'].default_value = (0, 0, 0, 1)
        bb.inputs['Emission Color'].default_value, bb.inputs['Emission Strength'].default_value = (1, .05, .04, 1), 2.6
        bb.inputs['Alpha'].default_value = .55 * (1 - i / N) ** 1.5
        mm.surface_render_method = 'BLENDED'
        o = K.malha('leque', [(2.1 * math.cos(x0), 2.1 * math.sin(x0), 0), (3.3 * math.cos(x0), 3.3 * math.sin(x0), 0), (3.3 * math.cos(x1), 3.3 * math.sin(x1), 0), (2.1 * math.cos(x1), 2.1 * math.sin(x1), 0)], [(0, 1, 2, 3)], mm, g)
        o.visible_shadow = False
    barra((2.05, 0, 0), (3.3, 0, 0), .014, brilho((1, .2, .15), 12), g)
    mover(g, [(43.5, (0, 0, 0)), (51, (0, 0, math.radians(1000)))], 'rotation_euler', True)
    for i in range(6):  # robôs em volta
        e = K.vazio('orbita')
        inc = (-1) ** i * (12 + i * 6)
        ini = i * 60
        mover(e, [(43.5, (math.radians(inc), 0, math.radians(ini))), (51, (math.radians(inc), 0, math.radians(ini + 130)))], 'rotation_euler', True)
        r = R.criar(f'robo_orbita_{i}', (2.75 + (i % 2) * .25, 0, -.5), 1.05, e, vira=100, luz_olhos=0)
        R.pose(r, -9, coxa_e=(16, 0, 0), coxa_d=(30, 0, 0), joelho_e=(34, 0, 0), joelho_d=(58, 0, 0), ombro_e=(-24, 0, -24), ombro_d=(-46, 0, 20), cotovelo_e=(-30, 0, 0), cotovelo_d=(-50, 0, 0), tronco=(12, 0, 0))
        R.vivo(r, 44 + i * .1, 49.0, i * .17, .45)
        for k in range(5):  # "escutam tudo": a cabeça vai de um lado ao outro
            R.pose(r, 49.1 + k * .3, cabeca=(0, 0, 44 if (k + i) % 2 else -44))
    for i in range(14):  # pontos que acendem no planeta
        r = random.Random(i)
        u, w = r.uniform(0, 6.28), r.uniform(-.8, .9)
        o = esfera((2.02 * math.cos(u) * math.cos(w), 2.02 * math.sin(u) * math.cos(w), 2.02 * math.sin(w)), .03, brilho((1, .1, .06), 12), p, 10)
        t0 = 44 + r.uniform(0, 5)
        mostrar(o, [(t0, 52)])
    return {}


TOMADAS_PLANETA = [
    {'nome': '12', 'ini': 44.18, 'fim': 50.34, 'passa': 'fusao', 'lente': 26,
     'camera': [[43.2, [-5.5, -8.5, 2.6]], [47.2, [-.3, -8.2, 1.5]], [51.6, [3.0, -4.6, .9]]], 'alvo': [[43.2, [0, 0, 0]], [47.2, [0, 0, 0]], [51.6, [.5, 0, .3]]]}]

LUGARES = {'cidade': (cidade, TOMADAS_CIDADE, .35), 'escola': (escola, TOMADAS_ESCOLA, 0.0), 'telas': (telas, TOMADAS_TELAS, .2), 'planeta': (planeta, TOMADAS_PLANETA, 0.0)}
