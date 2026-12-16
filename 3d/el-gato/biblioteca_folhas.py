"""Junta as fotos 3D da biblioteca em folhas com legenda. Uso: python -X utf8 -I biblioteca_folhas.py PASTA_DE_TRABALHO PASTA_DA_BIBLIOTECA"""
import sys

from PIL import Image, ImageDraw, ImageFont

T, B = sys.argv[1:3]
F = lambda k: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', k)  # noqa: E731


def folha(itens, saida, titulo, h=720, cores=None):
    ims = [Image.open(f'{T}/{a}.png').convert('RGB') for a, _ in itens]
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    S = Image.new('RGB', (sum(i.width for i in ims) + 10 * (len(ims) - 1), h + 130), (24, 26, 30))
    d, x = ImageDraw.Draw(S), 0
    d.text((14, 12), titulo, fill=(245, 245, 245), font=F(27))
    for k, (i, (_, n)) in enumerate(zip(ims, itens)):
        S.paste(i, (x, 56))
        d.multiline_text((x + i.width / 2, h + 94), n, fill=(cores or {}).get(k, (240, 240, 240)), font=F(20), anchor='mm', align='center')
        x += i.width + 10
    S.save(f'{B}/{saida}.jpg', quality=90)


folha([('luz-errada', 'ERRADO: luz espalhada, parede lisa,\nfundo vazio, sombra sumida'), ('luz-certa', 'CERTO: luz recortada, sombra dura,\nrelevo, reflexo, lugar cheio')], 'luz',
      'LUZ E PROFUNDIDADE: o mesmo lugar', cores={0: (255, 110, 100), 1: (120, 230, 140)})
folha([('cam-lugar', 'LUGAR: só para situar,\nmenos de 1 segundo'), ('cam-medio', 'MÉDIO: gesto de corpo inteiro,\npés à vista'), ('cam-rosto', 'ROSTO: quem a frase cita,\n~40% da largura'), ('cam-inclinada', 'INCLINADA: tensão ou virada,\n5 a 20 graus, sempre andando')],
      'camera', 'ENQUADRAMENTOS (a câmera viaja de um para o outro sem parar)')
i = Image.open(f'{T}/superficies.png').convert('RGB')
S = Image.new('RGB', (1080, 1190), (24, 26, 30))
S.paste(i, (0, 56))
d = ImageDraw.Draw(S)
d.text((14, 12), 'SUPERFÍCIES: relevo, junta, desgaste e brilho (materiais.py)', fill=(245, 245, 245), font=F(27))
for k, n in enumerate(('T.placas', 'inox', 'azulejo', 'T.losangos', 'T.canelado', 'T.tecido', 'T.marmore', 'T.bolinhas', 'T.carpete')):
    x, y = 38 + k % 3 * 342, 56 + 38 + k // 3 * 342
    d.rectangle((x, y, x + 12 + d.textlength(n, font=F(20)) + 12, y + 30), fill=(24, 26, 30))
    d.text((x + 12, y + 4), n, fill=(255, 255, 255), font=F(20))
S.save(f'{B}/superficies.jpg', quality=90)
m = [Image.open(f'{B}/moldes/molde-{n}.png').convert('RGB').resize((600, 422), Image.LANCZOS) for n in ('padrao', 'forte', 'gravido', 'bebe')]
S = Image.new('RGB', (1200, 960), (255, 255, 255))
d = ImageDraw.Draw(S)
d.text((14, 12), 'MOLDES: cabeça pequena em ovo em pé, ombro largo que afina. Nunca bola.', fill=(20, 20, 24), font=F(27))
for k, (q, n) in enumerate(zip(m, ('padrão', 'forte', 'grávido', 'bebê'))):
    S.paste(q, (k % 2 * 600, 60 + k // 2 * 450))
    d.text((k % 2 * 600 + 300, 60 + k // 2 * 450 + 424), n, fill=(20, 20, 24), font=F(22), anchor='mm')
S.save(f'{B}/moldes.jpg', quality=90)
