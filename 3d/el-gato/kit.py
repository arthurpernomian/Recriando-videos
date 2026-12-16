"""Peças reaproveitáveis do Blender (5.x): materiais, formas, móveis do Poly Haven, bonecos-cartão, câmera e render."""
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

QPS = 30
REC = ''
PECAS = {}
ATUA = {}  # bonecos por partes: nome -> {'ini', 'fim'} (quadros da sequência feita pelo atuar.py)
_mat, _modelos = {}, {}


def q(t):
    return t * QPS + 1


def iniciar(recursos):
    global REC
    REC = os.path.abspath(recursos)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PECAS.update(json.load(open(os.path.join(REC, 'pecas', 'pecas.json'))))
    a = os.path.join(REC, 'atuacao', 'atuacao.json')
    if os.path.exists(a):
        ATUA.update(json.load(open(a)))


def ligar(o, pai=None):
    bpy.context.scene.collection.objects.link(o)
    if pai:
        o.parent = pai
    return o


def vazio(nome, pos=(0, 0, 0), pai=None):
    o = bpy.data.objects.new(nome, None)
    o.location = pos
    return ligar(o, pai)


# ---------- materiais ----------
def _base(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')


def liso(cor, rug=0.6, metal=0.0, verniz=0.0, alfa=1.0):
    k = ('l', tuple(cor), rug, metal, verniz, alfa)
    if k not in _mat:
        m, n, l, b = _base('liso')
        b.inputs['Base Color'].default_value = (*cor, 1)
        b.inputs['Roughness'].default_value = rug
        b.inputs['Metallic'].default_value = metal
        b.inputs['Coat Weight'].default_value = verniz
        b.inputs['Coat Roughness'].default_value = 0.08
        if alfa < 1:
            b.inputs['Alpha'].default_value = alfa
            m.surface_render_method = 'BLENDED'
        _mat[k] = m
    return _mat[k]


def brilho(cor, forca=5.0, novo=False):
    if min(cor) < 0.35 * max(cor):
        forca = min(forca, 1.0)  # cor viva: acima disso o filtro do Blender puxa para o rosa/branco
    k = ('b', tuple(cor), forca)
    if novo or k not in _mat:
        m, n, l, b = _base('brilho')
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        b.inputs['Emission Color'].default_value = (*cor, 1)
        b.inputs['Emission Strength'].default_value = forca
        b.inputs['Specular IOR Level'].default_value = 0
        if novo:
            return m
        _mat[k] = m
    return _mat[k]


def forca(m, chaves):
    """Anima a força da luz própria de um material: [(segundo, força)], sem transição."""
    s = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    for t, v in chaves:
        s.default_value = v
        s.keyframe_insert('default_value', frame=q(t))
    constante(m.node_tree)


def textura(nome, metros=2.0, tinta=None, fosco=None):
    """Textura do Poly Haven projetada em caixa, em metros. `fosco` = rugosidade mínima (piso sem espelho)."""
    k = ('t', nome, metros, tinta, fosco)
    if k in _mat:
        return _mat[k]
    m, n, l, b = _base(nome)
    co, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / metros,) * 3
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    for chave in ('diff', 'rough', 'nor'):
        t = n.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(REC, 'texturas', nome, f'{chave}.jpg'), check_existing=True)
        t.projection, t.projection_blend = 'BOX', 0.1
        l.new(mp.outputs['Vector'], t.inputs['Vector'])
        saida = t.outputs['Color']
        if chave == 'diff':
            if tinta:
                mi = n.new('ShaderNodeMix')
                mi.data_type, mi.blend_type = 'RGBA', 'MULTIPLY'
                mi.inputs['Factor'].default_value = 1
                l.new(saida, mi.inputs['A'])
                mi.inputs['B'].default_value = (*tinta, 1)
                saida = mi.outputs['Result']
            l.new(saida, b.inputs['Base Color'])
            continue
        t.image.colorspace_settings.name = 'Non-Color'
        if chave == 'rough':
            if fosco:
                mx = n.new('ShaderNodeMath')
                mx.operation = 'MAXIMUM'
                mx.inputs[1].default_value = fosco
                l.new(saida, mx.inputs[0])
                saida = mx.outputs[0]
            l.new(saida, b.inputs['Roughness'])
        else:
            nm = n.new('ShaderNodeNormalMap')
            nm.inputs['Strength'].default_value = 0.6
            l.new(saida, nm.inputs['Color'])
            l.new(nm.outputs['Normal'], b.inputs['Normal'])
    _mat[k] = m
    return m


def imagem(caminho, luz=0.0, recorte=False):
    k = ('i', caminho, luz, recorte)
    if k in _mat:
        return _mat[k]
    m, n, l, b = _base(os.path.basename(caminho))
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(REC, caminho), check_existing=True)
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    l.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = luz
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    if recorte:
        l.new(t.outputs['Alpha'], b.inputs['Alpha'])
        m.surface_render_method = 'DITHERED'
    _mat[k] = m
    return m


def sequencia(nome, luz=0.0):
    """A atuação do boneco (recursos/atuacao/<nome>/0001.png...), com o número do arquivo igual ao quadro do vídeo."""
    k = ('s', nome, luz)
    if k in _mat:
        return _mat[k]
    m, n, l, b = _base('atua_' + nome)
    a, z = ATUA[nome]['ini'], ATUA[nome]['fim']
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(REC, 'atuacao', nome, f'{a:04d}.png'))
    t.image.source = 'SEQUENCE'
    u = t.image_user
    u.frame_duration, u.frame_start, u.frame_offset, u.use_auto_refresh = z - a + 1, a, a - 1, True
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    l.new(t.outputs['Color'], b.inputs['Emission Color'])
    cheio = n.new('ShaderNodeMapRange')  # a imagem do ChatGPT vem ~97% opaca: sem isto o fundo vaza em pontinhos
    cheio.inputs['From Max'].default_value = .90
    l.new(t.outputs['Alpha'], cheio.inputs['Value'])
    l.new(cheio.outputs[0], b.inputs['Alpha'])
    b.inputs['Emission Strength'].default_value = luz
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    if ATUA[nome].get('relevo'):  # o claro/escuro do desenho vira relevo, para receber a luz da cena
        pb, bu = n.new('ShaderNodeRGBToBW'), n.new('ShaderNodeBump')
        bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .55, .02
        l.new(t.outputs['Color'], pb.inputs['Color'])
        l.new(pb.outputs['Val'], bu.inputs['Height'])
        l.new(bu.outputs['Normal'], b.inputs['Normal'])
        b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = .7, .25
    m.surface_render_method = 'DITHERED'
    _mat[k] = m
    return m


# ---------- formas ----------
def malha(nome, v, f, mat=None, pai=None, suave=False):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = ligar(bpy.data.objects.new(nome, me), pai)
    if mat:
        me.materials.append(mat)
    if suave:
        for p in me.polygons:
            p.use_smooth = True
    return o


def chanfro(o, w, seg=3):
    m = o.modifiers.new('chanfro', 'BEVEL')
    m.width, m.segments, m.limit_method = w, seg, 'ANGLE'
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def caixa(nome, a, b, mat=None, pai=None, redondo=0.0):
    (x0, y0, z0), (x1, y1, z1) = a, b
    o = malha(nome, [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
              [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, pai)
    return chanfro(o, redondo) if redondo else o


def prisma(nome, perfil, eixo, a, b, mat=None, pai=None):
    """Perfil 2D esticado ao longo de um eixo. eixo 'y': perfil em (x, z); eixo 'x': perfil em (y, z)."""
    n = len(perfil)
    pt = (lambda p, e: (p[0], e, p[1])) if eixo == 'y' else (lambda p, e: (e, p[0], p[1]))
    v = [pt(p, a) for p in perfil] + [pt(p, b) for p in perfil]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return malha(nome, v, f, mat, pai)


def barra(a, b, r, mat, pai=None, lados=10):
    a, b = Vector(a), Vector(b)
    rot = (b - a).to_track_quat('Z', 'Y').to_matrix()
    c = [rot @ Vector((math.cos(i * 2 * math.pi / lados) * r, math.sin(i * 2 * math.pi / lados) * r, 0)) for i in range(lados)]
    v = [tuple(a + x) for x in c] + [tuple(b + x) for x in c]
    return malha('barra', v, [tuple(range(lados)), tuple(range(lados, 2 * lados))]
                 + [(i, (i + 1) % lados, lados + (i + 1) % lados, lados + i) for i in range(lados)], mat, pai)


def esfera(pos, r, mat, pai=None, seg=24):
    me = bpy.data.meshes.new('esfera')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new('esfera', me)
    o.location = pos
    return ligar(o, pai)


def rosca(pos, R, r, mat, pai=None, rot=(0, 0, 0)):
    N, M = 48, 10
    v = [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))
         for a in (i * 2 * math.pi / N for i in range(N)) for b in (j * 2 * math.pi / M for j in range(M))]
    f = [(i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(N) for j in range(M)]
    o = malha('rosca', v, f, mat, pai, True)
    o.location, o.rotation_euler = pos, rot
    return o


def placa(nome, w, h, mat, pos=(0, 0, 0), rot=(0, 0, 0), pai=None, base=False):
    """Retângulo com imagem, de frente para -Y. base=True: a origem fica embaixo."""
    z0 = 0 if base else -h / 2
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h)], [], [(0, 1, 2, 3)])
    for lo, c in zip(me.uv_layers.new().data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lo.uv = c
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    o.location, o.rotation_euler = pos, rot
    return ligar(o, pai)


def furar(o, cortes):
    """Tira da forma `o` uma lista de formas; a face do corte fica com o material de quem cortou."""
    col = bpy.data.collections.new('cortes_' + o.name)
    for c in cortes:
        for x in list(c.users_collection):
            x.objects.unlink(c)
        col.objects.link(c)
    bpy.context.scene.collection.children.link(col)
    col.hide_render = True
    for c in cortes:
        m = o.modifiers.new('furo', 'BOOLEAN')
        m.operation, m.solver, m.object = 'DIFFERENCE', 'EXACT', c
        m.material_mode = 'TRANSFER'
    return o


# ---------- modelos ----------
def modelo(nome, pos, giro=0, escala=1.0, pai=None, rot=None):
    if nome not in _modelos:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(REC, 'modelos', nome, nome + '.gltf'))
        col = bpy.data.collections.new('modelo_' + nome)
        for o in set(bpy.data.objects) - antes:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
        _modelos[nome] = col
    e = bpy.data.objects.new(nome, None)
    e.instance_type, e.instance_collection = 'COLLECTION', _modelos[nome]
    e.location, e.scale = pos, (escala,) * 3
    e.rotation_euler = rot or (0, 0, math.radians(giro))
    return ligar(e, pai)


# ---------- animação ----------
def curvas(dono):
    ad = dono.animation_data
    if not ad or not ad.action:
        return []
    return [fc for la in ad.action.layers for st in la.strips for cb in st.channelbags for fc in cb.fcurves if cb.slot == ad.action_slot]


def constante(dono):
    for fc in curvas(dono):
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'


def mover(o, chaves, prop='location', linear=False):
    """[(segundo, valor)] em Bézier com alça automática (acelera e freia sozinho)."""
    for t, v in chaves:
        setattr(o, prop, v)
        o.keyframe_insert(prop, frame=q(t))
    if linear:
        for fc in curvas(o):
            if fc.data_path == prop:
                for k in fc.keyframe_points:
                    k.interpolation = 'LINEAR'


def saltar(o, t, prop='location'):
    """A chave em t passa a segurar o valor até a próxima (troca de lugar no corte, sem deslizar)."""
    for fc in curvas(o):
        if fc.data_path == prop:
            for k in fc.keyframe_points:
                if abs(k.co.x - q(t)) < 0.01:
                    k.interpolation = 'CONSTANT'


def mostrar(o, intervalos):
    """Só aparece nos intervalos [(início, fim)], em segundos. Vale para todos os filhos."""
    for x in [o] + list(o.children_recursive):
        if x.get('cabeca_animada'):
            continue
        x.hide_render = True
        x.keyframe_insert('hide_render', frame=-200)
        for a, b in intervalos:
            for t, v in ((a, False), (b, True)):
                x.hide_render = v
                x.keyframe_insert('hide_render', frame=round(q(t)))


# ---------- bonecos-cartão ----------
RECUO = 260  # quanto o cartão da sombra fica atrás do da frente (aumente se a borda do boneco ficar com pontinhos pretos)
OLHO = None  # vazio que fica na câmera ativa; todos os cartões olham para ele


def boneco(nome, peca, altura, pos, pai=None, luz=0.25, caras=None, sol=None, aparece=None, sombra_luz=None):
    """Cartão com contorno que gira em pé para a câmera. `altura` = altura da peça inteira, em metros.

    caras = [(segundo, expressão)]: põe a peça leo-cab-<expressão> por cima da cabeça do corpo, uma por vez.
    sombra_luz = vazio na posição da luz: um 2º cartão, invisível para a câmera, vira para ela e faz a sombra com a
    forma do boneco (o cartão de frente para a câmera ficaria de lado para a luz, e a sombra viraria um risco).
    """
    w_px, h_px = PECAS[peca]['px']
    m = altura / h_px
    raiz = vazio(nome, pos, pai)
    giro = vazio(nome + '_giro', pai=raiz)
    c = giro.constraints.new('LOCKED_TRACK')
    c.target, c.track_axis, c.lock_axis = OLHO, 'TRACK_NEGATIVE_Y', 'LOCK_Z'
    if nome in ATUA:  # boneco por partes: tela de 1400 x 1560 com a base em y = 1330 (o atuar.py usa a mesma unidade das peças)
        lt, at, base = ATUA[nome].get('tela', (1400, 1560, 1330))
        caras, tam, pe = None, (lt * m, at * m), (0, 0, (h_px - base) * m)
        raiz['rosto'] = ((h_px - 225) * m, 265 * m * ATUA[nome].get('forte', 1))  # altura do rosto e meia largura com o cabelo (conferir_corte)
        frente, atras = sequencia(nome, luz), sequencia(nome, 0)
    else:
        tam, pe, frente, atras = (w_px * m, altura), (0, 0, 0), imagem(f'pecas/{peca}.png', luz, True), imagem(f'pecas/{peca}.png', 0, True)
    corpo = placa(nome + '_corpo', *tam, frente, pe, pai=giro, base=True)
    if sombra_luz:
        corpo.visible_shadow = False
        g2 = vazio(nome + '_giro_sombra', pai=raiz)
        c = g2.constraints.new('LOCKED_TRACK')
        c.target, c.track_axis, c.lock_axis = sombra_luz, 'TRACK_NEGATIVE_Y', 'LOCK_Z'
        # recuado para longe da luz: se os 2 cartões se cruzam no meio, metade do rosto fica na sombra
        s = placa(nome + '_sombra', *tam, atras, (pe[0], pe[1] + RECUO * m, pe[2]), pai=g2, base=True)
        s.visible_camera = s.visible_glossy = s.visible_diffuse = False
    if caras:
        cx, cy = PECAS[peca]['cabeca']
        fim = (aparece or [(0, 999)])[-1][1]
        inicio = (aparece or [(0, 999)])[0][0]
        for i, (t, cara) in enumerate(caras):
            p = PECAS[peca].get('caras', 'leo-cab-') + cara
            cw, ch = PECAS[p]['px']
            o = placa(f'{nome}_{cara}', cw * m, ch * m, imagem(f'pecas/{p}.png', luz, True),
                      ((cx - w_px / 2) * m, -0.012, (h_px - cy) * m), pai=giro)
            o.visible_shadow = False
            o['cabeca_animada'] = True
            o.hide_render = True
            o.keyframe_insert('hide_render', frame=-200)
            a = max(t, inicio) if i == 0 else t
            b = caras[i + 1][0] if i + 1 < len(caras) else fim
            for t_, v in ((a, False), (b, True)):
                o.hide_render = v
                o.keyframe_insert('hide_render', frame=round(q(t_)))
    if aparece:
        mostrar(raiz, aparece)
    return raiz


# ---------- luz ----------
def lampada(tipo, pos, energia, cor=(1, 1, 1), alvo=None, tam=0.3, cone=100, pai=None, nome='luz', sombra=True, alcance=None):
    d = bpy.data.lights.new(nome, tipo)
    d.energy, d.color, d.use_shadow = energia, cor, sombra
    if tipo == 'AREA':
        d.size = tam
    elif tipo == 'SUN':
        d.angle = tam
    else:
        d.shadow_soft_size = tam
    if tipo == 'SPOT':
        d.spot_size, d.spot_blend = math.radians(cone), 0.7
    if alcance:
        d.use_custom_distance, d.cutoff_distance = True, alcance
    o = bpy.data.objects.new(nome, d)
    o.location = pos
    if alvo:
        o.rotation_euler = (Vector(pos) - Vector(alvo)).to_track_quat('Z', 'Y').to_euler()
    return ligar(o, pai)


def energia(o, chaves):
    for t, v in chaves:
        o.data.energy = v
        o.data.keyframe_insert('energy', frame=q(t))
    constante(o.data)


def ceu(hdri=None, intensidade=1.0, giro=0.0, cor=None):
    w = bpy.data.worlds.new('mundo')
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in n if x.type == 'BACKGROUND')
    bg.inputs['Strength'].default_value = intensidade
    if cor:
        bg.inputs['Color'].default_value = (*cor, 1)
    if hdri:
        co, mp, en = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment')
        en.image = bpy.data.images.load(os.path.join(REC, 'hdris', hdri, hdri + '.hdr'))
        mp.inputs['Rotation'].default_value[2] = math.radians(giro)
        l.new(co.outputs['Generated'], mp.inputs['Vector'])
        l.new(mp.outputs['Vector'], en.inputs['Vector'])
        l.new(en.outputs['Color'], bg.inputs['Color'])


def ceu_de_noite(baixo, alto, ambiente, estrelas=1.0, densidade=55, nuvens=0.0):
    """Degradê com estrelas só para a câmera; a luz ambiente é uma cor fraca à parte (não vaza azul para dentro de casa)."""
    w = bpy.data.worlds.new('noite')
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in n if x.type == 'BACKGROUND')
    co, sep, rp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB')
    l.new(co.outputs['Generated'], sep.inputs['Vector'])
    l.new(sep.outputs['Z'], rp.inputs['Fac'])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, (*baixo, 1), .55, (*alto, 1)
    v, perto = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeMapRange')
    v.inputs['Scale'].default_value = densidade
    l.new(co.outputs['Generated'], v.inputs['Vector'])
    for k, x in (('From Min', .085), ('From Max', .03), ('To Min', 0), ('To Max', 1)):
        perto.inputs[k].default_value = x
    l.new(v.outputs['Distance'], perto.inputs['Value'])
    # cada estrela tem um brilho sorteado (a cor da célula ao cubo): poucas fortes, muitas fracas
    tom, pot, mul, so = n.new('ShaderNodeSeparateColor'), n.new('ShaderNodeMath'), n.new('ShaderNodeMath'), n.new('ShaderNodeMix')
    pot.operation, mul.operation = 'POWER', 'MULTIPLY'
    pot.inputs[1].default_value = 3
    l.new(v.outputs['Color'], tom.inputs['Color'])
    l.new(tom.outputs['Red'], pot.inputs[0])
    l.new(pot.outputs[0], mul.inputs[0])
    l.new(perto.outputs['Result'], mul.inputs[1])
    so.data_type, so.blend_type = 'RGBA', 'ADD'
    so.inputs['B'].default_value = (estrelas, estrelas * .95, estrelas * .85, 1)
    l.new(mul.outputs[0], so.inputs['Factor'])
    l.new(rp.outputs['Color'], so.inputs['A'])
    lp, qual = n.new('ShaderNodeLightPath'), n.new('ShaderNodeMix')
    qual.data_type = 'RGBA'
    qual.inputs['A'].default_value = (*ambiente, 1)
    l.new(lp.outputs['Is Camera Ray'], qual.inputs['Factor'])
    ceu = so.outputs['Result']
    if nuvens:  # nuvens compridas, clareadas pela lua
        mp, ru, fx, nu = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMix')
        mp.inputs['Scale'].default_value = (1, 1, 3.4)
        ru.inputs['Scale'].default_value, ru.inputs['Detail'].default_value, ru.inputs['Roughness'].default_value = 2.6, 7, .58
        fx.inputs['From Min'].default_value, fx.inputs['From Max'].default_value, fx.inputs['To Max'].default_value = .47, .74, nuvens
        nu.data_type = 'RGBA'
        nu.inputs['B'].default_value = (.17, .21, .36, 1)
        l.new(co.outputs['Generated'], mp.inputs['Vector'])
        l.new(mp.outputs['Vector'], ru.inputs['Vector'])
        l.new(ru.outputs[0], fx.inputs['Value'])
        l.new(fx.outputs['Result'], nu.inputs['Factor'])
        l.new(ceu, nu.inputs['A'])
        ceu = nu.outputs['Result']
    l.new(ceu, qual.inputs['B'])
    l.new(qual.outputs['Result'], bg.inputs['Color'])


# ---------- câmera e render ----------
def tomada(t, pais):
    """Cria a câmera de uma tomada: {'nome','lente','camera':[[s,pos]],'alvo':[[s,pos]],'pai'}.

    'gira': [[s, graus]] inclina a câmera em volta do eixo em que ela olha (positivo = a cena tomba para a direita)."""
    pai = pais.get(t.get('pai'))
    cam = ligar(bpy.data.objects.new('cam_' + t['nome'], bpy.data.cameras.new('cam_' + t['nome'])), pai)
    alvo = vazio('alvo_' + t['nome'], pai=pai)
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = t.get('lente', 26), 0.01, 400
    movel = cam
    if t.get('gira'):  # quem anda e olha é um suporte; a câmera, presa nele, só inclina
        movel = vazio('suporte_' + t['nome'], pai=pai)
        cam.parent = movel
        mover(cam, [(s, (0, 0, math.radians(g))) for s, g in t['gira']], 'rotation_euler')
    mover(movel, t['camera'])
    mover(alvo, t['alvo'])
    c = movel.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = alvo, 'TRACK_NEGATIVE_Z', 'UP_Y'
    if t.get('cima'):  # direção que fica para cima no quadro (deita a câmera)
        alvo.rotation_euler = Vector(t['cima']).to_track_quat('Z', 'Y').to_euler()
        c.use_target_z = True
    return cam


def preparar_render(largura, altura, amostras, exposicao=0.0):
    s = bpy.context.scene
    r = s.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y, r.resolution_percentage = largura, altura, 100
    r.fps = QPS
    r.use_motion_blur, r.motion_blur_shutter = True, 0.28
    r.filter_size = 1.1  # mais nítido que o padrão (1,5)
    s.eevee.taa_render_samples = amostras
    s.eevee.use_raytracing = True
    s.eevee.use_shadows = True
    s.eevee.ray_tracing_options.resolution_scale = '1'  # reflexo na resolução cheia
    s.eevee.shadow_ray_count, s.eevee.shadow_step_count = 2, 8
    s.eevee.shadow_pool_size = '1024'
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.view_settings.exposure = exposicao
    r.image_settings.file_format = 'PNG'


def conferir_corte(tomadas, cams, passo=3):
    """Avisa onde a câmera corta o rosto de alguém. Devolve [(tomada, boneco, % do tempo cortado, de, até)]."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene
    gente = [o for o in s.objects if o.get('rosto')]
    cont = {}
    for t in tomadas:
        for f in range(round(q(t['ini'])), round(q(t['fim'])), passo):
            s.frame_set(f)
            cam = cams[t['nome']]
            lado = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
            for o in gente:
                filhos = [x for x in o.children_recursive if x.name.endswith('_corpo')]
                if not filhos or filhos[0].hide_render:
                    continue
                z, r = o['rosto']
                e = o.matrix_world.to_scale()[2]
                c = o.matrix_world.translation + Vector((0, 0, z * e))
                a, b = (world_to_camera_view(s, cam, c + lado * r * e * k) for k in (-1, 1))
                if a.z <= 0 or b.x < .03 or a.x > .97:  # fora do quadro
                    continue
                k = cont.setdefault((t['nome'], o.name), [0, 0, []])
                k[0] += 1
                h = (b.x - a.x) * s.render.resolution_x / s.render.resolution_y / 2
                if a.x < 0 or b.x > 1 or a.y + h * 1.25 > 1 or a.y - h < 0:
                    k[1] += 1
                    k[2].append((f - 1) / QPS)
    return [(t, n, round(100 * c / v), round(min(l), 1), round(max(l), 1)) for (t, n), (v, c, l) in cont.items() if c]
