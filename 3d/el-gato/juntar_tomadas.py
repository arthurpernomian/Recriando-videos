"""Junta todas as tomadas do montar.py, na ordem do tempo: fusão (xfade) onde a tomada pede, corte seco no resto.
Uso: python -I juntar_tomadas.py PASTA_DOS_QUADROS VIDEO.mp4 [AUDIO] [--cor 0.85]   (--cor: força das cores; 1 = como saiu do render)"""
import glob
import json
import os
import subprocess
import sys

cor, nit = 1.0, ''
if '--nitido' in sys.argv:  # realce leve das bordas
    sys.argv.remove('--nitido')
    nit = 'unsharp=5:5:0.45:5:5:0,'
luz = ''
if '--brilho' in sys.argv:  # halo suave em volta do que é muito claro
    sys.argv.remove('--brilho')
    luz = "split[l1][l2];[l2]lutrgb=r='clip((val-212)*5,0,255)':g='clip((val-212)*5,0,255)':b='clip((val-212)*5,0,255)',gblur=sigma=SIGMA[l3];[l1][l3]blend=all_mode=screen:all_opacity=0.28,"
if '--cor' in sys.argv:
    i = sys.argv.index('--cor')
    cor = float(sys.argv[i + 1])
    del sys.argv[i:i + 2]
pasta, video = sys.argv[1:3]
audio = sys.argv[3:4]
tom = sorted((t for f in glob.glob(os.path.join(pasta, 'tomadas-*.json')) for t in json.load(open(f))), key=lambda t: t['ini'])
larg = int.from_bytes(open(glob.glob(os.path.join(pasta, '*', '*.png'))[0], 'rb').read(24)[16:20], 'big')
luz = luz.replace('SIGMA', str(round(larg / 45)))  # o halo acompanha a resolução
cmd, filtro, ant, dur = ['ffmpeg', '-y', '-v', 'error'], [], None, 0
for i, t in enumerate(tom):
    tem = len(glob.glob(os.path.join(pasta, t['nome'], '*.png')))
    if tem != t['quadros']:
        raise SystemExit(f"tomada {t['nome']}: {tem} quadros, esperava {t['quadros']}")
    cmd += ['-framerate', '30', '-i', os.path.join(pasta, t['nome'], '%04d.png')]
    filtro.append(f'[{i}]settb=1/30,setpts=N,format=gbrp[e{i}]')
    if ant is None:
        ant, dur = f'e{i}', t['quadros']
    elif tom[i - 1]['passa'] == 'fusao':
        filtro.append(f'[{ant}][e{i}]xfade=transition=fade:duration=0.3:offset={(dur - 9) / 30:.5f},settb=1/30,setpts=N[j{i}]')
        ant, dur = f'j{i}', dur - 9 + t['quadros']
    else:
        filtro.append(f'[{ant}][e{i}]concat=n=2:v=1:a=0,settb=1/30,setpts=N[j{i}]')
        ant, dur = f'j{i}', dur + t['quadros']
filtro.append(f'[{ant}]fps=30,format=gbrp,{luz}hue=s={cor},{nit}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[s]')
if audio:
    cmd += ['-i', audio[0]]
cmd += ['-filter_complex', ';'.join(filtro), '-map', '[s]']
if audio:
    cmd += ['-map', f'{len(tom)}:a', '-c:a', 'aac', '-b:a', '192k']
subprocess.run(cmd + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-movflags', '+faststart', video], check=True)
print(video, dur, 'quadros', round(dur / 30, 2), 's')
