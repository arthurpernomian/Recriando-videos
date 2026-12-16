"""El Gato: quem é quem e o que cada um faz, pelo entregas/el-gato/bonecos/rosto-e-gestos.md (parte 3). Robôs: robo3d.py."""
FICHAS = {
    'leo': dict(png='P01-leo'), 'amigo_1': dict(png='P02-amigo-pijama-vermelho'), 'amigo_2': dict(png='P03-amiga-pijama-roxo'),
    'aluna': dict(png='P04-aluna-tiara'), 'aluno': dict(png='P05-aluno-oculos', olhos=(90, 24), sobe_sob=18),
    'gato': dict(png='P07-el-gato', tipo='capuz', cabeca_w=430), 'gato_costas': dict(png='P07-el-gato', tipo='costas', cabeca_w=430),
}
for f in FICHAS.values():  # El Gato = visual "Recorte Detalhado": mantém a textura do desenho e ganha volume
    f['textura'], f['forte'] = True, 1.22
SACO = lambda cor: dict(pernas='saco', saco=('sentado', cor))  # noqa: E731
AZUL, VERM, ROXO = (40, 92, 190), (196, 52, 44), (116, 62, 176)

ATORES = {
    'leo_escola': dict(quem='leo', aparece=[(5, 12)], pulos=[], roteiro=[
        (4, 'confiante', dict(e='bolso', d='bolso', anda=.7, vivo=1.3)), (6.6, 'sorriso'), (7.3, 'confiante', dict(d='aberto')), (7.9, 'deboche', dict(anda=None, d='quadril')),
        (8.8, 'desconfiado', dict(olhar=(-16, 0))), (9.5, 'tedio', dict(olhar=None)), (9.9, 'revira', dict(olhar=(-18, -8))), (10.1, 'revira', dict(olhar=(0, -24), cabeca=(0, -6, 6))),
        (10.35, 'revira', dict(olhar=(20, -6))), (10.55, 'deboche', dict(olhar=None, cabeca=None, e='ombros', d='ombros')), (11.1, 'confiante', dict(e='bolso', d='quadril'))]),
    'aluno-1': dict(quem='aluna', aparece=[(5, 12)], pulos=[7.95], roteiro=[
        (4, 'neutro', dict(olhar=(12, 0))), (6.4, 'desconfiado'), (7.9, 'serio', dict(d='psiu')), (8.9, 'nervoso', dict(olhar=(16, 0))), (9.7, 'serio', dict(d='conta', nega=1)), (11.1, 'nervoso', dict(nega=0))]),
    'aluno-2': dict(quem='aluno', aparece=[(5, 12)], pulos=[8.1], roteiro=[
        (4, 'sorriso', dict(olhar=(-12, 0))), (6.8, 'neutro'), (8.05, 'espanto', dict(e='psiu')), (8.7, 'serio'), (9.8, 'nervoso', dict(e='conta', d='conta', nega=1)), (11.15, 'serio', dict(nega=0))]),
    'leo_sala': dict(quem='leo', aparece=[(11, 28.4)], fala=[(11.6, 12.7), (18.9, 20.6)], pulos=[18.2, 21.66, 22.45, 22.8, 23.1], roteiro=[
        (10, 'confiante', dict(**SACO(AZUL), e='aberto', d='aberto')), (12.1, 'sorriso'), (12.9, 'riso', dict(e='joelho', d='aberto')),
        (13.7, 'nervoso', dict(e='joelho', d='cabeca')), (14.6, 'amarelo', dict(olhar=(-14, 0))), (15.4, 'nervoso', dict(olhar=(14, 0), d='boca')), (16.4, 'espanto', dict(olhar=None, e='ombros', d='ombros')),
        (17.3, 'nervoso', dict(e='joelho', d='joelho', olhar=(0, 6))), (18.14, 'riso', dict(e='ombros', d='ombros', olhar=None)), (18.8, 'sorriso', dict(e='aberto', d='aberto')), (19.6, 'deboche'), (20.2, 'confiante'),
        (20.72, 'grito', dict(e='cima', d='cima', treme=1, cabeca=(0, -10, 0))), (21.66, 'susto', dict(e='susto', d='susto', treme=.2, cabeca=None)), (23.4, 'espanto', dict(treme=0, e='joelho', olhar=(-10, 12))),
        (24.6, 'nervoso', dict(olhar=(10, 16), cabeca=(0, 12, 0))), (26.4, 'susto', dict(olhar=(14, 12), e='boca', d='boca')), (27.4, 'espanto', dict(olhar=(-16, 0), cabeca=None))]),
    'amigo_1': dict(quem='amigo_1', aparece=[(11, 35)], pulos=[14.0, 21.7, 22.5, 22.85, 23.15, 31.7], roteiro=[
        (10, 'sorriso', dict(**SACO(VERM), olhar=(14, 0))), (12.7, 'riso', dict(d='joelho')), (13.9, 'riso', dict(d='aponta')), (15.5, 'deboche', dict(d='joelho')), (16.2, 'confiante', dict(d='apontacima')), (17.4, 'deboche', dict(d='aberto')),
        (18.4, 'sorriso'), (20.5, 'espanto', dict(d='boca')), (21.7, 'susto', dict(e='susto', d='susto', olhar=None)), (23.7, 'espanto', dict(olhar=(10, 18), cabeca=(6, 14, 4), e='joelho', d='joelho')),
        (26, 'nervoso', dict(olhar=(18, 0), cabeca=None)), (28.3, 'susto', dict(e='boca', d='susto')), (31.7, 'grito', dict(e='cabeca', d='cabeca', treme=.6)), (32.6, 'susto', dict(treme=.4, cabeca=(0, 34, 0)))]),
    'amigo_2': dict(quem='amigo_2', aparece=[(11, 28.4)], pulos=[14.2, 21.74, 22.55, 22.9, 23.2], roteiro=[
        (10, 'sorriso', dict(**SACO(ROXO), olhar=(-14, 0))), (12.9, 'riso', dict(e='boca')), (14.1, 'riso', dict(e='aponta')), (15.8, 'confiante', dict(e='conta')), (16.9, 'deboche', dict(e='joelho')), (18.5, 'sorriso'), (20.6, 'espanto', dict(e='boca')),
        (21.74, 'susto', dict(e='susto', d='susto', olhar=None)), (23.8, 'espanto', dict(olhar=(-8, 18), cabeca=(-6, 14, -4), e='joelho', d='joelho')), (26.3, 'susto', dict(olhar=(-18, 0), cabeca=None, d='boca'))]),
    'leo_susto': dict(quem='leo', aparece=[(30.6, 32.9)], pulos=[31.68], roteiro=[(30, 'nervoso', dict(**SACO(AZUL), e='joelho', d='boca', olhar=(16, 0))), (31.3, 'espanto'), (31.68, 'susto', dict(e='susto', d='susto', treme=.8))]),
    'leo_arrastado': dict(quem='leo', aparece=[(32.6, 35)], fala=[], roteiro=[
        (32, 'susto', dict(pernas='soltas', debate=1, giro=-34, desloca=(-60, 120), d='puxado', e='cima', treme=.4)), (33.4, 'grito', dict(e='aberto')), (34.0, 'susto', dict(e='cima')), (34.5, 'grito')]),
    'leo_carro_a': dict(quem='leo', aparece=[(34.6, 39.5)], roteiro=[
        (34, 'susto', dict(pernas='carro', e='frente', d='conta')), (35.5, 'confuso', dict(olhar=(-14, 0))), (36.4, 'nervoso', dict(olhar=(14, 0))), (37.2, 'confuso', dict(e='ombros', d='ombros', olhar=None)), (38.2, 'espanto', dict(olhar=(-18, -4)))]),
    'leo_carro_b': dict(quem='leo', aparece=[(55, 63)], pulos=[], roteiro=[
        (54, 'confuso', dict(pernas='carro', d='boca', olhar=(16, 0))), (56.1, 'triste'), (57.2, 'susto', dict(e='susto', d='susto', olhar=(-14, 0))), (58.1, 'espanto', dict(olhar=(14, 0))), (58.9, 'nervoso', dict(e='ombros', d='ombros', olhar=None)),
        (60, 'susto', dict(e='boca', d='susto', treme=.3)), (61.4, 'espanto', dict(treme=0))]),
    'el_gato': dict(quem='gato_costas', aparece=[(38, 45)], roteiro=[
        (37, 'neutro', dict(pernas='soltas', e='frente', d='frente')), (39.6, 'neutro', dict(d='conta')), (40.2, 'neutro', dict(e='quadril', cabeca=(0, -6, 4))), (41.4, 'neutro', dict(d='apontacima')), (42.3, 'neutro', dict(d='frente', e='frente')),
        (43.3, 'neutro', dict(cabeca=(24, 0, 9), d='aberto'))]),
    'gato_calcada': dict(quem='gato', aparece=[(54, 62.6)], roteiro=[
        (53, 'serio', dict(e='bolso', d='bolso')), (59.6, 'neutro', dict(cabeca=(-8, 4, -5))), (60.6, 'sorriso', dict(d='psiu')), (61.7, 'serio', dict(cabeca=(0, 0, 4)))]),
}
