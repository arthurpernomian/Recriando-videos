"""Monta no Blender uma cena do formato da aula 01 (cenário 3D + bonecos-cartão + voo de câmera) a partir de um JSON.

Uso (Blender 5.x):
  blender -b --factory-startup -P montar_cena.py -- cena.json PASTA_RECURSOS PASTA_SAIDA [opções]
    --tomada A|B     renderiza só essa tomada (sem isso, todas)
    --quadros 1,60   só esses quadros (teste); --escala 50 (% do tamanho); --sem-render (só salva o .blend)

Para outro roteiro, mude o cena.json: móveis, bonecos (PNG transparente), pulos, e o caminho da câmera e do alvo
([segundo, [x, y, z]]). Unidades em metros; a sala olha para +Y (a janela redonda fica na parede do fundo).
"""
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument('cena')
p.add_argument('recursos')
p.add_argument('saida')
p.add_argument('--tomada')
p.add_argument('--quadros')
p.add_argument('--escala', type=int, default=100)
p.add_argument('--sem-render', action='store_true')
A = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
CFG = json.load(open(A.cena, encoding='utf-8'))
REC, SAIDA = os.path.abspath(A.recursos), os.path.abspath(A.saida)
V = CFG['video']
QPS = V['qps']

bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context
S = C.scene


def quadro(t):
    return t * QPS + 1


# ---------- materiais ----------
def mat_textura(nome, escala):
    """Textura do Poly Haven projetada em caixa, em metros (não precisa de UV)."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    co, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / escala,) * 3
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    for chave in ('diff', 'rough', 'nor'):
        t = n.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(REC, 'texturas', nome, f'{chave}.jpg'))
        t.projection, t.projection_blend = 'BOX', 0.1
        l.new(mp.outputs['Vector'], t.inputs['Vector'])
        if chave == 'diff':
            l.new(t.outputs['Color'], b.inputs['Base Color'])
            continue
        t.image.colorspace_settings.name = 'Non-Color'
        if chave == 'rough':
            l.new(t.outputs['Color'], b.inputs['Roughness'])
        else:
            nm = n.new('ShaderNodeNormalMap')
            nm.inputs['Strength'].default_value = 0.5
            l.new(t.outputs['Color'], nm.inputs['Color'])
            l.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_liso(nome, cor, rug=0.5):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*cor, 1)
    b.inputs['Roughness'].default_value = rug
    return m


# ---------- cenário ----------
def caixa(nome, a, b, mat):
    me = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bm.transform(Matrix.Translation((Vector(a) + Vector(b)) / 2) @ Matrix.Diagonal((*(Vector(b) - Vector(a)), 1)))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nome, me)
    S.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def furar(parede, cortador):
    mod = parede.modifiers.new('furo', 'BOOLEAN')
    mod.object, mod.operation, mod.solver = cortador, 'DIFFERENCE', 'EXACT'
    cortador.hide_render = True
    cortador.display_type = 'WIRE'


def sala():
    r = CFG['sala']
    (x0, x1), (y0, y1), h, e = r['x'], r['y'], r['altura'], 0.15
    piso, deck = mat_textura('herringbone_parquet', 2), mat_textura('wood_floor_deck', 2)
    parede, teto = mat_liso('parede', r['cor_parede'], 0.9), mat_liso('teto', r['cor_teto'], 0.9)
    moldura = mat_liso('moldura', (0.12, 0.07, 0.04), 0.35)
    caixa('piso', (x0 - e, y0 - e, -0.1), (x1 + e, y1 + e, 0), piso)
    caixa('teto', (x0 - e, y0 - e, h), (x1 + e, y1 + e, h + 0.1), teto)
    caixa('parede_sul', (x0 - e, y0 - e, 0), (x1 + e, y0, h), parede)
    caixa('parede_leste', (x1, y0, 0), (x1 + e, y1, h), parede)
    norte = caixa('parede_norte', (x0 - e, y1, 0), (x1 + e, y1 + e, h), parede)
    oeste = caixa('parede_oeste', (x0 - e, y0, 0), (x0, y1, h), parede)
    caixa('deck', (x0 - 2, y1 + e, -0.1), (x1 + 2, y1 + 6, 0), deck)
    for a, b in (((x0, y1 - .02, 0), (x1, y1, .12)), ((x1 - .02, y0, 0), (x1, y1, .12)), ((x0, y0, 0), (x0 + .02, y1, .12))):
        caixa('rodape', a, b, moldura)
    j = r['janela_redonda']
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=j['raio'], depth=1, location=(j['x'], y1, j['z']), rotation=(math.pi / 2, 0, 0))
    furar(norte, C.object)
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=20, major_radius=j['raio'], minor_radius=0.06,
                                     location=(j['x'], y1 + e / 2, j['z']), rotation=(math.pi / 2, 0, 0))
    C.object.scale.z = 2.2
    C.object.data.materials.append(moldura)
    bpy.ops.object.shade_smooth()
    k = r['janela_lateral']
    (ya, yb), (za, zb) = k['y'], k['z']
    furar(oeste, caixa('corte_lateral', (x0 - 1, ya, za), (x0 + 1, yb, zb), None))
    f = 0.06
    for a, b in (((ya - f, za - f), (yb + f, za)), ((ya - f, zb), (yb + f, zb + f)), ((ya - f, za), (ya, zb)), ((yb, za), (yb + f, zb)),
                 (((ya + yb) / 2 - f / 2, za), ((ya + yb) / 2 + f / 2, zb))):
        caixa('caixilho', (x0 - e, *a), (x0 + 0.03, *b), moldura)


def moveis():
    for i, m in enumerate(CFG['moveis']):
        if m.get('pular'):
            continue
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(REC, 'modelos', m['modelo'], m['modelo'] + '.gltf'))
        pai = bpy.data.objects.new(f'{m["modelo"]}_{i}', None)
        S.collection.objects.link(pai)
        for o in set(bpy.data.objects) - antes - {pai}:
            if o.parent is None:
                o.parent = pai
        pai.location = m['pos']
        pai.rotation_euler.z = math.radians(m.get('giro', 0))


# ---------- bonecos-cartão ----------
def bonecos(olho):
    for b in CFG['bonecos']:
        img = bpy.data.images.load(os.path.join(REC, 'bonecos', b['imagem']))
        h = b['altura']
        w = h * img.size[0] / img.size[1]
        me = bpy.data.meshes.new(b['nome'])
        me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for lo, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lo.uv = c
        o = bpy.data.objects.new(b['nome'], me)
        S.collection.objects.link(o)
        m = bpy.data.materials.new(b['nome'])
        m.use_nodes = True
        m.surface_render_method = 'DITHERED'  # recorte certo e sombra no formato do boneco
        n, l = m.node_tree.nodes, m.node_tree.links
        p_ = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
        t = n.new('ShaderNodeTexImage')
        t.image = img
        l.new(t.outputs['Color'], p_.inputs['Base Color'])
        l.new(t.outputs['Alpha'], p_.inputs['Alpha'])
        l.new(t.outputs['Color'], p_.inputs['Emission Color'])
        p_.inputs['Emission Strength'].default_value = 0.22  # um pouco de luz própria, para o desenho não apagar na sombra
        p_.inputs['Roughness'].default_value = 1
        p_.inputs['Specular IOR Level'].default_value = 0
        me.materials.append(m)
        o.location = b['pos']
        # vira para a câmera girando só em pé: o "Track To" puro deitaria o cartão quando a câmera sobe
        c = o.constraints.new('LOCKED_TRACK')
        c.target, c.track_axis, c.lock_axis = olho, 'TRACK_NEGATIVE_Y', 'LOCK_Z'
        sombra_contato(b)
        z = b['pos'][2]
        for tp in b.get('pulos_s', []):
            for dt, dz, sz in ((0, 0, 1), (.1, 0, .9), (.27, .14, 1.06), (.43, 0, .92), (.55, 0, 1)):
                o.location.z = z + dz
                o.scale = (2 - sz, 1, sz)
                o.keyframe_insert('location', index=2, frame=quadro(tp + dt))
                o.keyframe_insert('scale', frame=quadro(tp + dt))


def sombra_contato(b):
    """Mancha macia no chão, debaixo dos pés: o cartão é fino e quase não faz sombra quando a luz vem de lado."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(b['pos'][0], b['pos'][1], b['pos'][2] + 0.004))
    o = C.object
    o.name, o.scale = 'sombra_' + b['nome'], (b['altura'] * 0.62, b['altura'] * 0.36, 1)
    o.visible_shadow = False
    m = mat_liso(o.name, (0.02, 0.012, 0.01), 1)
    m.surface_render_method = 'BLENDED'
    n, l = m.node_tree.nodes, m.node_tree.links
    co, gr, mp, ct = (n.new(x) for x in ('ShaderNodeTexCoord', 'ShaderNodeTexGradient', 'ShaderNodeMapping', 'ShaderNodeMapRange'))
    mp.inputs['Scale'].default_value = (2, 2, 2)
    gr.gradient_type = 'SPHERICAL'
    ct.inputs['To Max'].default_value = 0.9
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], gr.inputs['Vector'])
    l.new(gr.outputs['Fac'], ct.inputs['Value'])
    l.new(ct.outputs['Result'], next(x for x in n if x.type == 'BSDF_PRINCIPLED').inputs['Alpha'])
    o.data.materials.append(m)


# ---------- luz ----------
def luz():
    L = CFG['luz']
    w = bpy.data.worlds.new('mundo')
    S.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    co, mp, en = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment')
    en.image = bpy.data.images.load(os.path.join(REC, 'hdris', L['hdri'], L['hdri'] + '.hdr'))
    mp.inputs['Rotation'].default_value[2] = math.radians(L['giro_graus'])
    bg = next(x for x in n if x.type == 'BACKGROUND')
    bg.inputs['Strength'].default_value = L['forca']
    l.new(co.outputs['Generated'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], en.inputs['Vector'])
    l.new(en.outputs['Color'], bg.inputs['Color'])
    w.sun_threshold = 0  # o sol é a lâmpada abaixo, para a sombra sair firme; evita contar duas vezes
    az, al = math.radians(L['sol_azimute']), math.radians(L['sol_altura'])
    para_sol = Vector((math.cos(al) * math.cos(az), math.cos(al) * math.sin(az), math.sin(al)))
    sol = bpy.data.lights.new('sol', 'SUN')
    sol.energy, sol.angle, sol.color = L['sol_forca'], math.radians(1.5), (1, .86, .68)
    o = bpy.data.objects.new('sol', sol)
    o.rotation_euler = para_sol.to_track_quat('Z', 'Y').to_euler()
    S.collection.objects.link(o)
    for nome, pos, alvo, tam, en_, cor in (('enchimento', (-1.6, -2.6, 2.8), (-0.3, 1.0, 0.5), 0.6, 110, (1, .93, .85)),
                                           ('teto', (0, 1.2, 2.9), (0, 1.2, 0), 3.0, 45, (1, .9, .78))):
        a = bpy.data.lights.new(nome, 'AREA')
        a.energy, a.size, a.color = en_, tam, cor
        o = bpy.data.objects.new(nome, a)
        o.location = pos
        o.rotation_euler = (Vector(pos) - Vector(alvo)).to_track_quat('Z', 'Y').to_euler()
        S.collection.objects.link(o)


# ---------- câmeras ----------
def cameras():
    for t in CFG['tomadas']:
        alvo = bpy.data.objects.new('alvo_' + t['nome'], None)
        cam = bpy.data.objects.new('cam_' + t['nome'], bpy.data.cameras.new('cam_' + t['nome']))
        cam.data.lens, cam.data.clip_start = t['lente'], 0.02
        for o, chaves in ((cam, t['camera']), (alvo, t['alvo'])):
            S.collection.objects.link(o)
            for seg, pos in chaves:  # chaves em Bézier com alça automática: acelera e freia sozinho
                o.location = pos
                o.keyframe_insert('location', frame=quadro(seg))
        c = cam.constraints.new('TRACK_TO')
        c.target, c.track_axis, c.up_axis = alvo, 'TRACK_NEGATIVE_Z', 'UP_Y'


def preparar_render():
    r = S.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y, r.resolution_percentage = V['largura'], V['altura'], A.escala
    r.fps = QPS
    r.use_motion_blur, r.motion_blur_shutter = True, V['obturador']
    S.eevee.taa_render_samples = V['amostras']
    S.eevee.use_raytracing = True
    S.eevee.use_shadows = True
    S.view_settings.view_transform = 'Khronos PBR Neutral'  # o AgX desbota a cor chapada dos bonecos
    S.view_settings.exposure = CFG['luz']['exposicao']
    r.image_settings.file_format = 'PNG'
    S.frame_start, S.frame_end = 1, round(V['duracao_s'] * QPS)


def main():
    olho = bpy.data.objects.new('olho_dos_bonecos', None)
    S.collection.objects.link(olho)
    seguir = olho.constraints.new('COPY_LOCATION')
    sala()
    moveis()
    bonecos(olho)
    luz()
    cameras()
    preparar_render()
    os.makedirs(SAIDA, exist_ok=True)
    S.camera = seguir.target = bpy.data.objects['cam_' + CFG['tomadas'][0]['nome']]
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, 'prototipo.blend'), compress=True)
    if A.sem_render:
        return
    escolhidos = [int(x) for x in A.quadros.split(',')] if A.quadros else None
    tempos = []
    for t in CFG['tomadas']:
        if A.tomada and t['nome'] != A.tomada:
            continue
        S.camera = seguir.target = bpy.data.objects['cam_' + t['nome']]  # os bonecos olham para a câmera desta tomada
        ini, fim = round(quadro(t['ini_s'])), round(quadro(t['fim_s'])) - 1
        for n, f in enumerate(range(ini, fim + 1), 1):
            if escolhidos and f not in escolhidos:
                continue
            S.frame_set(f)
            S.render.filepath = os.path.join(SAIDA, t['nome'], f'{n:04d}.png')
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            tempos.append(time.time() - t0)
    if tempos:
        o = sorted(tempos)
        r = {'quadros': len(o), 'mediana_s': round(o[len(o) // 2], 3), 'media_s': round(sum(o) / len(o), 3),
             'maximo_s': round(o[-1], 3), 'total_s': round(sum(o), 1), 'escala': A.escala}
        json.dump(r, open(os.path.join(SAIDA, 'tempos.json'), 'w'), indent=1)
        print('TEMPOS', r)


main()
