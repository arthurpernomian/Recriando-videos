"""Folhas 3D da biblioteca visual: superfícies, luz certa e errada, enquadramentos. Roda no Blender:
blender -b --factory-startup -P biblioteca_cena.py -- RECURSOS PASTA_DE_TRABALHO"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import kit as K  # noqa: E402
import materiais as T  # noqa: E402

REC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OUT = os.path.abspath(OUT)


def camera(pos, alvo, lente, gira=0):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    K.ligar(c)
    c.location, c.data.lens = pos, lente
    c.rotation_euler = ((Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ __import__('mathutils').Matrix.Rotation(math.radians(gira), 4, 'Z')).to_euler()
    return c


def foto(nome, cam, w=405, h=720, f=20, n=48, exp=0.0):
    K.preparar_render(w, h, n, exp)
    s = bpy.context.scene
    s.camera = cam
    K.OLHO.location = cam.matrix_world.translation if cam.matrix_world.translation.length else cam.location
    s.frame_set(f)
    s.render.filepath = os.path.join(OUT, nome + '.png')
    bpy.ops.render.render(write_still=True)


def novo():
    K.iniciar(REC)
    K._mat.clear()
    K._modelos.clear()
    K.OLHO = K.vazio('olho')


# ---------- superfícies: uma placa inclinada e uma esfera de cada material, com luz rasante
novo()
K.ceu(None, .30, cor=(.30, .32, .38))
ms = [('placas (nave, porta)', T.placas((.10, .12, .17), .8, .6, 'y')), ('inox', T.placas((.55, .57, .6), .9, .9, 'y', .25, .9, False)), ('azulejo', T.placas((.62, .72, .74), .2, .2, 'y', .15, 0.0, False)),
      ('losangos (acolchoado)', T.losangos((.42, .30, .28), .2)), ('canelado', T.canelado((.22, .20, .19))), ('tecido', T.tecido((.05, .16, .55), .42)),
      ('marmore', T.marmore(.4)), ('bolinhas (borracha)', T.bolinhas((.66, .62, .53), .1)), ('carpete', T.carpete((.08, .10, .34), (.45, .55, .95)))]
for i, (n, m) in enumerate(ms):
    x, z = i % 3 * 1.5, -(i // 3) * 1.5
    if i < 6:
        K.caixa('amostra', (x - .7, 0, z - .7), (x + .7, .1, z + .7), m, None, .01)
    else:
        o = K.caixa('amostra', (-.7, -.7, 0), (.7, .7, .1), m, None, .01)
        o.location, o.rotation_euler = (x, .05, z), (math.radians(90), 0, 0)
    K.esfera((x + .42, -.16, z - .42), .2, m, None, 48)
K.lampada('SPOT', (-3.2, -2.6, 2.6), 1500, (1, .94, .85), (1.5, 0, -1.5), .02, 80)
K.lampada('AREA', (5, -3, -1), 90, (.5, .65, 1), (1.5, 0, -1.5), 2)
T.sonda((1.5, -1.2, -1.5), 5)
foto('superficies', camera((1.5, -9.2, -1.5), (1.5, 0, -1.5), 70), 1080, 1080)


# ---------- uma sala pequena: luz errada, luz certa e os enquadramentos
def sala(certa):
    novo()
    K.ceu(None, .42 if certa else 1.1, cor=(.20, .24, .36) if certa else (.6, .6, .62))
    lis = lambda c: T.vivo(K.liso(c, .5)) if certa else K.liso(c, .6)  # noqa: E731
    par = T.placas((.16, .24, .36), 1.0, .7, 'y') if certa else K.liso((.16, .24, .36), .7)
    piso = T.marmore(.5) if certa else K.liso((.45, .45, .48), .7)
    K.caixa('piso', (-3, -4, -.1), (3, 2, 0), piso)
    K.caixa('parede', (-3, 2, 0), (3, 2.1, 3.2), par)
    K.caixa('lado', (2.4, -4, 0), (2.5, 2, 3.2), T.placas((.16, .24, .36), 1.0, .7, 'x') if certa else par)
    if certa:
        K.caixa('teto', (-3, -1.4, 3.2), (3, 2.1, 3.3), T.placas((.16, .15, .15), .9, .9, 'z', .4, .2))
        K.caixa('viga', (-3, -.2, 2.95), (3, .05, 3.2), T.vivo(K.liso((.10, .12, .17), .4, .6)), None, .03)
    if certa:  # mesmo lugar, mas cheio
        K.modelo('wooden_bookshelf_worn', (1.5, 1.7, 0))
        K.modelo('potted_plant_01', (-1.75, 1.5, 0))
        K.modelo('wall_clock', (-1.0, 1.97, 2.2), 0, 1.4)
        K.modelo('modern_coffee_table_01', (1.35, .2, 0), 20)
        K.modelo('boombox', (1.35, .2, .42), -20, .8)
        K.barra((-3, 1.93, 1.0), (2.4, 1.93, 1.0), .03, lis((.5, .3, .12)))
    lz = K.vazio('lz', (-2.2, -2.6, 3.2))
    K.boneco('bib_manequim', 'leo-em-pe', 1.7, (-.35, .75, 0), sombra_luz=lz, luz=.55 if certa else .9)
    if certa:
        T.recorte((-2.2, -2.6, 3.2), (0, 1.4, .9), 1300, (1, .93, .80), [], [(-9, 1.5, 9, .9, .3), (-1.5, -5, -.7, 5, .16), (1.0, -5, 1.6, 5, .18)], 85)
        K.lampada('AREA', (2, -2.5, 2.6), 26, (.45, .6, 1), (0, 1, 1), 2)
        for x in (-1.4, .9):
            K.lampada('POINT', (x, 1.6, 2.75), 12, (1, .72, .42), tam=.05, alcance=3)
        T.sonda((0, -.2, 1.4), 5)
    else:
        K.lampada('AREA', (0, -3, 4), 350, (1, 1, 1), (0, 1, 1), 5)


sala(False)
foto('luz-errada', camera((0, -2.9, 1.35), (0, 1, 1.15), 24))
sala(True)
foto('luz-certa', camera((0, -2.9, 1.35), (0, 1, 1.15), 24))
foto('cam-lugar', camera((.5, -3.5, 2.0), (0, 1, 1.0), 20))
foto('cam-medio', camera((-.1, -1.7, 1.35), (-.2, 1, 1.15), 24, -4))
foto('cam-rosto', camera((-.75, -.42, 1.35), (-.33, .75, 1.38), 24, 5))
foto('cam-inclinada', camera((.9, -1.1, .75), (-.25, .9, 1.15), 22, -14))
