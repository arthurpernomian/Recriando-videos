"""Junta as tomadas na ordem do vídeo, põe as memórias em preto e branco, a legenda e o som.
python -X utf8 -I juntar.py PASTA_DOS_QUADROS SAIDA_SEM_EXTENSAO LARGURA ALTURA SOM_ORIGINAL.wav SOM_AKATSUKI.wav"""
import csv, glob, json, os, subprocess, sys
P, SAI, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
A = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(A, '..'); R = os.path.join(E, '..', '..')
real = lambda t: t - 2000 if t >= 2000 else t - 1000 + 14.8 if t >= 1000 else t + 5.6 + 14.8 if t >= 28.95 - 1e-6 else t + 14.8 if t >= 25.94 else t  # igual ao lugares.py
PB = {'08', '08b', '09', '09b', '10', '10b', '11a', '11b', '11c', '15'}
T = sorted((t for f in glob.glob(P + '/tomadas-*.json') for t in json.load(open(f))), key=lambda t: real(t['ini']))
cmd, f = ['ffmpeg', '-y', '-v', 'error'], []
for i, t in enumerate(T):
    n = len(glob.glob(f"{P}/{t['nome']}/*.png"))
    if n != t['quadros']: raise SystemExit(f"tomada {t['nome']}: {n} quadros, esperava {t['quadros']}")
    cmd += ['-framerate', '30', '-i', f"{P}/{t['nome']}/%04d.png"]
    lk = 'hue=s=0.90'
    if t['nome'] in PB:  # gravação velha: cinza, contraste, grão e cantos escuros
        lk = "hue=s=0,eq=gamma=1.65,curves=all='0/0 0.25/0.20 0.6/0.66 1/0.98',noise=alls=9:allf=t,vignette=PI/6"
    f.append(f'[{i}]settb=1/30,setpts=N,format=yuv444p,{lk},format=gbrp[e{i}]')
f.append(''.join(f'[e{i}]' for i in range(len(T))) + f'concat=n={len(T)}:v=1:a=0,settb=1/30,setpts=N[c]')
s = round(W / 45)
f.append(f"[c]split[l1][l2];[l2]lutrgb=r='clip((val-212)*5,0,255)':g='clip((val-212)*5,0,255)':b='clip((val-212)*5,0,255)',gblur=sigma={s}[l3];[l1][l3]blend=all_mode=screen:all_opacity=0.24,unsharp=5:5:0.45:5:5:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[s]")
limpo = SAI + '-limpo.mp4'
subprocess.run(cmd + ['-filter_complex', ';'.join(f), '-map', '[s]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', limpo], check=True)
leg = SAI + '-legenda.csv'
with open(os.path.join(E, 'voz', 'palavras.csv'), encoding='utf-8') as a, open(leg, 'w', encoding='utf-8', newline='') as b:
    r = list(csv.reader(a)); w = csv.writer(b)
    w.writerows([x[:3] for x in r if x[3] != 'coro' and x[0] != 'CLAUDE!'])
ass = os.path.basename(SAI) + '.ass'
subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(R, '3d/som/legenda.py'), leg, os.path.join(E, 'legenda.json'), ass, str(W), str(H)], check=True)
for nome, som in [x for x in (('original', sys.argv[5]), ('akatsuki', sys.argv[6])) if x[1] != '-']:
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', limpo, '-i', som, '-vf', f"ass={ass}:fontsdir={os.path.relpath(os.path.join(R, '3d/som/fontes')).replace(os.sep, '/')}", '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-c:a', 'aac', '-b:a', '224k', '-t', '82.4', '-movflags', '+faststart', f'{SAI}-{nome}.mp4'], check=True)
    print(f'{SAI}-{nome}.mp4', round(os.path.getsize(f'{SAI}-{nome}.mp4') / 1e6, 1), 'MB')
os.remove(ass); os.remove(leg)
