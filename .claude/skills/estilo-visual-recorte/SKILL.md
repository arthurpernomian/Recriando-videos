---
name: estilo-visual-recorte
description: Use when planning, building, rendering or reviewing any video with 2D cut-out characters inside 3D scenes (Recriando-videos, El Gato, astronauta, Shorts novos), including prompts de imagem dos bonecos, cenário, luz, sombra, textura, câmera, expressão, animação, cor, música, trilha, efeitos sonoros, mixagem, áudio, prévia ou vídeo final no Blender.
---

# Estilo visual: bonecos 2D recortados num mundo 3D

Decisões aprovadas pelo usuário em 16/12/2026. **Valem para todo vídeo novo deste estilo, sem perguntar de novo.** Só mudam
quando o usuário pedir; a mudança entra aqui no mesmo dia, com a data.

**Ideia central:** quem dá realismo é a **luz recortada** (sombras duras com forma) e quem dá vida é a **cara do boneco**. Textura ajuda,
mas não substitui nenhuma das duas.

**Base de todo vídeo novo:** a recriação do astronauta aprovada pelo usuário (prévia 6, cor 1) e as decisões daqui. O El Gato é outro vídeo em
produção, com história própria: não serve de base nem de comparação.

**OBRIGATÓRIO: abrir as imagens da [biblioteca visual](biblioteca/LEIAME.md)** antes de pedir personagem, iluminar, escolher material ou planejar câmera, e
comparar cada teste com elas. Texto não basta.

Números, funções e comandos: [receita-tecnica.md](receita-tecnica.md). Leia antes de montar ou renderizar.
Não vale para os Shorts 2D do Kromo nem para o Kromo de blocos: lá valem as regras daquele repositório.

## O que todo plano de cena traz

Preencha os 9 itens para cada cena, nesta ordem. Item vazio = cena incompleta.

1. **Frase e foco:** a fala, os tempos da voz e quem ela cita. A câmera vai até essa pessoa ou objeto.
2. **Personagens:** peças, cor do corpo + 1 acessório que identifica, altura, onde pisam.
3. **Atuação:** cara, gesto e olhar a cada 0,3 a 0,5 s; o que faz quem só escuta.
4. **Cenário cheio:** o que aparece perto, no meio e no fundo. Nenhum quadro com fundo vazio.
5. **Superfícies:** material de cada parede, piso e objeto grande (relevo, brilho, reflexo).
6. **Luz recortada:** de onde vem a luz dura, que forma ela desenha (janela, viga, grade) e onde a sombra cai.
7. **Câmera:** início, fim, aproximação, inclinação e a passagem para a cena seguinte.
8. **Som:** o que a música faz, os efeitos de cada ação com o tempo, e onde entra o silêncio.
9. **Conferência:** os avisos de corte e os números do fim desta página.

## Personagens

- **Do ChatGPT vem só:** cabeça **sem rosto** + tronco com a roupa, 2 peças por imagem, PNG transparente. O usuário gera; eu escrevo o
  pedido completo (modelo na receita). Rosto, braços, pernas e animação são meus.
- **Corpo padrão (16/12/2026, usuário):** o de [corpo.jpg](biblioteca/corpo.jpg), escolhido por ele ("Fique com a A"), com a cabeça **um pouco menor** que a do
  El Gato. Cabeça levemente oval, nunca uma bola perfeita; tronco curto com a roupa no formato natural dela; pernas finas e compridas. **Proibido esticar
  o tronco ou a cabeça** (o usuário achou horrível e mandou apagar).
- **Personagem forte:** aumentar junto **tronco, braços e pernas** (`FORTE` em `fichas.py`), nunca só o tronco; a cabeça fica igual.
- **Roupa rica é obrigatória:** 5 ou 6 peças e detalhes descritos no pedido (tecido, costura, botão, bolso com objeto, desgaste, mancha), com textura real do
  material. Roupa chapada ou genérica = refazer.
- Braços e pernas pretos e grossos com mão redonda; contorno **preto puro e grosso**; sem nariz; corpo roliço e rosto com sombra suave embaixo.
- **Menina e mulher:** cabelo liso. Roupas comuns da história, sem marca nem texto.
- **Pessoa real** (foto enviada): entra intacta, nunca riscada nem deformada; lembrar da autorização antes de publicar.
- **Robô, carro, monstro e objeto que age:** 3D de verdade, com juntas e sombra. Nunca cartão nem imagem plana.
- Desenho sempre nosso; não copiar personagem protegido.

## Expressão e movimento

- **Sobrancelha e olho contam a emoção.** Susto: olho em círculo, pupila pequena, riscos na cabeça. Raiva: sobrancelha para dentro e dentes em
  grade. Nervoso: gota e boca ondulada. Grito: olhos `> <`, boca enorme, braços para cima, tremor.
- Boca por sílaba, pelo arquivo de palavras. Cara nova a cada 0,3 a 0,5 s, com 1 quadro do meio. Braço novo a cada ~0,5 s, passando do ponto e voltando.
- Quem escuta pisca, respira, olha para quem fala e reage na virada. **Nada fica parado mais de 0,5 s.**
- Gesto combina com a frase; balanço demais sem motivo é defeito.
- **Da aula 02** (16/12/2026, `aulas/02-animacao-de-personagens/aula.md`):
  - **Antecipação** antes de toda ação forte (puxa o braço antes de apontar, abaixa antes de pular, fecha os olhos antes de gritar).
  - **Acelera e freia:** nada começa nem para de repente. Gesto rápido em 4 a 8 quadros; robô e coisa pesada em 12 a 20.
  - **Arcos:** braço e cabeça andam em curva. **Exagero:** a pose de susto é o dobro do razoável (no celular o pequeno some).
  - **Gesto na sílaba forte** da frase, não no começo dela. **Ação secundária** pequena enquanto fala (caneca, tablet, coçar a cabeça).
  - **A emoção vem em ordem:** olhos (1 a 3 quadros antes) → sobrancelhas → boca. Um lado do rosto um pouco diferente do outro.
  - **Piscar** a cada 2 a 6 s, em 3 a 4 quadros (abre mais devagar do que fecha), e também quando a cabeça vira.
  - **Boca pela forma do som**, não só abre e fecha: formas do Rhubarb Lip Sync (grátis, modo fonético serve para português); nas pausas, fecha.
  - **Robôs 3D:** esqueleto e movimentos-base do Mixamo (grátis), depois ajuste à mão; pé nunca escorrega.

## Cenário, luz e cor

- **Poucos lugares, muito cheios.** Fora: rua, casas, grama, árvores, lago, morros, nuvens. Dentro: objetos da história nas paredes e no chão.
- **Nenhuma superfície lisa de plástico:** relevo leve, junta, desgaste, brilho irregular. Piso e metal refletem a cena.
- **Tecido e móvel têm volume:** cama, saco de dormir, almofada com gomos, dobras, costura, zíper.
- **Luz:** 1 foco duro recortado por janela ou viga + pouca luz de enchimento + lâmpadas quentes pequenas. A sombra do boneco cai dura no chão e na
  parede. Se a sombra não aparece, baixe o enchimento antes de subir o foco.
- **Rosto sempre legível,** mesmo à noite, e nunca com uma sombra reta cortando a cara ao meio.
- **Cor suave** (escolha do usuário: "A 1, mais suave"). Halo leve só em volta do que brilha.

## Câmera

- Um caminho contínuo: já está andando no primeiro quadro e ainda anda no último. Aproxima, desliza e **inclina**.
- Rosto de quem a frase cita com ~40% da largura; plano aberto só para mostrar o lugar.
- Passagens: voo (a câmera viaja sem corte de um lugar ao outro), atravessar objeto (entra numa tela, janela ou cano e sai na cena seguinte),
  fusão de 0,3 s. Corte seco só no susto.
- Boneco citado aparece **inteiro**. Só pode sair pela lateral quem a câmera está deixando para trás.

## Legenda (16/12/2026, usuário)

- **Pequena**, branca com contorno preto, 2 a 4 palavras por vez, embaixo do rosto. **Palavras de impacto ou importantes em vermelho.** Ferramenta: `3d/som/legenda.py`.

## Som (extremamente importante para o usuário)

- **OBRIGATÓRIO em todo vídeo:** seguir o [guia de áudio](guia-de-audio.md) do usuário e a [receita de som](receita-de-som.md). Vídeo sem o som novo não está pronto.
- Música que chama atenção, com tema próprio e uma virada em cada virada da história; efeito em quase toda ação, em camadas nas pancadas grandes.
- Silêncio curto antes das maiores pancadas. **O narrador é sempre o mais alto:** 5 dB acima do fundo enquanto fala (usuário, 16/12/2026).

## Abertura

- **Os 2 primeiros segundos prendem:** começa colado no rosto ou no objeto mais ameaçador ou estranho da história, encarando a câmera, com luz acendendo e pancada
  de som; depois recua de uma vez e mostra o lugar (aprovado no El Gato: a cara do robô).

## Antes de mandar ao usuário

1. Bonecos desenhados sem erro `CORTADO` (a trava do programa).
2. `montar.py --conferir` em todos os lugares: nenhum `CORTE` de quem a frase cita, fora das passagens rápidas.
3. Folha de quadros de todas as cenas **olhada de verdade**, ao lado da referência quando houver: fundo vazio? sombra dura? rosto legível? pés no chão?
4. Prévia em **720x1280**, 30 quadros por segundo. **1080x1920 só no vídeo final**, depois da aprovação.
5. Medir câmera, movimento, luz e cor e dizer o que ainda está diferente, sem esconder.
6. Som conferido pela receita (palavras entendidas, volume, viradas no lugar) e ouvido pelo usuário.
7. Se algo vai sair diferente do pedido, avisar **antes** e dizer por quê.
