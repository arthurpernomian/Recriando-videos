"""Legenda pequena, com as palavras fortes em vermelho (padrão do usuário, 16/12/2026).
Uso: python -X utf8 -I legenda.py PALAVRAS.csv AJUSTES.json SAIDA.ass [LARGURA ALTURA]
AJUSTES.json: {"vermelho": ["el gato", "robôs", ...], "mover": [[de, ate, deslocamento]], "extra": [[ini, fim, "TEXTO", "grito"]], "altura": 0.755, "quebra": [segundos], "nomes": ["El Gato"]}
  vermelho: palavra ou trecho; com "@segundo" vale só naquela vez (ex.: "nome@53.5").
Depois: ffmpeg -i VIDEO -vf "ass=SAIDA.ass:fontsdir=3d/som/fontes" ..."""
import csv
import json
import re
import sys
import unicodedata

P, J, SAI = sys.argv[1:4]
W, H = (int(x) for x in sys.argv[4:6]) if len(sys.argv) > 5 else (720, 1280)
A = json.load(open(J, encoding='utf-8'))


def limpa(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


pal = [[r['palavra'], float(r['inicio']), float(r['fim'])] for r in csv.DictReader(open(P, encoding='utf-8-sig'))]
for p in pal:
    for a, b, d in A.get('mover', []):
        if a <= p[1] < b:
            p[1] += d
            p[2] += d
            break
verm = [False] * len(pal)
lim = [limpa(p[0]) for p in pal]
for v in A['vermelho']:
    v, _, q = v.partition('@')
    v = [limpa(x) for x in v.split()]
    for i in range(len(pal) - len(v) + 1):
        if lim[i:i + len(v)] == v and (not q or abs(pal[i][1] - float(q)) < .6):
            for k in range(len(v)):
                verm[i + k] = True
nomes = [[limpa(x) for x in n.split()] for n in A.get('nomes', [])]  # nunca quebram no meio
dentro = set()  # palavras que não podem começar um bloco
peso = {}  # 1ª palavra do nome conta as letras do nome inteiro
for n in nomes:
    for i in range(len(pal) - len(n) + 1):
        if lim[i:i + len(n)] == n:
            dentro.update(range(i + 1, i + len(n)))
            peso[i] = sum(len(pal[k][0]) + 1 for k in range(i, i + len(n))) - 1
# grupos: até 4 palavras ou 20 letras; quebra na pontuação e não separa um trecho vermelho
grupos, g = [], []
for i, p in enumerate(pal):
    letras = sum(len(pal[k][0]) + 1 for k in g) + peso.get(i, len(p[0]))
    junto = g and verm[i] and verm[g[-1]]
    if g and i not in dentro and ((letras > 20 and not (junto and letras < 26)) or len(g) >= 4 or re.search(r'[.,:;!?…]"?”?$', pal[g[-1]][0]) or p[1] - pal[g[-1]][2] > .5 or any(abs(p[1] - q) < .04 for q in A.get('quebra', []))):
        grupos.append(g)
        g = []
    g.append(i)
grupos.append(g)


def h(t):
    c = max(0, round(t * 100))
    return f'{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}'


tam, y = round(W * A.get('tamanho', .060)), round(H * A.get('altura', .755))
VER, BRA = r'\c&H2B2BFF&', r'\c&HFFFFFF&'
L = []
for n, g in enumerate(grupos):
    a = pal[g[0]][1] - .03
    b = pal[grupos[n + 1][0]][1] - .03 if n + 1 < len(grupos) else pal[g[-1]][2] + .25
    b = min(b, pal[g[-1]][2] + .45)
    for e in A.get('extra', []):
        if a < e[0] < b:
            b = e[0]
    t = ' '.join('{' + (VER if verm[i] else BRA) + '}' + re.sub(r'^["“”.,:;]+|["“”.,:;]+$', '', pal[i][0]).replace('…', '') for i in g)
    L.append(f'Dialogue: 0,{h(a)},{h(b)},L,,0,0,0,,{{\\pos({W // 2},{y})\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{t}')
for a, b, t, est in A.get('extra', []):
    k = round(tam * 1.9)
    trem = ''.join(f'\\t({i * 45},{i * 45 + 45},\\frz{(-1) ** i * 2.2})' for i in range(int((b - a) / .045)))
    L.append(f'Dialogue: 1,{h(a)},{h(b)},L,,0,0,0,,{{\\pos({W // 2},{y})\\fs{k}\\bord{k * .10:.1f}{VER}\\fscx60\\fscy60\\t(0,90,\\fscx108\\fscy108){trem}}}{t}')
open(SAI, 'w', encoding='utf-8-sig', newline='\n').write(f'''[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Montserrat Black,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,{tam * .095:.1f},{tam * .04:.1f},5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(L) + '\n')
print(len(grupos), 'blocos; em vermelho:', ' | '.join(p[0] for p, v in zip(pal, verm) if v))
