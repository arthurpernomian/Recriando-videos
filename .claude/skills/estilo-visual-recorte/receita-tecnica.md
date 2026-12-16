# Receita técnica do estilo

Código em `3d/el-gato/` (serve para qualquer vídeo; cada vídeo tem a sua pasta com `lugares.py` e `elenco.py`). O exemplo a seguir é o do
astronauta aprovado, só no PC do usuário (privado): `teste-astronauta-PRIVADO/lugares.py` e `elenco.py`, ao lado deste repositório.

## Ferramentas

| Arquivo | Para quê |
|---|---|
| `partes.py` | separa cabeça e tronco do PNG, põe contorno, volume e acha o rosto |
| `atuar.py` | desenha a atuação quadro a quadro (molas, boca por sílaba, piscadas); para com `CORTADO` se encostar na borda |
| `elenco.py` | `FICHAS` (peças) e `ATORES` (cara, gesto e olhar por segundo) |
| `kit.py` | formas, luz, boneco na cena, câmera (`tomada`, com `gira`), `conferir_corte` |
| `materiais.py` | superfícies e luz recortada |
| `mundo.py` | ruas, lagos, grama, árvores, morros |
| `robo3d.py` | robô de metal com juntas: `criar`, `pose`, `andar`, `vivo`, `sentar` |
| `montar.py`, `previa.sh`, `juntar_tomadas.py` | render, 2 Blenders ao mesmo tempo, junção |

## Bonecos

- Ficha: `textura=True` (padrão) ou `volume=True` (mais chapado, para cópia fiel). Corpo pronto em `fichas.py`: `PADRAO` e `FORTE`.
- Caras: neutro, confiante, sorriso, deboche, tedio, revira, serio, desconfiado, bravo, grito, berro, nervoso, amarelo, riso, susto, espanto, confuso, triste, sorrateiro, dormindo.
- Gestos: solto, quadril, bolso, cima, aberto, ombros, aponta, apontacima, psiu, cabeca, cruzado, caneca, copo, papel (seguram objeto), susto, boca, conta, puxado, joelho, olho, frente.
- Alvo: 8 a 12% do boneco muda por quadro; movimento em 97 a 100% dos quadros.

## Superfícies (`import materiais as T`)

| Onde | Use |
|---|---|
| nave, porta, forro | `T.placas(cor, largura, altura, eixo)`: chapas com junta e rebite |
| piso polido | `T.marmore(passo)` |
| parede acolchoada | `T.losangos(cor)` |
| piso de borracha | `T.bolinhas(cor)` ou `T.borracha(cor)` |
| azulejo | `T.placas(cor, .2, .2, eixo, .15, 0.0, False)` |
| inox | `T.placas(cor, .9, .9, eixo, .25, .9, False)` |
| escritório | `T.carpete(cor, salpico)` |
| parede técnica | `T.canelado(cor)` |
| cama, saco, almofada | `T.tecido(cor)` em malha com gomos e dobras |
| objeto liso | `T.vivo(K.liso(...))` |
| madeira, tijolo, telha, asfalto | `K.textura(...)` do Poly Haven |

Pintura de carro e vidro ficam com `K.liso` puro. Cada lugar fechado leva uma `T.sonda(meio, alcance)` para o reflexo.

## Luz recortada

`T.recorte(de, para, força, cor, furos, barras, cone)`: `furos` desenham janelas, `barras` desenham vigas (metros na parede de destino).

```python
# sol baixo entrando pelo corredor, cortado por uma travessa e duas colunas
T.recorte((-1.2, -3.2, 2.9), (.5, 12, .4), 14000, (1, .86, .62), [],
          [(-9, 1.9, 9, .9, .7), (-1.9, -6, -.6, 6, .34), (1.1, -6, 2.4, 6, .34)], 60)
```

Para a sombra aparecer: céu/ambiente entre 0,35 e 0,55 e enchimento em até ~1/10 do foco. Piso branco com cor até 0,7, senão estoura e apaga a sombra.

**Objeto que acende a cena** (geladeira aberta, tela, celular, privada): o miolo com `K.brilho(cor, 1 a 2)` e, na frente dele,
`K.lampada('POINT', pos, 40 a 160, cor, tam=.05, alcance=4)`, com a energia animada por `K.energia(luz, [(segundo, valor)])`. `tam` pequeno = sombra dura.
Ele vira o foco principal; a janela recortada cai para uns 30% da força.

## Câmera

- `'camera'`, `'alvo'` e `'gira'` com chaves 0,4 s antes do início e depois do fim da tomada. `gira` de 5 a 20 graus, trocando de sentido.
- Médias da referência: zoom 34 a 38 %/s, deslize 25 %/s, giro 4 a 7 °/s (varia com o modo de medir: comparar sempre com a mesma conta).

## Comandos

```bash
python -X utf8 -I atuar.py elenco.py PALAVRAS.csv PASTA_DOS_PNGS recursos --escala .85   # final: 1.1
blender -b --factory-startup -P montar.py -- recursos SAIDA --lugar LUGAR --tamanho 720x1280 --conferir
bash folha.sh SAIDA LUGAR 1.2,3.4,5                                                    # quadros de teste
bash previa.sh SAIDA 720x1280 32                                                       # prévia (final: 1080x1920)
python -X utf8 -I juntar_tomadas.py SAIDA VIDEO.mp4 [AUDIO] --cor 0.78 --nitido --brilho
```

`--cor 0.78` = a cor suave do astronauta. Em cena de noite azulada, conferir a saturação medida (alvo 0,54 a 0,61). `previa.sh` tem a lista de
lugares e tomadas do El Gato: adaptar para o vídeo novo. O render retoma de onde parou; apagar a pasta quando a cena mudar.
Mudou o boneco? Rodar `atuar.py` de novo antes do render.

## Modelo do pedido de imagem (um por personagem)

**Não descrever o formato: mandar EDITAR uma imagem aprovada.** Descrever ("ovo", "cápsula", "comprido", até "não esticar") fez o ChatGPT errar 4 vezes seguidas.
Modelo pronto: `entregas/cachorro-quente/prompts/prompts-cachorro-quente.txt`.
- Anexar só `biblioteca/referencia-estilo.png` e pedir "edite a imagem em anexo", dizendo o que **não muda** (tamanho, formato, largura, altura, posição, contorno, rosto vazio,
  fundo) e, em duas linhas, o que **troca**: cabelo e roupa.
- Uma conversa nova por personagem. Variação de corpo (forte, grávido, bebê) em uma frase só, no fim da linha da roupa.
- Roupa com 4 a 6 detalhes concretos. Pedir primeiro só o 1º personagem e conferir.
- O resto do formato é meu: `from fichas import PADRAO, FORTE` e `'beto': dict(PADRAO, png='P01-beto')` (a cabeça menor sai daqui, não do ChatGPT).

## Defeitos que já aconteceram

| Defeito | Causa e conserto |
|---|---|
| quepe ou coque cortado reto | folha do boneco pequena; hoje a trava `CORTADO` acusa |
| metade do rosto escura, com linha reta | cartão da sombra cruzando o da frente; recuar o da sombra |
| pés afundados | base do cartão diferente de `H - OY` |
| cenário parece plástico | luz espalhada demais; usar `recorte` e baixar o enchimento |
| fundo vazio ou buraco no horizonte | rodar a folha com a câmera de cada tomada |
| câmera "parada" | falta aproximação e `gira`; chaves começando junto com a tomada |
| render parado na metade | 2 filas, e a pasta de saída retoma |
| roupa espremida ou esticada | `tronco=(largura, altura)` na ficha com a mesma proporção da peça (largura ÷ altura da imagem); `ombro_x` acompanha |
| pontinhos claros no cabelo | a imagem do ChatGPT vem ~97% opaca; o `kit.sequencia` já corrige |
| objeto solto da mão | `atuar.py` grava `<ator>.json` com mãos e boca por quadro; `prende()` em `entregas/cachorro-quente/cena/objetos.py` cola o objeto 3D |
| cena externa lenta | apagar o que a câmera nunca vê e desligar a sombra dos postes distantes |
