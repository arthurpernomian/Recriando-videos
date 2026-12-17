"""Foto de perfil em 3D: boneco quase caindo de um prédio muito alto, pendurado na placa SE INSCREVE.
blender -b --factory-startup -P cena.py -- ../el-gato/recursos SAIDA.png MAOX MAOY [LADO] [AMOSTRAS]"""
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'el-gato'))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import kit as K  # noqa: E402
import materiais as T  # noqa: E402
import mundo  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
REC, SAIDA, MX, MY = a[0], os.path.abspath(a[1]), float(a[2]), float(a[3])
LADO, AM = int(a[4]) if len(a) > 4 else 720, int(a[5]) if len(a) > 5 else 32
K.iniciar(REC)
R = random.Random(5)
ALT = 130  # altura do telhado, em metros
NEVOA = (.36, .62, .95)


def nevoa(m, ini=35, fim=330, maximo=.62):
    """Ar entre a câmera e a cidade: quanto mais longe, mais azul. É o que mostra que o prédio é alto."""
    n, l = m.node_tree.nodes, m.node_tree.links
    sai = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    de = sai.inputs['Surface'].links[0].from_socket
    d, r, e, mx = n.new('ShaderNodeCameraData'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeEmission'), n.new('ShaderNodeMixShader')
    for k, v in (('From Min', ini), ('From Max', fim), ('To Min', 0), ('To Max', maximo)):
        r.inputs[k].default_value = v
    e.inputs['Color'].default_value = (*NEVOA, 1)
    l.new(d.outputs['View Distance'], r.inputs['Value'])
    l.new(r.outputs[0], mx.inputs[0])
    l.new(de, mx.inputs[1])
    l.new(e.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], sai.inputs['Surface'])
    return m


def fachada(cor, eixo, jan=(.10, .20, .32), w=2.6, h=3.3):
    s = T.Nos('fachada')
    u, v = s.uv(eixo)
    u, v = s.soma(u, 500), s.soma(v, 500)
    du, dv, sorte = T._borda(s, u, v, w, h)
    j = s.menor(s.degrau(du, .42, .47), s.degrau(dv, .62, .68))
    vidro = s.cor(s.degrau(sorte, .72, .78), s.cor(sorte, jan, tuple(min(1, q * 2.4) for q in jan)), (1.0, .80, .45))
    parede = s.cor(1.0, cor, s.cinza(s.soma(.78, s.vezes(s.ruido(.35, 5), .42))), 'MULTIPLY')
    faixa = s.degrau(dv, .05, .09)
    parede = s.cor(faixa, tuple(q * .6 for q in cor), parede)
    return s.fim(s.cor(j, parede, vidro), s.degrau(j, 0, 1, .8, .14), s.vezes(j, -1.0), .12)


CORES = [(.80, .42, .26), (.86, .74, .52), (.62, .30, .24), (.42, .54, .66), (.90, .86, .78), (.30, .44, .50), (.82, .60, .34)]
PARES = [(nevoa(fachada(c, 'x')), nevoa(fachada(c, 'y'))) for c in CORES]
TETO = [nevoa(T.vivo(K.liso(c, .9))) for c in ((.46, .45, .44), (.56, .40, .33), (.36, .40, .44))]
APAR = nevoa(T.vivo(K.liso((.72, .74, .76), .5, .3)))


def predio(x0, x1, y0, y1, z0, z1, i):
    o = K.caixa('predio', (x0, y0, z0), (x1, y1, z1), PARES[i][0])
    o.data.materials.append(PARES[i][1])
    o.data.materials.append(TETO[i % 3])
    for p in o.data.polygons:
        p.material_index = 2 if abs(p.normal.z) > .5 else 0 if abs(p.normal.x) > .5 else 1
    for b in (((x0, y0), (x1, y0 + .4)), ((x0, y1 - .4), (x1, y1)), ((x0, y0), (x0 + .4, y1)), ((x1 - .4, y0), (x1, y1))):  # mureta
        K.caixa('mureta', (*b[0], z1), (*b[1], z1 + .9), APAR)
    for _ in range(3):
        x, y, t = R.uniform(x0 + 2, x1 - 4), R.uniform(y0 + 2, y1 - 4), R.uniform(1.2, 2.6)
        K.caixa('aparelho', (x, y, z1), (x + t, y + t, z1 + t * .8), APAR)


# ---------- cidade lá embaixo
rua = nevoa(T.vivo(K.liso((.085, .09, .10), .9)))
calc = nevoa(T.vivo(K.liso((.52, .50, .47), .9)))
branco, verde = nevoa(K.liso((.9, .9, .86), .8)), [nevoa(T.vivo(K.liso(c, .9))) for c in ((.10, .30, .08), (.20, .42, .08))]
carros = [nevoa(K.liso(c, .3, 0, .6)) for c in ((.8, .06, .05), (.95, .72, .05), (.9, .9, .92), (.05, .22, .7), (.03, .03, .04))]
K.caixa('chao', (-700, -300, -1), (700, 900, 0), rua)
Q, S = 34, 15  # quarteirão e rua
for i in range(-9, 10):
    for j in range(-3, 15):
        x0, y0 = i * (Q + S) + 6, j * (Q + S) - 12
        K.caixa('calcada', (x0, y0, 0), (x0 + Q, y0 + Q, .25), calc)
        if i == -1 and j in (0,):
            continue  # o nosso prédio
        if i in (0, 1) and j == 1:  # praça
            K.caixa('grama', (x0 + 2, y0 + 2, .25), (x0 + Q - 2, y0 + Q - 2, .35), verde[1])
            K.caixa('caminho', (x0 + Q / 2 - 1.4, y0 + 2, .3), (x0 + Q / 2 + 1.4, y0 + Q - 2, .4), calc)
            for _ in range(44):
                mundo.arvore(x0 + R.uniform(4, Q - 4), y0 + R.uniform(4, Q - 4), R.uniform(3.2, 5.6), R.randrange(900))
            continue
        perto = abs(i) <= 1 and j <= 2
        for kx in (0, 1):
            for ky in (0, 1):
                h = R.uniform(14, 46) if perto else R.uniform(22, 88)
                ax, ay = x0 + 2 + kx * 15.5, y0 + 2 + ky * 15.5
                predio(ax, ax + 14.5, ay, ay + 14.5, .25, h, R.randrange(len(CORES)))
        for e in range(4):
            mundo.arvore(x0 + Q - .9, y0 + 4 + e * 8.5, 3.8, R.randrange(900)) if abs(i) < 3 and j < 4 else None
for i in range(-5, 6):  # faixas e carros
    x = i * (Q + S) + 6 - S / 2
    for k in range(-20, 80):
        K.caixa('faixa', (x - .15, k * 7, .01), (x + .15, k * 7 + 3.4, .03), branco)
    for k in range(34):
        s_ = R.choice((-1, 1))
        y = R.uniform(-60, 330)
        m = R.choice(carros)
        K.caixa('carro', (x + s_ * 3.4 - 1, y, .4), (x + s_ * 3.4 + 1, y + 4.4, 1.2), m, None, .25)
        K.caixa('carro', (x + s_ * 3.4 - .85, y + 1.1, 1.2), (x + s_ * 3.4 + .85, y + 3.3, 1.75), carros[4], None, .2)
        K.caixa('carro', (x + s_ * 3.4 - .68, y + 1.45, 1.6), (x + s_ * 3.4 + .68, y + 2.95, 1.82), m, None, .08)
for j in range(-1, 8):
    y = j * (Q + S) - 12 - S / 2
    for k in range(-30, 40):
        K.caixa('faixa', (k * 7, y - .15, .01), (k * 7 + 3.4, y + .15, .03), branco)

# ---------- câmera: lá do alto, olhando para baixo
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
K.ligar(cam)
cam.data.sensor_width, cam.data.angle = 36, math.radians(52)
cam.location = (0, -2.5, ALT + 3.2)
cam.rotation_euler = Euler((math.radians(90 - 57), 0, 0))
cam.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-7), 3, 'Z')).to_euler()
bpy.context.scene.camera = cam
cam.data.clip_end = 2000

# ---------- o nosso prédio, à esquerda
X1 = -2.35
tijolo = K.textura('red_brick_03', 2.4, (1.9, 1.45, 1.05))
pedra = T.vivo(K.liso((.74, .69, .60), .75))
esquadria = T.vivo(K.liso((.10, .11, .13), .35, .7))
vidro = K.liso((.16, .23, .30), .03, 1.0)
K.caixa('miolo', (X1 - 30, -14, 0), (X1 - .5, 9.5, ALT), K.liso((.1, .1, .12), .9))
JL, JH, VL, VH = 2.6, 3.3, 1.55, 2.05  # passo e tamanho das janelas
cols_ = [-14 + JL * (i + .5) for i in range(9)]
for i in range(10):  # colunas de tijolo entre as janelas
    ya = -14 if i == 0 else cols_[i - 1] + VL / 2
    yb = 9.5 if i == 9 else cols_[i] - VL / 2
    K.caixa('pilar', (X1 - .5, ya, 0), (X1, yb, ALT), tijolo, None, .02)
for k in range(int(ALT / JH) + 1):
    z0 = ALT - .9 - JH * k
    if z0 < 4:
        break
    for yc in cols_:
        a_, b_ = yc - VL / 2, yc + VL / 2
        zt, zb = z0, z0 - VH
        if not k:
            K.caixa('parede', (X1 - .5, a_, z0), (X1 - .03, b_, ALT), tijolo)
        K.caixa('vidro', (X1 - .34, a_, zb), (X1 - .30, b_, zt), vidro)
        if k < 14:
            for q0, q1 in (((a_, zb), (a_ + .07, zt)), ((b_ - .07, zb), (b_, zt)), ((a_, zb), (b_, zb + .07)), ((a_, zt - .07), (b_, zt)), ((yc - .03, zb), (yc + .03, zt)), ((a_, zb + 1.3), (b_, zb + 1.36))):
                K.caixa('esquadria', (X1 - .31, q0[0], q0[1]), (X1 - .22, q1[0], q1[1]), esquadria)
        K.caixa('peitoril', (X1 - .32, a_ - .12, zb - .14), (X1 + .16, b_ + .12, zb), pedra, None, .02)
        K.caixa('parede', (X1 - .5, a_, z0 - JH), (X1 - .03, b_, zb - .14), tijolo)
    if k % 4 == 0:
        K.caixa('cornija', (X1 - .3, -14.1, z0 + .10), (X1 + .12, 9.6, z0 + .34), pedra, None, .03)
K.caixa('beiral', (X1 - .8, -14.3, ALT - .35), (X1 + .42, 9.8, ALT + .1), pedra, None, .05)
for yc in (cols_[5], cols_[7]):  # ar-condicionado em 2 janelas
    for zz in (ALT - 7.6, ALT - 17.5):
        K.caixa('ar', (X1 - .1, yc - .45, zz), (X1 + .5, yc + .45, zz + .6), T.vivo(K.liso((.82, .82, .80), .4, .3)), None, .04)

# ---------- plano do boneco e da placa, de frente para a câmera
D = 5.0
MEIA = D * math.tan(cam.data.angle / 2)
U = 2 * MEIA / 1740  # metros por unidade do boneco: 1740 unidades cabem no quadro
CX, CY = 1035, 806    # ponto da tela do boneco que fica no meio da foto
palco = K.vazio('palco')
palco.parent = cam


def P(x, y, z=0.0):
    """Ponto da tela do boneco -> câmera. z positivo = mais longe."""
    return Vector(((x - CX) * U, -(y - CY) * U, -(D + z)))


W, H = 1900, 2080
PASSO = 3


def volume(nome, frente):
    """Malha com a altura do arquivo .npy: volume de verdade, com sombra e brilho próprios."""
    alt = np.load(os.path.join(AQUI, 'saida', nome + '.npy'))
    m, n, l, b = K._base(nome)
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(AQUI, 'saida', nome + '.png'))
    bw, bu, r = n.new('ShaderNodeRGBToBW'), n.new('ShaderNodeBump'), n.new('ShaderNodeMapRange')
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    l.new(t.outputs['Alpha'], b.inputs['Alpha'])
    l.new(t.outputs['Color'], bw.inputs['Color'])
    l.new(bw.outputs[0], bu.inputs['Height'])
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .45, .012
    l.new(bu.outputs[0], b.inputs['Normal'])
    l.new(bw.outputs[0], r.inputs['Value'])  # preto = borracha brilhante; tecido e cabelo = fosco
    for k, v in (('From Min', .02), ('From Max', .10), ('To Min', .26), ('To Max', .62)):
        r.inputs[k].default_value = v
    l.new(r.outputs[0], b.inputs['Roughness'])
    e = n.new('ShaderNodeMapRange')  # brilho forte só no preto; rosto e cabelo quase sem reflexo
    for k, v in (('From Min', .02), ('From Max', .10), ('To Min', .55), ('To Max', .03)):
        e.inputs[k].default_value = v
    l.new(bw.outputs[0], e.inputs['Value'])
    l.new(e.outputs[0], b.inputs['Specular IOR Level'])
    cols, lins = W // PASSO + 1, H // PASSO + 1
    vs, uvs, y, z, ant = [], [], 0.0, 0.0, 0.0
    for i in range(lins):  # do pescoço para baixo dobra para longe: os pés ficam caindo no vazio
        v = i * PASSO
        g = math.radians(50) * min(1, max(0, (v - 1150) / 260))
        y += (v - ant) * math.cos(g)
        z += (v - ant) * math.sin(g) * U
        ant = v
        for j in range(cols):
            h = float(alt[min(H - 1, v), min(W - 1, j * PASSO)]) * U + frente
            vs.append(P(j * PASSO, y - h / U * math.sin(g), z - h * math.cos(g)))
            uvs.append((j * PASSO / W, 1 - v / H))
    fs = []
    for i in range(lins - 1):
        for j in range(cols - 1):
            q = (i * cols + j, (i + 1) * cols + j, (i + 1) * cols + j + 1, i * cols + j + 1)
            if alt[max(0, (i - 2) * PASSO):(i + 4) * PASSO, max(0, (j - 2) * PASSO):(j + 4) * PASSO].max() > 0:
                fs.append(q)
    me = bpy.data.meshes.new(nome)
    me.from_pydata(vs, [], fs)
    uv = me.uv_layers.new().data
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            uv[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(m)
    return K.ligar(bpy.data.objects.new(nome, me), palco)


volume('corpo', 0)
volume('cabeca', .20)

# placa: eixo X = direita da câmera, Z = para cima da câmera, -Y = para a câmera
LP, AP = 1040 * U, 470 * U
GR = math.radians(-6)
pl = K.vazio('placa', P(MX - 250, MY - 262, .10), palco)
pl.rotation_euler = (Matrix.Rotation(GR, 3, 'Z') @ Matrix.Rotation(math.radians(-90), 3, 'X')).to_euler()
verm = T.vivo(K.liso((.72, .012, .012), .28, 0, 1.0))
bran = T.vivo(K.liso((.93, .92, .88), .3, 0, .6))
aco = T.vivo(K.liso((.80, .81, .83), .22, 1.0))
ferro = T.vivo(K.liso((.16, .17, .19), .4, .8))
K.caixa('moldura', (-LP / 2, 0, -AP / 2), (LP / 2, .16, AP / 2), aco, pl, .05)
K.caixa('fundo', (-LP / 2 + .085, -.025, -AP / 2 + .085), (LP / 2 - .085, .1, AP / 2 - .085), verm, pl, .03)
fonte = bpy.data.fonts.load(os.path.join(AQUI, '..', 'som', 'fontes', 'Montserrat-Black.ttf'))
for txt, larg, zc in (('SE', .28, .17), ('INSCREVE', .84, -.21)):
    c = bpy.data.curves.new(txt, 'FONT')
    c.body, c.font, c.extrude, c.bevel_depth, c.align_x = txt, fonte, .06, .012, 'CENTER'
    o = K.ligar(bpy.data.objects.new(txt, c), pl)
    c.materials.append(bran)
    bpy.context.view_layer.update()
    e = larg * LP / o.dimensions.x
    alt = o.dimensions.y * e
    o.scale = (e, e, 1)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (0, -.05, zc * AP - alt / 2)
for q in (-1, 1):
    for w in (-1, 1):
        K.esfera((q * (LP / 2 - .05), -.005, w * (AP / 2 - .05)), .022, ferro, pl)
# viga que sai do prédio; a corrente da esquerda segura, a da direita arrebentou
viga_z = AP / 2 + .30
Mi = (Matrix.LocRotScale(pl.location, pl.rotation_euler, None))
Mc = Matrix.LocRotScale(cam.location, cam.rotation_euler, None)


def mundo(x, y, z):
    return Mc @ Mi @ Vector((x, y, z))


e1, e2 = mundo(-LP / 2 + .12, .08, AP / 2), mundo(LP / 2 - .12, .08, AP / 2)
v1 = mundo(-LP / 2 + .12, .08, viga_z)
dir_ = (mundo(LP / 2 + .1, .08, viga_z + .22) - v1)
K.barra(v1 - dir_ * 1.2, v1 + dir_, .06, ferro, None, 14)


def corrente(p0, p1):
    p0, p1 = Vector(p0), Vector(p1)
    k = max(2, round((p1 - p0).length / .055))
    for i in range(k):
        o = K.rosca(p0.lerp(p1, (i + .5) / k), .034, .010, ferro)
        o.rotation_euler = ((p1 - p0).to_track_quat('X', 'Y').to_matrix() @ Matrix.Rotation(math.radians(90 * (i % 2)), 3, 'X')).to_euler()


corrente(e1, v1)
corrente(v1 + dir_ * .88, v1 + dir_ * .88 + Vector((.06, -.02, -.16)))
corrente(e2, e2 + (e2 - e1).normalized() * .16 + Vector((0, 0, .05)))

# ---------- luz: céu de verdade (HDRI) para os reflexos + sol duro de fim de tarde; render com luz física (Cycles)
K.ceu('lilienstein', 1.0, 120)
K.lampada('SUN', (0, 0, 0), 5.2, (1, .84, .62), tuple(Vector((-.62, .42, -.66))), .012)
lz = K.lampada('AREA', (0, 0, 0), 70, (1, .95, .88), None, 2.5)  # luz suave de frente: rosto e roupa sempre legíveis
lz.parent, lz.location = cam, (1.2, .6, -1.2)
K.preparar_render(LADO, LADO, 16, 0)
s = bpy.context.scene
s.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'
pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
s.cycles.device = 'GPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.denoiser = AM, True, 'OPENIMAGEDENOISE'
s.cycles.transparent_max_bounces = 24
cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, D - .15, 1.6
s.render.use_motion_blur = False
s.frame_set(1)
s.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
print('PRONTO', SAIDA)
