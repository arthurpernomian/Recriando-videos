"""Cachorro-quente: quem é quem. `tronco` segue a proporção da imagem de cada um (a roupa nunca é espremida nem esticada)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '3d', 'el-gato'))
from fichas import FORTE, PADRAO  # noqa: E402

BEBE = dict(PADRAO, cabeca_alta=.97, cabeca_w=300, ombro_x=92, ombro_y=470, membro=24, alcance=.75)
FICHAS = {
    'beto': dict(PADRAO, png='P01-beto', tronco=(390, 341), ombro_x=128, perna_x=66),
    'lucas': dict(PADRAO, png='P02-lucas-chapeiro', tronco=(368, 353), ombro_x=122, perna_x=62),
    'marcao': dict(FORTE, png='P03-marcao-ajudante', tronco=(470, 412), ombro_x=158),
    'medica': dict(PADRAO, png='P04-medica', tronco=(390, 340), ombro_x=126, perna_x=62),
    'gravido': dict(PADRAO, png='P05-beto-gravido', tronco=(420, 440), ombro_x=122, perna_x=66),
    'bebe1': dict(BEBE, png='P06-bebe-espatula', tronco=(290, 306)),
    'bebe2': dict(BEBE, png='P07-bebe-maionese', tronco=(310, 322)),
}
COME, PEITO = dict(e='come', d='come'), dict(e='come_baixo', d='come_baixo')
CAMA = dict(pernas='saco')  # sem pernas: deitado atrás da colcha, ou bebê enrolado

ATORES = {
    # ---------------------------------------------------------------- a barraca
    'cq_beto': dict(quem='beto', aparece=[(0, 24.74)], pulos=[2.42, 24.5], roteiro=[
        (-1, 'sorriso', dict(**COME, vivo=.35, cabeca=(0, 6, 0))), (.0, 'riso', dict(cabeca=(0, -8, 0))), (.22, 'riso', dict(boca='A')), (.36, 'sorriso', dict(boca='onda', cabeca=(0, 14, 2))),
        (.62, 'sorriso', dict(boca='mini')), (.85, 'sorriso', dict(boca='onda')), (1.10, 'sorriso', dict(boca='mini', cabeca=(0, 8, -3))), (1.35, 'sorriso', dict(boca='onda')), (1.60, 'sorriso', dict(boca='A', cabeca=(0, -6, 0))),
        (1.86, 'neutro', dict(boca='dentes', cabeca=(0, 12, 0))), (2.12, 'confuso', dict(boca='onda')), (2.40, 'susto', dict(boca='F', d='puxa1', cabeca=(-8, -8, -5))),
        (2.95, 'susto', dict(d='puxa2', treme=.25)), (3.45, 'espanto', dict(treme=0, olhar=(18, 2))), (3.80, 'nervoso', dict(olhar=(0, 0), boca='F')),
        # crítico de comida
        (4.20, 'serio', dict(d='puxa1', boca='onda', olhar=None, cabeca=(0, 4, 4))), (4.50, 'dormindo', dict(**COME, boca='onda', cabeca=(0, -6, -6))), (4.85, 'dormindo', dict(boca='mini', cabeca=(0, 0, 5))),
        (5.15, 'dormindo', dict(boca='onda', d='apontacima', e='come_baixo')), (5.45, 'desconfiado', dict(boca='mini', cabeca=(0, 4, -6))), (5.80, 'desconfiado', dict(boca='onda', olhar=(18, -4))), (6.20, 'desconfiado', dict(boca='mini')),
        (7.40, 'serio', dict(boca='onda', olhar=(20, -4))),
        # foi o que o Beto fez
        (8.15, 'confiante', dict(**COME, olhar=None, boca=None, cabeca=(0, 0, 0))), (8.80, 'sorriso'), (9.35, 'sorriso', dict(boca='A', cabeca=(0, -12, 0))), (9.74, 'serio', dict(boca='dentes', cabeca=(0, 16, 0))), (10.20, 'neutro', dict(boca='onda')),
        (10.62, 'confuso', dict(boca='F', cabeca=(6, 6, 0))), (10.85, 'espanto', dict(d='puxa1', boca='F', cabeca=(-10, 0, -4))), (11.25, 'espanto', dict(d='puxa2', cabeca=(-18, 0, -8))), (11.80, 'nervoso', dict(boca='F', olhar=(18, 2))),
        (12.10, 'susto', dict(d='puxa3', boca='F', cabeca=(-34, 4, -14), treme=.35)), (12.72, 'grito', dict(boca='dentes', treme=.8)),
        # investigação
        (13.2, 'serio', dict(d='come_baixo', e='quadril', treme=0, boca=None, olhar=(20, -6), cabeca=(0, 0, 0))), (15, 'desconfiado'), (16.5, 'susto', dict(olhar=(20, -4))), (17.7, 'desconfiado', dict(olhar=(20, -4))), (19.3, 'serio', dict(e='psiu')),
        (20.25, 'serio', dict(d='come_baixo', e='olho', boca='onda', olhar=(18, 0), cabeca=(4, 0, 6))), (20.75, 'desconfiado', dict(olhar=(-18, 0), cabeca=(-6, 0, -6))), (21.25, 'serio', dict(olhar=(18, 2), cabeca=(6, 4, 4))),
        (21.75, 'desconfiado', dict(e='aponta', olhar=(16, -8), boca='mini')), (22.25, 'bravo', dict(boca='E', cabeca=(0, -8, 0))), (22.62, 'neutro', dict(e='come_baixo', olhar=None, boca='o', cabeca=(0, -14, 0))),
        (23.05, 'susto', dict(boca='mini', e='cabeca', cabeca=(0, 10, 0))), (23.55, 'susto', dict(boca='F', olhar=(0, 14), e='susto', treme=.4)), (24.05, 'susto', dict(boca='onda', olhar=(0, 22), treme=0, e='barriga', cabeca=(0, 18, 0))), (24.45, 'susto', dict(olhar=(0, 0), boca='O', cabeca=(0, -6, 0)))]),
    'cq_lucas': dict(quem='lucas', aparece=[(0, 24.74), (43.1, 50.4)], pulos=[16.55, 23.6, 48.5], roteiro=[
        (-1, 'sorriso', dict(e='frente', d='conta', olhar=(-12, 0))), (2.5, 'espanto', dict(olhar=(-18, 4))), (3.4, 'nervoso', dict(d='cabeca')), (4.3, 'amarelo', dict(olhar=(-10, 0), d='conta')),
        (6.05, 'sorriso', dict(olhar=None, e='quadril', d='aberto')), (6.45, 'espanto', dict(cabeca=(0, -8, 0), d='coracao')), (6.85, 'nervoso', dict(cabeca=None, d='cabeca', olhar=(10, 0))), (8.2, 'amarelo', dict(olhar=(-14, 2), d='quadril')), (10.9, 'nervoso', dict(e='boca')), (12.2, 'susto'),
        (12.95, 'nervoso', dict(olhar=None, e='aberto', d='aberto')), (13.35, 'nervoso', dict(d='coracao', e='aberto')), (13.60, 'serio', dict(d='coracao', e='coracao', boca=None)), (14.02, 'nervoso', dict(nega=1, e='conta', d='conta')), (14.60, 'amarelo', dict(nega=0, e='ombros', d='ombros')),
        (15.2, 'nervoso', dict(olhar=(18, 0), e='quadril', d='solto')), (16.50, 'susto', dict(cabeca=(-16, 0, -8), e='susto', d='susto', treme=.3)), (17.60, 'espanto', dict(treme=0, cabeca=(-8, 0, -4), e='solto', d='solto')),
        (18.15, 'desconfiado', dict(olhar=(20, 0), cabeca=None, d='quadril')), (18.85, 'deboche', dict(d='aponta', olhar=(18, 0))), (19.45, 'deboche', dict(cabeca=(6, 0, 6))), (19.95, 'revira', dict(olhar=(0, -24), d='ombros')),
        (20.6, 'nervoso', dict(olhar=(-14, 4), d='cabeca', cabeca=None)), (22.6, 'espanto', dict(olhar=(-18, 4))), (23.5, 'susto', dict(e='cabeca', d='cabeca')), (24.0, 'susto', dict(treme=.4)),
        (43.0, 'sorriso', dict(treme=0, e='quadril', d='conta', olhar=(-14, 2), cabeca=None)), (45.2, 'nervoso', dict(olhar=(-16, 4))), (46.8, 'amarelo', dict(d='cabeca')), (48.25, 'susto', dict(e='susto', d='cabeca')), (49.3, 'nervoso', dict(nega=1))]),
    'cq_marcao': dict(quem='marcao', aparece=[(0, 24.74), (43.1, 50.4)], pulos=[16.50, 16.86, 17.22, 23.7, 48.5], roteiro=[
        (-1, 'confiante', dict(e='quadril', d='frente', olhar=(-14, 0))), (2.6, 'sorrateiro', dict(olhar=(14, -10))), (4.3, 'deboche', dict(olhar=(16, -8))), (7.15, 'confiante', dict(olhar=None, d='aberto')), (7.55, 'espanto', dict(e='susto', d='susto', cabeca=(0, -8, 0))),
        (7.90, 'amarelo', dict(e='cabeca', d='quadril', cabeca=None)), (8.4, 'sorrateiro', dict(olhar=(16, -12), boca='mini')), (12.2, 'espanto', dict(boca=None, olhar=(-18, 4))), (13.2, 'desconfiado', dict(olhar=(-18, 0), d='quadril', e='quadril')),
        (14.95, 'serio', dict(olhar=None, d='coracao')), (15.50, 'bravo', dict(d='coracao', e='coracao')), (15.95, 'bravo', dict(e='apontacima')), (16.30, 'serio', dict(e='ombros', d='ombros', cabeca=(0, 20, 0), boca='gritoF')),
        (16.47, 'grito', dict(e='cima', d='cima', treme=1, cabeca=(0, -12, 0), boca='gritoO')), (16.58, 'grito', dict(boca='grito')), (16.78, 'grito', dict(boca='gritoF')), (16.87, 'grito', dict(boca='gritoO')), (17.06, 'grito', dict(boca='gritoE')), (17.25, 'grito', dict(boca='gritoE')), (17.42, 'grito', dict(boca='gritoO')),
        (17.60, 'berro', dict(boca=None, treme=.3, cabeca=None)), (18.10, 'bravo', dict(treme=0, e='quadril', d='quadril')), (18.80, 'nervoso', dict(olhar=(-12, 0))), (19.40, 'amarelo', dict(olhar=(-18, 0), d='cabeca')), (20.0, 'nervoso', dict(olhar=(16, -8))),
        (20.6, 'sorrateiro', dict(olhar=(16, -10), boca='mini', d='quadril')), (22.6, 'espanto', dict(olhar=(-18, 4), boca=None)), (23.6, 'susto', dict(e='cabeca', d='cabeca')), (24.1, 'susto', dict(treme=.4)),
        (43.0, 'confiante', dict(treme=0, e='quadril', d='quadril', olhar=(-14, 2))), (45.5, 'sorrateiro', dict(olhar=(14, -10))), (48.3, 'susto', dict(olhar=(-16, 4), e='cabeca', d='cabeca'))]),
    'cq_beto_fim': dict(quem='beto', aparece=[(43.1, 50.4)], pulos=[48.62], roteiro=[
        (42, 'confiante', dict(**PEITO, vivo=.4)), (43.8, 'confiante', dict(e='apontacima', cabeca=(0, -6, 4))), (44.35, 'deboche', dict(e='quadril')), (44.75, 'sorriso', dict(e='come_baixo', cabeca=(0, 0, 0))), (45.35, 'sorriso', dict(**COME)), (45.75, 'riso', dict(boca='A', cabeca=(0, -8, 0))),
        (46.06, 'sorriso', dict(boca='onda', cabeca=(0, 14, 0))), (46.35, 'sorriso', dict(boca='mini')), (46.65, 'riso', dict(boca='onda', cabeca=(0, 2, 4))), (47.10, 'sorriso', dict(boca='mini', cabeca=(0, 4, -3))), (47.60, 'neutro', dict(boca='onda', cabeca=None)), (48.00, 'confuso', dict(boca='F')),
        (48.25, 'espanto', dict(d='puxa1', boca='F', olhar=(18, 4))), (48.62, 'susto', dict(d='puxa2', boca='F', cabeca=(-12, -4, -6))), (49.10, 'susto', dict(olhar=(0, 0), d='puxa2', treme=.3)), (49.60, 'espanto', dict(olhar=(0, 0), treme=0)), (49.95, 'tedio', dict(boca='F'))]),
    'cq_bebe1_fim': dict(quem='bebe1', aparece=[(43.1, 50.4)], pulos=[48.4], roteiro=[
        (42, 'serio', dict(**CAMA, d='conta')), (44.2, 'deboche', dict(olhar=(16, -8))), (45.8, 'desconfiado'), (48.3, 'susto', dict(d='susto', e='susto')), (49.3, 'riso', dict(olhar=None))]),
    'cq_bebe2_fim': dict(quem='bebe2', aparece=[(43.1, 50.4)], pulos=[48.5], roteiro=[
        (42, 'sorriso', dict(**CAMA, e='aberto', d='aberto')), (43.9, 'riso', dict(e='cima')), (45.9, 'sorriso', dict(olhar=(16, -8), e='boca')), (48.35, 'espanto', dict(e='susto', d='susto')), (49.2, 'riso', dict(e='cima', d='cima'))]),
    # ---------------------------------------------------------------- a maternidade
    'cq_medica': dict(quem='medica', aparece=[(24.6, 28.7), (36.2, 41.3)], pulos=[], roteiro=[
        (24, 'sorriso', dict(e='aberto', d='aberto')), (24.75, 'dormindo', dict(e='conta', d='conta', boca=None)), (25.15, 'sorriso'), (25.5, 'confiante', dict(nega=1)), (25.95, 'sorriso', dict(nega=0, d='quadril')), (26.2, 'confiante', dict(e='apontacima')), (26.75, 'sorriso', dict(e='conta', d='conta')),
        (27.22, 'riso', dict(e='aponta', d='aberto')), (27.80, 'riso', dict(e='cima', d='cima')), (28.3, 'confiante'),
        (36.2, 'riso', dict(e='cima', d='cima')), (36.95, 'sorriso', dict(e='aberto', d='aberto', olhar=(-8, 18))), (37.6, 'confiante', dict(e='aponta')), (39.2, 'espanto', dict(d='aponta', e='quadril', olhar=(10, 18))), (40.5, 'confiante', dict(d='quadril', olhar=None))]),
    'cq_beto_cama': dict(quem='beto', aparece=[(24.6, 28.7), (36.2, 43.3)], pulos=[27.9], roteiro=[
        (24, 'nervoso', dict(**CAMA, e='barriga', d='barriga', olhar=(14, 0))), (25.1, 'triste'), (25.7, 'sorriso', dict(olhar=(16, 0))), (26.4, 'confuso', dict(d='conta')), (26.95, 'espanto', dict(e='susto', d='susto')), (27.8, 'susto', dict(treme=.5, olhar=None, e='cabeca', d='cabeca')), (28.2, 'grito', dict(boca='grito')),
        (36.1, 'dormindo', dict(treme=0, e='solto', d='solto', cabeca=(0, 10, 12), boca='onda')), (36.7, 'nervoso', dict(cabeca=None, boca=None, olhar=(0, 22))), (37.9, 'espanto', dict(olhar=(-10, 22))), (39.4, 'confuso', dict(olhar=(14, 22), d='cabeca')), (41.2, 'bravo', dict(olhar=(18, 0), d='aponta')), (42.4, 'serio', dict(olhar=(18, 2)))]),
    'cq_bebe1': dict(quem='bebe1', aparece=[(36.2, 43.3)], pulos=[38.35, 38.65], roteiro=[
        (36, 'dormindo', dict(**CAMA, e='solto', d='conta')), (36.65, 'neutro'), (37.5, 'serio', dict(d='cima', cabeca=(0, -4, 4))), (37.95, 'bravo', dict(d='frente', cabeca=(0, 6, -4))), (38.25, 'serio', dict(d='cima')), (38.5, 'bravo', dict(d='frente')), (38.8, 'deboche', dict(d='conta', cabeca=(0, 0, 4))), (39.5, 'deboche', dict(olhar=(16, 0))),
        (41.2, 'serio', dict(olhar=(16, -12), d='apontacima')), (42.4, 'deboche', dict(d='cima'))]),
    'cq_bebe2': dict(quem='bebe2', aparece=[(36.2, 43.3)], pulos=[39.5, 40.5], roteiro=[
        (36, 'dormindo', dict(**CAMA, e='solto', d='solto')), (36.8, 'sorriso'), (39.2, 'riso', dict(e='cima', d='aberto')), (39.85, 'confiante', dict(e='cabeca', d='quadril', cabeca=(0, -4, -6))), (40.45, 'riso', dict(e='cima', d='cima', cabeca=(0, -6, 6))), (41.2, 'sorriso', dict(olhar=(12, -14), e='aberto', d='aberto', cabeca=None)), (42.4, 'riso')]),
    'cq_lucas_b': dict(quem='lucas', aparece=[(41.1, 43.3)], pulos=[42.3], roteiro=[
        (41, 'sorriso', dict(e='frente', d='frente', olhar=(-8, 18))), (41.65, 'espanto', dict(olhar=(-10, 18), e='boca')), (42.05, 'nervoso', dict(olhar=(20, 0))), (42.40, 'susto', dict(e='susto', d='susto', olhar=(18, 0), treme=.3)), (42.80, 'susto', dict(olhar=None, giro=-14, treme=0)), (42.98, 'dormindo', dict(giro=-24, e='aberto', d='aberto'))]),
    'cq_marcao_b': dict(quem='marcao', aparece=[(41.1, 43.3)], pulos=[42.36], roteiro=[
        (41, 'confiante', dict(e='quadril', d='quadril', olhar=(-10, 18))), (41.7, 'confuso', dict(olhar=(-14, 18), d='cabeca')), (42.10, 'amarelo', dict(olhar=(-20, 0))), (42.42, 'susto', dict(e='susto', d='susto', olhar=(-18, 0), treme=.3)), (42.84, 'susto', dict(olhar=None, giro=14, treme=0)), (43.02, 'dormindo', dict(giro=24, e='aberto', d='aberto'))]),
    # ---------------------------------------------------------------- a casa
    'cq_beto_casa': dict(quem='beto', aparece=[(28.2, 30.6)], pulos=[29.95], roteiro=[
        (28, 'sorriso', dict(e='quadril', d='solto')), (28.75, 'neutro', dict(e='barriga')), (29.1, 'nervoso', dict(e='barriga', d='boca', lean=4)), (29.45, 'nervoso', dict(boca='mini', cabeca=(0, 10, 0), treme=.4)), (29.72, 'susto', dict(boca='onda', e='boca', d='boca')), (30.0, 'grito', dict(boca='F', lean=14, cabeca=(0, 26, 10), treme=.7))]),
    'cq_gravido': dict(quem='gravido', aparece=[(30.0, 33.1)], pulos=[31.2, 31.6, 32.0], roteiro=[
        (30, 'confiante', dict(anda=.5, e='solto', d='solto')), (30.85, 'sorriso'), (31.12, 'espanto', dict(anda=None, e='empurra', d='empurra', cabeca=(0, 14, 0))), (31.45, 'confuso', dict(olhar=(0, 22))), (31.75, 'grito', dict(boca='dentes', treme=.8, e='empurra', d='empurra', cabeca=(0, -8, 0))), (32.35, 'grito', dict(boca='grito', e='cima', d='cima')), (32.7, 'tedio', dict(boca=None, treme=0, e='solto', d='solto', cabeca=(0, 12, 8)))]),
    'cq_gravido_sofa': dict(quem='gravido', aparece=[(32.6, 36.6)], pulos=[35.3], roteiro=[
        (32, 'triste', dict(pernas='cadeira', e='barriga', d='barriga', olhar=(0, 8))), (33.2, 'tedio', dict(cabeca=(0, 8, 8))), (33.75, 'desconfiado', dict(olhar=(12, -18), cabeca=None)), (34.2, 'espanto', dict(olhar=(14, -22), e='aberto')), (34.75, 'sorriso', dict(e='ombros', d='ombros', olhar=(14, -22))),
        (35.2, 'riso', dict(e='cima', d='cima', olhar=None)), (35.75, 'sorriso', dict(e='cima', d='apontacima', olhar=(14, -22)))]),
}
