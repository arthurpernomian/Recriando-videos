"""Junta as medições quadro a quadro e de áudio de cada referência numa tabela (Markdown e JSON).

Uso: python resumo_referencias.py analises/07-quadro-a-quadro
Lê <canal>/<id>-quadros.csv (ou .csv.gz), <id>-planos.csv e <id>-audio/resumo.json; escreve RESUMO.md e resumo.json na pasta.
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd


def um_video(base):
    q = pd.read_csv(base + '-quadros.csv' if os.path.exists(base + '-quadros.csv') else base + '-quadros.csv.gz')
    p = pd.read_csv(base + '-planos.csv')
    dur = float(q.t.iloc[-1])
    qps = (len(q) - 1) / dur
    # câmera: só quadros dentro do plano, com rastreio confiável (pontos >= 40 e sem corte)
    ok = q[(q.corte == 0) & (q.pontos >= 40)]
    pl = p[p.dur >= 0.5]
    zoom_s = (ok.zoom - 1).abs() * qps * 100            # % por segundo
    pan_s = np.hypot(ok.dx, ok.dy) * qps * 100            # % da largura por segundo
    r = {
        'duracao_s': round(dur, 1), 'qps': round(qps, 2), 'quadros': len(q),
        'planos': len(p), 'cortes_por_min': round(len(p) / dur * 60, 1),
        'plano_mediano_s': round(float(p.dur.median()), 2),
        'plano_p10_p90_s': [round(float(p.dur.quantile(.1)), 2), round(float(p.dur.quantile(.9)), 2)],
        'planos_com_soco_pct': round(float((p.soco_ini.abs().between(1, 15)).mean() * 100), 1),
        'soco_mediano_pct': round(float(p.soco_ini[p.soco_ini.abs().between(1, 15)].abs().median()), 2)
        if (p.soco_ini.abs().between(1, 15)).any() else None,
        # líquido por plano (o ruído de rastreio quadro a quadro se cancela); planos de 0,5 s ou mais
        'zoom_liquido_mediano_pct_s': round(float(pl.zoom_por_s.abs().median()), 2),
        'planos_aproximando_pct': round(float((pl.zoom_por_s > 1).mean() * 100), 1),
        'planos_afastando_pct': round(float((pl.zoom_por_s < -1).mean() * 100), 1),
        'pan_liquido_mediano_pct_s': round(float(np.hypot(pl.pan_x_por_s, pl.pan_y_por_s).median()), 2),
        'planos_parados_pct': round(float(((pl.zoom_por_s.abs() < 1) & (np.hypot(pl.pan_x_por_s, pl.pan_y_por_s) < 1)).mean() * 100), 1),
        'tremor_residuo_mediano': round(float(ok.residuo.median()), 3),
        'movimento_em_cena_mediano': round(float(q.mexe.median()), 3),
        'luma_mediana': round(float(q.luma.median()), 3),
        'luma_cima_meio_baixo': [round(float(q[c].median()), 3) for c in ('luma_cima', 'luma_meio', 'luma_baixo')],
        'saturacao_mediana': round(float(q.sat.median()), 3),
        'matiz_mediana_graus': round(float(q.matiz.median()), 1),
        'rgb_medio': [round(float(q[c].median()), 3) for c in ('r', 'g', 'b')],
        'pct_quadros_escuros': round(float((q.luma < 0.2).mean() * 100), 1),
        'pixels_escuros_mediano': round(float(q.escuro.median()), 3),
        'pixels_estourados_mediano': round(float(q.estourado.median()), 4),
        'vinheta_mediana': round(float(q.vinheta.median()), 3),
        'nitidez_mediana': round(float(q.nitidez.median()), 1),
        'legenda_mediana': round(float(q.legenda.median()), 4),
    }
    aud = base + '-audio/resumo.json'
    if os.path.exists(aud):
        a = json.load(open(aud, encoding='utf-8'))
        r.update({'bpm': a.get('bpm'), 'palavras_por_min': a.get('palavras_por_min'),
                  'eventos_som_por_min': a.get('eventos_por_min'), 'lufs': a.get('lufs_integrado'),
                  'db_voz': a['db_mediano'].get('vocals'), 'db_sem_voz': a['db_mediano'].get('sem_voz')})
    return r


def main(pasta):
    tudo = {}
    bases = sorted({c.split('-quadros.csv')[0] for c in glob.glob(os.path.join(pasta, '*', '*-quadros.csv*'))})
    for base in bases:
        if not os.path.exists(base + '-planos.csv'):
            continue
        tudo[os.path.relpath(base, pasta).replace('\\', '/')] = um_video(base)
    json.dump(tudo, open(os.path.join(pasta, 'resumo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    chaves = list(next(iter(tudo.values())).keys())
    linhas = ['| medida | ' + ' | '.join(tudo) + ' |', '|---|' + '---|' * len(tudo)]
    for k in chaves:
        linhas.append(f'| {k} | ' + ' | '.join(str(v.get(k, '')) for v in tudo.values()) + ' |')
    open(os.path.join(pasta, 'RESUMO.md'), 'w', encoding='utf-8').write(
        '# Resumo das medições quadro a quadro [medido]\n\nGerado por `ferramentas/resumo_referencias.py`.\n\n'
        + '\n'.join(linhas) + '\n')
    print('\n'.join(linhas))


if __name__ == '__main__':
    main(sys.argv[1])
