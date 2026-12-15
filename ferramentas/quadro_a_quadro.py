"""Levantamento quadro a quadro de um vídeo de referência (Bíblia de produção, Estudo A, seção 1, passo 5).

Lê TODOS os quadros na taxa nativa (sem amostragem) e grava uma linha por quadro com o que dá para medir
por código: corte, câmera na imagem (deslocamento, zoom, giro e o resíduo que indica paralaxe ou gente se
mexendo), luz e cor por faixa da tela, partes escuras e estouradas, vinheta, nitidez (borrão), e a faixa
de legenda. O que o código não mede (esqueleto, rosto, material) sai das folhas de quadros que a sessão lê.

Uso:  python quadro_a_quadro.py VIDEO.mp4 SAIDA.csv [--largura 270]
Depois: python quadro_a_quadro.py --planos SAIDA.csv PLANOS.csv   (agrupa em planos e resume cada um)
"""
import argparse
import csv
import math
import sys

import cv2
import numpy as np

CAMPOS = ['quadro', 't', 'corte', 'dif_hist', 'dx', 'dy', 'zoom', 'giro', 'residuo', 'pontos', 'mexe',
          'luma', 'sat', 'matiz', 'luma_cima', 'luma_meio', 'luma_baixo', 'r', 'g', 'b',
          'r_cima', 'g_cima', 'b_cima', 'r_baixo', 'g_baixo', 'b_baixo',
          'escuro', 'estourado', 'vinheta', 'nitidez', 'legenda']


def hist(hsv):
    h = cv2.calcHist([hsv], [0, 1], None, [30, 16], [0, 180, 0, 256])
    return cv2.normalize(h, h).flatten()


def info(video):
    import json
    import subprocess
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', video],
                       capture_output=True, text=True, encoding='utf-8')
    if '"streams"' not in r.stdout:
        raise SystemExit(f'ffprobe não leu {video!r}: {r.stderr}')
    s = json.loads(r.stdout)['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(n) / float(d), int(s.get('nb_frames') or 0)


def medir(video, saida, largura=270):
    """O ffmpeg decodifica e reduz (aceita caminhos com emoji e lê direto do Google Drive, sem copiar)."""
    import subprocess
    W0, H0, qps, total = info(video)
    alt = round(largura * H0 / W0 / 2) * 2
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={largura}:{alt}:flags=area',
                             '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 7)
    tam = largura * alt * 3
    ant_cinza, ant_hist = None, None
    with open(saida, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(CAMPOS)
        q = 0
        while True:
            buf = proc.stdout.read(tam)
            if len(buf) < tam:
                break
            q += 1
            peq = np.frombuffer(buf, np.uint8).reshape(alt, largura, 3)
            cinza = cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(peq, cv2.COLOR_BGR2HSV)
            hh = hist(hsv)
            dif = 0.0 if ant_hist is None else float(cv2.compareHist(ant_hist, hh, cv2.HISTCMP_BHATTACHARYYA))
            # câmera na imagem: pontos seguidos entre dois quadros + transformação de semelhança
            dx = dy = giro = res = mexe = 0.0
            zoom = 1.0
            npts = 0
            if ant_cinza is not None:
                p0 = cv2.goodFeaturesToTrack(ant_cinza, 300, 0.01, 6)
                if p0 is not None and len(p0) >= 8:
                    p1, st, _ = cv2.calcOpticalFlowPyrLK(ant_cinza, cinza, p0, None, winSize=(15, 15), maxLevel=3)
                    a, b = p0[st == 1], p1[st == 1]
                    npts = len(a)
                    if npts >= 8:
                        M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                        if M is not None:
                            s = math.hypot(M[0, 0], M[1, 0])
                            zoom, giro = s, math.degrees(math.atan2(M[1, 0], M[0, 0]))
                            # deslocamento do centro da tela, em fração da largura
                            c = np.array([largura / 2, alt / 2])
                            nc = M[:, :2] @ c + M[:, 2]
                            dx, dy = (nc[0] - c[0]) / largura, (nc[1] - c[1]) / largura
                            prev = (M[:, :2] @ a.T).T + M[:, 2]
                            err = np.linalg.norm(b - prev, axis=1)
                            res = float(np.median(err)) / largura * 1000  # resíduo em milésimos da largura
                            mexe = float((err > 2.0).mean())  # fração dos pontos que não seguem a câmera
            f = peq.astype(np.float32) / 255
            luma = cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
            t3 = alt // 3
            Lc, Lm, Lb = luma[:t3].mean(), luma[t3:2 * t3].mean(), luma[2 * t3:].mean()
            B, G, R = f[..., 0].mean(), f[..., 1].mean(), f[..., 2].mean()
            Bc, Gc, Rc = (f[:t3, :, k].mean() for k in range(3))
            Bb, Gb, Rb = (f[2 * t3:, :, k].mean() for k in range(3))
            cy, cx = alt // 2, largura // 2
            centro = luma[cy - alt // 6:cy + alt // 6, cx - largura // 6:cx + largura // 6].mean()
            k = largura // 8
            cantos = np.mean([luma[:k, :k].mean(), luma[:k, -k:].mean(), luma[-k:, :k].mean(), luma[-k:, -k:].mean()])
            vinheta = float(cantos / centro) if centro > 0.02 else 0.0
            nit = float(cv2.Laplacian(cinza, cv2.CV_64F).var())
            # legenda: pixels quase brancos e sem cor na faixa de 50% a 80% da altura, contra o resto da tela
            banda = hsv[int(alt * 0.5):int(alt * 0.8)]
            branco = ((banda[..., 2] > 235) & (banda[..., 1] < 40)).mean()
            resto = ((hsv[..., 2] > 235) & (hsv[..., 1] < 40)).mean()
            w.writerow([q, round((q - 1) / qps, 4), int(dif > 0.45), round(dif, 4), round(dx, 5), round(dy, 5),
                        round(zoom, 5), round(giro, 4), round(res, 3), npts, round(mexe, 3),
                        round(float(luma.mean()), 4), round(float(hsv[..., 1].mean()) / 255, 4),
                        round(float(np.median(hsv[..., 0])) * 2, 1),
                        round(float(Lc), 4), round(float(Lm), 4), round(float(Lb), 4),
                        round(float(R), 4), round(float(G), 4), round(float(B), 4),
                        round(float(Rc), 4), round(float(Gc), 4), round(float(Bc), 4),
                        round(float(Rb), 4), round(float(Gb), 4), round(float(Bb), 4),
                        round(float((luma < 0.08).mean()), 4), round(float((luma > 0.95).mean()), 4),
                        round(vinheta, 3), round(nit, 1), round(float(branco - resto * 0.3), 4)])
            ant_cinza, ant_hist = cinza, hh
            if q % 1000 == 0:
                print(f'{saida}: {q}/{total}', flush=True)
    proc.wait()
    print(f'{saida}: {q} de {total} quadros a {qps:.3f} qps ({W0}x{H0})', flush=True)


def planos(entrada, saida):
    """Agrupa os quadros em planos (de um corte ao outro) e resume cada um."""
    linhas = list(csv.DictReader(open(entrada)))
    qps = (len(linhas) - 1) / float(linhas[-1]['t']) if float(linhas[-1]['t']) else 30
    cortes = [0] + [i for i, l in enumerate(linhas) if l['corte'] == '1' and i > 0] + [len(linhas)]
    cortes = [c for i, c in enumerate(cortes) if i == 0 or c - cortes[i - 1] >= 3 or c == len(linhas)]  # pisca < 3 quadros não conta
    with open(saida, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['plano', 'q_ini', 'q_fim', 't_ini', 'dur', 'zoom_por_s', 'pan_x_por_s', 'pan_y_por_s', 'giro_por_s',
                    'soco_ini', 'residuo_med', 'mexe_med', 'luma', 'sat', 'escuro', 'vinheta', 'nitidez', 'legenda'])
        for n, (a, b) in enumerate(zip(cortes[:-1], cortes[1:]), 1):
            ls = linhas[a + 1:b]  # o 1º quadro do plano mede o corte, não a câmera
            if not ls:
                ls = linhas[a:b]
            dur = (b - a) / qps
            zl = sum(math.log(float(l['zoom'])) for l in ls)
            px = sum(float(l['dx']) for l in ls)
            py = sum(float(l['dy']) for l in ls)
            gr = sum(float(l['giro']) for l in ls)
            # soco: zoom acumulado nos 8 primeiros quadros contra o ritmo do resto do plano
            ini = sum(math.log(float(l['zoom'])) for l in ls[:8])
            med = lambda c: float(np.median([float(l[c]) for l in linhas[a:b]]))  # noqa: E731
            w.writerow([n, a + 1, b, round(float(linhas[a]['t']), 3), round(dur, 3),
                        round((math.exp(zl) - 1) / dur * 100, 2), round(px / dur * 100, 2), round(py / dur * 100, 2),
                        round(gr / dur, 2), round((math.exp(ini) - 1) * 100, 2),
                        round(med('residuo'), 3), round(med('mexe'), 3), round(med('luma'), 4), round(med('sat'), 4),
                        round(med('escuro'), 4), round(med('vinheta'), 3), round(med('nitidez'), 1), round(med('legenda'), 4)])
    print(f'{len(cortes) - 1} planos -> {saida}')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('entrada')
    p.add_argument('saida')
    p.add_argument('--largura', type=int, default=270)
    p.add_argument('--planos', action='store_true')
    a = p.parse_args()
    planos(a.entrada, a.saida) if a.planos else medir(a.entrada, a.saida, a.largura)
