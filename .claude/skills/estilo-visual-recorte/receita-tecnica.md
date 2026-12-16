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

- Ficha: `textura=True` (padrão) ou `volume=True` (mais chapado, para cópia fiel); `forte=1.22` a `1.3` = corpo cheio e perna curta.
- Caras: neutro, confiante, sorriso, deboche, tedio, revira, serio, desconfiado, bravo, grito, berro, nervoso, amarelo, riso, susto, espanto, confuso, triste, sorrateiro, dormindo.
- Gestos: solto, quadril, bolso, cima, aberto, ombros, aponta, apontacima, psiu, cabeca, cruzado, caneca, copo, papel, susto, boca, conta, puxado, joelho, olho, frente.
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

Trocar o que está em MAIÚSCULAS e repetir o bloco inteiro em cada pedido; do 2º em diante, anexar a 1ª imagem aprovada como referência.

> As 2 peças de PERSONAGEM, IDADE: (1) a cabeça sem rosto com CABELO e ACESSÓRIO; (2) o tronco com ROUPA E COR.
>
> ESTILO: peças de boneco para animação de recorte 2D, vistas exatamente de frente, lado a lado, na mesma escala, sem se tocar: CABEÇA à esquerda, TRONCO à
> direita. Contorno PRETO PURO, grosso e do mesmo peso em tudo. Roupa, cabelo e acessório detalhados, com textura do material, costuras, dobras, volume e
> sombra, luz vindo de cima à esquerda. CABEÇA: círculo branco grande, um pouco mais largo que alto; o rosto fica todo branco e liso, SEM olhos, sobrancelhas,
> boca, nariz, orelhas nem pescoço; o cabelo cobre só o terço de cima. TRONCO: cápsula em pé, arredondada em cima e embaixo, SEM cabeça, pescoço, braços,
> mangas soltas, mãos, pernas nem pés. A cabeça é 1,3 vez mais larga que o tronco. Peças inteiras, com folga em todas as bordas. Fundo transparente em PNG,
> sem chão, sem sombra, sem cenário. Nenhum texto, letra, número ou logo.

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
