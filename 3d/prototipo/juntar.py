"""Junta as tomadas renderizadas com a fusão (xfade) e grava o vídeo. Uso: python -I juntar.py cena.json PASTA_SAIDA VIDEO.mp4"""
import json
import os
import subprocess
import sys

cena, pasta, video = sys.argv[1:4]
c = json.load(open(cena, encoding='utf-8'))
q, fus, tom = c['video']['qps'], c['video']['fusao_s'], c['tomadas']
cmd = ['ffmpeg', '-y', '-v', 'error']
for t in tom:
    esperado = round((t['fim_s'] - t['ini_s']) * q)
    tem = len([f for f in os.listdir(os.path.join(pasta, t['nome'])) if f.endswith('.png')])
    if tem != esperado:
        raise SystemExit(f'tomada {t["nome"]}: {tem} quadros, esperava {esperado}')
    cmd += ['-framerate', str(q), '-i', os.path.join(pasta, t['nome'], '%04d.png')]
filtro, ant = [], '[0]'
for i, t in enumerate(tom[1:], 1):
    filtro.append(f'{ant}[{i}]xfade=transition=fade:duration={fus}:offset={t["ini_s"]}[v{i}]')
    ant = f'[v{i}]'
filtro.append(f'{ant}format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[s]')
cmd += ['-filter_complex', ';'.join(filtro), '-map', '[s]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
        '-movflags', '+faststart', video]
subprocess.run(cmd, check=True)
