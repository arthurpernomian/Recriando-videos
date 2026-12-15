# Princípios: o que vale para qualquer vídeo

Cada princípio diz de qual aula veio.

## 1. A ordem de produção (lição 0, 15/12/2026)

Objetivo e público → roteiro e tempo → som guia (voz ou música) → visual → movimento e montagem → som final →
legenda e acabamento → conferir contra a referência com números.

- **Por quê:** o som guia define quanto dura cada momento. Imagem feita antes do som tem de ser cortada ou
  esticada depois, e o trabalho se perde.
- **Quando muda:** videoclipe e dança começam pela música; gameplay começa pela gravação do jogo.

## 2. História antes da explicação (aula 01, 15/12/2026)

Nos vídeos que explicam algo, mostre o efeito estranho primeiro e a causa depois. A pergunta aberta segura a
pessoa até a resposta. Diga a pergunta em voz alta perto da metade para renovar a atenção.

## 3. Quem se mexe é a câmera, não o boneco (aula 01)

Com bonecos simples, o movimento vem da câmera: um caminho contínuo que leva de uma cena para a outra. Use
fusão curta para passar o tempo, atravessar objetos para seguir a ação e corte seco só para susto ou fala curta.

## 4. Os primeiros 2 segundos (aula 01)

Comece pela frase mais estranha, sem apresentação nem silêncio. No Rick's Clips, a fala começa no quadro 0.

## 5. Medir o fundo do som (aula 01, correção de 16/12/2026)

Para saber quanto a música fica abaixo da voz, separe as faixas (Demucs) e compare a voz com o resto. Medir nas
pausas da fala engana: elas são curtas demais e o fim das palavras vaza para dentro delas (deu 6 dB; o certo é 17,5).

## 6. Personagens: nunca uma pessoa real sem permissão (aula 01, 15/12/2026)

Nome e rosto de alguém real (streamer, famoso) num vídeo podem render denúncia e problema de direitos. Use um
personagem inventado que lembre o tipo, nunca a pessoa.

## 7. Mistério inventado: a revelação tem de ser justa (aula 01)

Na história inventada, a explicação vira revelação. Ela tem de dar sentido ao que já apareceu, e alguma pista tem
de ter sido mostrada antes.
## 8. A câmera começa antes do corte e termina depois (tarefa 002, 16/12/2026)

O movimento de cada tomada tem de já estar andando no primeiro quadro e ainda estar andando no último.
- **Por quê:** a curva suave começa e termina parada. Se ela cabe exatamente dentro da tomada, a câmera freia em toda
  troca, e o vídeo "respira" quando deveria correr. No protótipo, isso derrubou a abertura para −19% de zoom por segundo;
  começando 0,4 s antes, foi para −41%, igual à referência [medido].

## 9. Velocidade da voz: compare sílabas, não palavras (16/12/2026)

Entre línguas, palavras por minuto enganam (em português as palavras são mais longas). Compare **sílabas por segundo**.
O Rick's Clips fala **4,45 sílabas/s** (contadas com dicionário de pronúncia; a primeira conta, 4,23, estava errada porque a ferramenta de hifenizar conta sílabas a menos em inglês) e o Jarnathan 4,32 antes do corte das pausas e 4,45 depois [medido]. Para "acelerar", corte
primeiro as pausas longas (aqui, acima de 0,38 s, a maior pausa da referência); acelerar a voz inteira a deixa robótica.

## 10. O cenário tem de contar a história (16/12/2026)

Um cenário bonito que não é o lugar da história não serve ("bonito e bem feito, mas não tem nada a ver" [usuário]). A
lista de cenas vem antes do 3D e diz o lugar de cada fala.

## 11. Traduzir para o mesmo tempo é adaptar, como na dublagem (16/12/2026)

A tradução fiel do vídeo do astronauta deu 414 sílabas: 93 s na mesma velocidade, contra 61 s do original [medido].
Para caber, encurte as frases mantendo cada informação e cada virada no lugar (ficou em 282 sílabas e 60,7 s, com a
pergunta aos 32,9 s, igual ao original).

## 12. A câmera chega perto de quem a frase cita

**Regra:** quando a fala é sobre um personagem ou um objeto, a câmera chega até ele preencher boa parte da tela (o rosto,
uns 40% da largura). Plano aberto só para mostrar onde estamos.

**Por quê:** no celular o vídeo é pequeno; um boneco em plano médio vira um ponto, e a expressão (que é a piada) some.

**De onde veio:** teste privado do astronauta, prévia 1 (16/12/2026) [medido]: cenários fiéis, mas nos momentos 17,5 s,
19,3 s e 28,0 s o original mostra o rosto de perto e a nossa mostrava plano médio; a sensação era de "câmera parada".

## 13. Boneco que fala nunca fica parado: monte por partes

**Regra:** o boneco é montado por partes (cabeça, olhos, sobrancelhas, boca, tronco, braços, pernas), cada uma animada sozinha.
Quem fala: boca a cada sílaba, troca de cara a cada frase ou virada (no Rick's Clips, ~3 por segundo), braços mudando a cada
~0,5 s, corpo balançando. Quem escuta: pisca, respira, reage de vez em quando.

**Por quê:** num vídeo curto a piada está na cara e no gesto. Uma imagem inteira só pode ser trocada por outra; ela desliza,
não se mexe. Isso parece "duro" mesmo com câmera e cenário bons.

**De onde veio:** teste do astronauta, prévia 2 (16/12/2026) [medido]: com a câmera descontada, a área do boneco que muda por
quadro foi 0,08–0,12 no original e 0,02–0,05 na nossa; o original tem movimento em 97–100% dos quadros, a nossa em 48–78%.
