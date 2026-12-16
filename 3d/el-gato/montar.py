"""Monta e renderiza o El Gato no Blender 5.x.

  blender -b --factory-startup -P montar.py -- recursos SAIDA --lugar cidade|escola|telas|planeta
     [--tomadas 01,03] [--tempos 1.0,4.2] [--tamanho 540x960] [--amostras 16] [--blend arquivo.blend]
Cada tomada sai em SAIDA/<nome>/0001.png... Quadro que já existe é pulado (dá para parar e continuar).
"""
import argparse
import json
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument('recursos')
p.add_argument('saida')
p.add_argument('--lugar', required=True)
p.add_argument('--tomadas')
p.add_argument('--tempos')
p.add_argument('--tamanho', default='540x960')
p.add_argument('--amostras', type=int, default=16)
p.add_argument('--blend')
p.add_argument('--conferir', action='store_true', help='só diz onde a câmera corta o rosto de alguém')
p.add_argument('--lugares', help='pasta com outro lugares.py (outro vídeo usando o mesmo kit)')
A = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
FUSAO = 0.3
if A.lugares:
    sys.path.insert(0, os.path.abspath(A.lugares))
import lugares  # noqa: E402

lugares.SAIDA = os.path.abspath(A.saida)

t0 = time.time()
K.iniciar(A.recursos)
K.OLHO = K.vazio('olho_dos_bonecos')
seguir = K.OLHO.constraints.new('COPY_LOCATION')
montar, tomadas, expo = lugares.LUGARES[A.lugar]
pais = montar()
cams = {t['nome']: K.tomada(t, pais) for t in tomadas}
K.preparar_render(*map(int, A.tamanho.split('x')), A.amostras, expo)
s = bpy.context.scene
s.camera = seguir.target = cams[tomadas[0]['nome']]
os.makedirs(A.saida, exist_ok=True)
json.dump([{**{k: t[k] for k in ('nome', 'ini', 'fim', 'passa')}, 'quadros': round(K.q(t['fim'])) - round(K.q(t['ini'])) + (round(FUSAO * K.QPS) if t['passa'] == 'fusao' else 0)} for t in tomadas],
          open(os.path.join(A.saida, f'tomadas-{A.lugar}.json'), 'w'))
print('MONTADO', A.lugar, round(time.time() - t0, 1), 's', len(bpy.data.objects), 'objetos', flush=True)
if A.conferir:
    for x in K.conferir_corte(tomadas, cams):
        print('CORTE', *x, flush=True)
    sys.exit()
if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend), compress=True)
tempos = []
for t in tomadas:
    if A.tomadas and t['nome'] not in A.tomadas.split(','):
        continue
    s.camera = seguir.target = cams[t['nome']]
    a = round(K.q(t['ini']))
    b = round(K.q(t['fim'])) - 1 + (round(FUSAO * K.QPS) if t['passa'] == 'fusao' else 0)
    quadros = range(a, b + 1)
    if A.tempos:
        quadros = [round(K.q(float(x))) for x in A.tempos.split(',') if a <= round(K.q(float(x))) <= b]
    for f in quadros:
        saida = os.path.abspath(os.path.join(A.saida, t['nome'], f'{f - a + 1:04d}.png'))
        if os.path.exists(saida):
            continue
        s.frame_set(f)
        s.render.filepath = saida
        x = time.time()
        bpy.ops.render.render(write_still=True)
        tempos.append(time.time() - x)
if tempos:
    o = sorted(tempos)
    r = {'lugar': A.lugar, 'quadros': len(o), 'mediana_s': round(o[len(o) // 2], 3), 'total_s': round(sum(o), 1), 'tamanho': A.tamanho, 'amostras': A.amostras}
    print('TEMPOS', json.dumps(r), flush=True)
