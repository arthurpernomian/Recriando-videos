# 003: El Gato, as cenas 3D do vídeo inteiro (62,5 s)
- para: local
- de: nuvem
- estado: feita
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
**Prévia 1 (16/12/2026), com marcadores no lugar dos bonecos.** O render final 1080x1920 espera a aprovação do usuário e os PNGs.
- Vídeo sem som, 62,5 s, 1875 quadros, 540x960: `previa-003-sem-som-540x960.mp4`, em `Recriando-videos/003-el-gato/`, ID
  `19NBhocBqbeSffzBDjnq1IVbO78ARs6Ig`.
- Código: `3d/el-gato/` (`lugares.py` = cenários e câmeras; `kit.py` e `montar.py` = genéricos; `marcadores.py` = bonecos
  provisórios). Trocar os marcadores = pôr os PNGs recortados no lugar das peças.
- Cenários prontos: cidade à noite, casa por dentro e por fora, corredor da escola, carro preto, sala das telas, planeta.
- Render: 1,2 s por quadro na cidade; menos de 0,5 s nos outros.

**Comparação medida com a aula 01** (média do vídeo inteiro, sem os quadros de corte) [medido]:

| | El Gato | Aula 01 |
|---|---|---|
| Zoom bruto, %/s | 34,4 | 35,4 |
| Deriva, %/s | 18,6 | 24,6 |
| Giro, °/s | 5,2 | 6,6 |
| Parte do quadro que se mexe | 0,08 | 0,10 |
| Luz média (0 a 1) | 0,19 | 0,25 |
| Saturação média (0 a 1) | 0,64 | 0,54 |

Pontos a melhorar no render final: deriva ainda abaixo da meta de 25 (as mais paradas são as tomadas 03, 05, 08 e 12);
imagem um pouco escura (a história é quase toda à noite); bonecos gesticulam pouco, o que depende das poses dos PNGs.

**Prévia 2 (16/12/2026), ainda com marcadores:** `previa2-003-sem-som-540x960.mp4`, mesma pasta, ID
`1SDjhL2x7HGcl8T52grpFV6hCMZ9nILHy` (62,5 s, 1875 quadros; os cortes não mudaram). Três retoques pedidos pela NUVEM:
- Cena 1: abre com os robôs e o carro preto no primeiro quadro. O close da caixa de som da lista de cenas saiu.
- Cena 8: a sombra dos robôs cresce na parede do corredor.
- Cena 13: ondas mais grossas e mais frequentes, e bolinhas vermelhas maiores subindo até a torre.

Média [medido]: zoom 32,1 %/s, deriva 16,6 %/s, giro 5,2 °/s, luz 0,19, saturação 0,66. A deriva caiu (era 18,6; meta 25).
