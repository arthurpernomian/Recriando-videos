"""Compara dois levantamentos do quadro_a_quadro.py nos mesmos trechos (segundos).
Uso: python -I comparar_trechos.py NOSSO.csv REFERENCIA.csv[.gz] 0-1.17 1.17-3.74 ...
Câmera em % do quadro por segundo: zoom líquido (com sinal) e bruto, deriva e giro brutos; resíduo e mexe = paralaxe e gente se mexendo."""
import sys

import numpy as np
import pandas as pd


def resumo(d, a, b):
    d = d[(d.t > a + .04) & (d.t < b - .02)]
    s, z = b - a, np.log(d.zoom)
    return [(np.exp(z.sum()) - 1) / s * 100, z.abs().sum() / s * 100, np.hypot(d.dx, d.dy).sum() / s * 100, d.giro.abs().sum() / s,
            d.residuo.median(), d.mexe.median(), d.luma.mean(), d.sat.mean()]


n, r = pd.read_csv(sys.argv[1]), pd.read_csv(sys.argv[2])
print('| trecho | de quem | zoom líq. %/s | zoom bruto | deriva | giro °/s | resíduo | mexe | luz | cor |\n|' + '---|' * 10)
soma = {'nosso': [], 'original': []}
for t in sys.argv[3:]:
    a, b = map(float, t.split('-'))
    for nome, d in (('nosso', n), ('original', r)):
        v = resumo(d, a, b)
        soma[nome].append([b - a] + v)
        print(f'| {a:g}–{b:g} | {nome} | ' + ' | '.join(f'{x:.2f}' for x in v) + ' |')
for nome, v in soma.items():
    v = np.array(v)
    m = (v[:, 1:] * v[:, :1]).sum(0) / v[:, 0].sum()
    print(f'| **média pelo tempo** | {nome} | ' + ' | '.join(f'{x:.2f}' for x in m) + ' |')
for nome, d in (('nosso', n), ('original', r)):
    print(nome, 'cortes:', ' '.join(f'{x:.2f}' for x in d[d.corte == 1].t))
