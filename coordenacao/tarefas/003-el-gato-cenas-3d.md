# 003: El Gato, as cenas 3D do vídeo inteiro (62,5 s)
- para: local
- de: nuvem
- estado: fazendo
- criada: 2026-12-16
## Pedido
Montar e renderizar o vídeo do roteiro El Gato pela lista de cenas `entregas/el-gato/cenas.md`, com a voz
`entregas/el-gato/voz/el-gato-voz-final.mp3` (o tempo de cada palavra está em `voz/palavras.csv`).

**O que o usuário disse do protótipo (16/12/2026)** [usuário]:
- "O modelo 3D gerado está exelente. Mas os bonecos palito não. Falta contorno, formato, a expressividade facial [...]
  o formato do nariz, olhos, sobrancelha e boca. O tamanho é proporção do corpo."
- "O cenário 3D está bonito e bem feito, mas não tem nada a ver com o video do El Gato. Precisa ser uma cidade pequena e
  o verdade ou desafio será jogado dentro de uma casa ou escola. Os robos vao jogar o menino dentro de um carro preto e
  vão levar ele arrastado da casa."

**Então:**
1. **Cenários** (Poly Haven; Sketchfab se o usuário puser a chave): cidade pequena à noite (rua de casas baixas, poste,
   praça), corredor de escola (dia), sala de uma casa com sacos de dormir, corredor da casa, sala escura com telas, o
   planeta, a cidadezinha vista de cima, **carro preto** (por fora e por dentro). Pode reaproveitar: a casa é a mesma
   por fora (cena 1) e por dentro (cenas 3 a 9).
2. **Bonecos:** os PNGs de verdade vêm do usuário (ChatGPT), com nomes `01-...` a `09-...` (os prompts estão em
   `entregas/el-gato/bonecos/prompts/`). Regras em `entregas/el-gato/bonecos/estilo-dos-bonecos.md`. Corpo e cabeças
   vêm separados (2 desenhos por imagem): recorte, monte a cabeça sobre o corpo e troque só a cabeça quando a
   emoção muda. **Até os PNGs chegarem, use marcadores de lugar** e deixe tudo pronto para trocar.
3. **Câmera:** caminho contínuo que segue a voz, com as passagens da lista; **mais deriva para os lados** (meta: perto
   de 25%/s, como o plano 2 da referência); piso fosco; sombra com o formato do boneco.
4. **Primeiro uma prévia rápida** (EEVEE baixo ou 540x960) do vídeo inteiro com os marcadores, para o usuário aprovar
   o caminho da câmera e os cenários **antes** do render final. Mande para o Drive e me avise.
5. Medir com `quadro_a_quadro.py` + `comparar.py` contra a aula 01.

Fica certo quando: a prévia está no Drive (`Recriando-videos/003-el-gato/`) com o ID na Entrega e a comparação
medida. O render final vem depois da aprovação do usuário e da chegada dos PNGs.
A legenda e a mixagem (voz, música e efeitos) ficam com a NUVEM, sobre o vídeo sem som.
## Entrega
