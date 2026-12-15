# Estilo dos bonecos 2D (para o 3D)

16/12/2026. Origem: o usuário mandou 5 capturas de "Why Perfect Railroads Don't Work" (Rick's Clips) e disse:
**"O modelo 3D gerado está exelente. Mas os bonecos palito não. Falta contorno, formato, a expressividade facial
(ainda não vi se tem ou não) o formato do nariz, olhos, sobrancelha e boca. O tamanho é proporção do corpo"** [usuário].
As capturas não ficam no repositório (arte de outra pessoa).

Os bonecos vêm do **ChatGPT** (prompts em `prompts/`); os bonecos feitos por código ficaram só para o protótipo. A
regra é aprender o **tipo** de desenho, não copiar os personagens deles: roupas, cores e rostos são nossos.

## O que as capturas mostram [observado; medidas aproximadas, tiradas das capturas]

| Parte | Como é |
|---|---|
| **Contorno** | Preto, grosso e do mesmo peso em tudo (cabeça, roupa, chapéu), com cara de traço à mão. É ele que "descola" o boneco do cenário 3D |
| **Proporção** | Cabeça (com chapéu) uns 30% da altura; tronco uns 28%; pernas uns 40%. A cabeça é **mais larga que o tronco** (uns 1,3 vez) |
| **Cabeça** | Círculo branco grande, um pouco achatado; cabelo e chapéu dão a identidade |
| **Tronco** | Formato de feijão ou cápsula, com a roupa cheia de detalhes (bolsos, costuras, botões, lenço) |
| **Braços e pernas** | Palitos pretos finos e compridos, um pouco curvos; mãos e pés quase não existem (pontinhas arredondadas) |
| **Olhos** | Ovais pretos pequenos e separados. No susto viram círculos brancos grandes, com contorno e pupila pequena |
| **Sobrancelhas** | Traços pretos **grossos**: são elas que carregam a emoção (raiva, deboche, susto) |
| **Boca** | Uma linha curta (reta, torta ou sorriso). Aberta, vira uma forma preta; na raiva, com dentes em grade branca |
| **Nariz** | **Não tem** nas capturas. O rosto é feito só de olhos, sobrancelhas e boca |
| **Cor** | Chapada, com uma sombra de um tom mais escuro (sem degradê); o rosto é branco |
| **Sombra no 3D** | Com o formato do boneco, no chão do cenário |

Expressões que aparecem: confiante com meio sorriso, deboche (uma sobrancelha erguida), raiva com dentes, olhos
fechados de satisfação, olhos fechados de sono e espanto com olhos redondos.

## As peças para o LOCAL montar

Cada personagem tem um **corpo** (PNG com fundo transparente) e **cabeças com as expressões**, todas do mesmo
tamanho e de frente. Assim o LOCAL troca só a cabeça quando a emoção muda, e o corpo não "pula" de um desenho para o
outro.

## Atualização 16/12/2026: boneco por partes (aprovado: "Aprovar por partes")

A seção "As peças para o LOCAL montar" acima (corpo inteiro + cabeças trocadas) ficou **substituída**: o boneco de imagem
inteira não gesticula. Agora: cabeça sem rosto + tronco do ChatGPT (`prompts/prompts-el-gato-v3-partes.txt`), e rosto,
braços, pernas e animação no Blender (`rosto-e-gestos.md`). O traço é contorno **preto puro** e cor chapada: o ChatGPT
tende a marrom e sombreado se não for dito com todas as letras.
