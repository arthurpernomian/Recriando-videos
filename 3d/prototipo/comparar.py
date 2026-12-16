"""Compara trechos de dois levantamentos do quadro_a_quadro.py. Uso: python -I comparar.py NOSSO.csv REFERENCIA.csv[.gz]
Colunas: líquido (soma com sinal, como no --planos; sem o quadro do corte) e bruto (soma sem sinal: quanto a câmera se mexe de fato), em % por segundo."""
import sys

import numpy as np
import pandas as pd


def resumo(d, a, b):
    d = d[(d.t > a) & (d.t < b)]
    s = b - a
    z = np.log(d.zoom)
    return [(np.exp(z.sum()) - 1) / s * 100, z.abs().sum() / s * 100, np.hypot(d.dx, d.dy).sum() / s * 100,
            d.giro.abs().sum() / s, d.residuo.median(), d.mexe.median()]


n, r = pd.read_csv(sys.argv[1]), pd.read_csv(sys.argv[2])
L = [('nosso: afasta 0-4,0', n, 0, 4.0), ('nosso: primeiros 1,17 s', n, 0, 1.15), ('nosso: 2o angulo 4,3-6', n, 4.3, 6),
     ('nosso: atravessa 6-10', n, 6, 10), ('ref: plano 1 (0-1,17)', r, 0, 1.15), ('ref: plano 2 (1,2-25,7)', r, 1.18, 25.72),
     ('ref: plano 5 (28,9-40,1)', r, 28.91, 40.08)]
print('| trecho | zoom líquido %/s | zoom bruto %/s | deriva bruta %/s | giro bruto °/s | resíduo | mexe |\n|---|---|---|---|---|---|---|')
for nome, d, a, b in L:
    print(f'| {nome} | ' + ' | '.join(f'{v:.2f}' for v in resumo(d, a, b)) + ' |')
