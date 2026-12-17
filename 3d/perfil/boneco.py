"""Foto de perfil: o Léo pendurado por uma mão só, gritando. Sai saida/boneco.png (a folga da tela é a do atuar.py).
python boneco.py PASTA_DOS_PNGS"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'el-gato'))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

import atuar  # noqa: E402
import fichas  # noqa: E402
import partes  # noqa: E402

f = dict(fichas.PADRAO, png='P01-leo', membro=44, olhos=(80, -12))
(ae, ad), susto, modo, (sef, sed), (sdf, sdd), boca, (px, py), extra = atuar.CARAS['susto']
n = dict.fromkeys(atuar.NUM, 0.0)
n.update(giro=9, hr=-7, hy=10, lean=-2, susto=1, ae=1, ad=1, sef=14, sed=-40, sdf=14, sdd=-40, px=0, py=12,
         rmx=262, rmy=-66, rcx=130, rcy=-30,          # mão que segura a placa
         lmx=-400, lmy=215, lcx=-60, lcy=150,          # a outra se debate no ar
         lpx=-215, lpy=1110, ljx=-50, ljy=-70, rpx=120, rpy=1190, rjx=80, rjy=-30)
c = dict(modo='', boca='riso', extra='gota', frente=[0, 0], props={}, cara='susto', pernas='pe', braco=(1, 1), saco=None)
atuar.boca = lambda d, b, M, y=96: (d.cheio(atuar.oval(0, y + 22, 66, 58), M), d.cheio([(-50, y - 16), (50, y - 16), (44, y + 2), (-44, y + 2)], M, atuar.DENTE),
                                    d.cheio(atuar.oval(0, y + 52, 38, 20), M, atuar.LING))
pecas = partes.carregar(f, sys.argv[1])


def camada(so_cabeca):
    """Cabeça e corpo em imagens separadas: na cena a cabeça fica na frente e faz sombra de verdade no corpo."""
    original = atuar.Pincel.peca
    rosto = atuar.rosto

    def peca(s, im, ancora, M):
        if im is pecas['cabeca']:
            if not so_cabeca:
                return
            s.im[:] = 0
        original(s, im, ancora, M)
    atuar.Pincel.peca = peca
    if not so_cabeca:
        atuar.rosto = lambda *a: None
    im = cv2.resize(atuar.desenhar(n, c, f, pecas, 2.0), (atuar.W * 3 // 2, atuar.H * 3 // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    atuar.Pincel.peca, atuar.rosto = original, rosto
    im[..., :3] = np.minimum(255, im[..., :3] * 255 / np.maximum(im[..., 3:4], 1))
    return im.astype(np.uint8)


for nome, so in (('corpo', False), ('cabeca', True)):
    im = camada(so)
    if max(im[0, :, 3].max(), im[-1, :, 3].max(), im[:, 0, 3].max(), im[:, -1, 3].max()) > 8:
        raise SystemExit('CORTADO')
    cv2.imwrite(os.path.join(AQUI, 'saida', nome + '.png'), im)
    # volume: do contorno para dentro, sobe como um balão (braço vira tubo, cabeça e roupa ficam roliças)
    al = cv2.resize(im[..., 3], (atuar.W, atuar.H), interpolation=cv2.INTER_AREA)
    d = cv2.distanceTransform((al > 127).astype(np.uint8), cv2.DIST_L2, 5)
    raio = 235 if so else 130
    d = np.minimum(d, raio)
    z = np.sqrt(d * (2 * raio - d)) * (.66 if so else .62)
    z = cv2.GaussianBlur(z, (0, 0), 7)
    np.save(os.path.join(AQUI, 'saida', nome + '.npy'), z.astype(np.float32))
G = atuar.mover(0, 700) @ atuar.rot(n['giro']) @ atuar.mover(0, -700)
Ti = atuar.mover(0, 740) @ atuar.rot(n['lean']) @ atuar.mover(0, -740)
k = f['forte']
Ti = atuar.mover(0, 740 + 400 * (k - 1)) @ np.diag([k, k, 1.0]) @ atuar.mover(0, -740) @ Ti
h = atuar.mover(atuar.OX, atuar.OY) @ G @ Ti @ np.array([n['rmx'], n['rmy'], 1])
print('MAO', h[:2].round(1))
