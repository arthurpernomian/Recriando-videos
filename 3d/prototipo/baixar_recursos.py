"""Baixa do Poly Haven (tudo CC0, sem conta) os modelos, texturas e o HDRI da cena, e confere o MD5 de cada arquivo.

Uso: python -I baixar_recursos.py cena.json PASTA_RECURSOS
Grava também PASTA_RECURSOS/creditos.json (nome, autores, licença e link de cada item).
"""
import hashlib
import json
import os
import sys

import requests

API = 'https://api.polyhaven.com'
S = requests.Session()
S.headers['User-Agent'] = 'recriando-videos/1.0'


def baixar(arq, destino):
    if os.path.exists(destino) and hashlib.md5(open(destino, 'rb').read()).hexdigest() == arq['md5']:
        return 0
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    r = S.get(arq['url'], timeout=180)
    r.raise_for_status()
    if hashlib.md5(r.content).hexdigest() != arq['md5']:
        raise SystemExit(f'MD5 diferente: {arq["url"]}')
    open(destino, 'wb').write(r.content)
    return len(r.content)


def main(cena, pasta):
    rec = json.load(open(cena, encoding='utf-8'))['recursos']
    cred, total = [], 0
    for tipo, res in (('modelos', '1k'), ('texturas', '2k'), ('hdris', '4k')):
        for nome in rec[tipo]:
            f = S.get(f'{API}/files/{nome}', timeout=60).json()
            d = os.path.join(pasta, tipo, nome)
            if tipo == 'modelos':
                g = f['gltf'][res]['gltf']
                total += baixar(g, os.path.join(d, f'{nome}.gltf'))
                for rel, a in g['include'].items():
                    alvo = os.path.normpath(os.path.join(d, rel))
                    if not alvo.startswith(os.path.normpath(d) + os.sep):
                        raise SystemExit(f'caminho suspeito: {rel}')
                    total += baixar(a, alvo)
            elif tipo == 'texturas':
                for mapa, chave in (('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')):
                    total += baixar(f[mapa][res]['jpg'], os.path.join(d, f'{chave}.jpg'))
            else:
                total += baixar(f['hdri'][res]['hdr'], os.path.join(d, f'{nome}.hdr'))
            i = S.get(f'{API}/info/{nome}', timeout=60).json()
            cred.append({'item': nome, 'tipo': tipo, 'autores': list(i['authors']), 'licenca': 'CC0',
                         'link': f'https://polyhaven.com/a/{nome}'})
            print('ok', tipo, nome, flush=True)
    json.dump(cred, open(os.path.join(pasta, 'creditos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(cred)} itens, {total / 1e6:.0f} MB baixados')


main(*sys.argv[1:3])
