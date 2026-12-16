"""Corpo padrão dos próximos vídeos: o do El Gato ("A", escolhido pelo usuário em 16/12/2026), com a cabeça um pouco menor e levemente oval.
Uso no elenco.py: FICHAS = {'beto': dict(PADRAO, png='P01-beto'), 'marcao': dict(FORTE, png='P03-marcao')}"""
PADRAO = dict(textura=True, forte=1.22, cabeca_w=352, cabeca_alta=1.07)
# forte: tronco, braços e pernas crescem juntos; a cabeça fica igual
FORTE = dict(PADRAO, tronco=(410, 405), ombro_x=150, perna_x=84, membro=44, alcance=1.3)
