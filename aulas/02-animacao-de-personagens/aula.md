# Aula 02: fluidez, riqueza de movimento e expressão no rosto

16/12/2026. Pedido do usuário: **"Analise as animações profissionais. O que eu preciso para dar fluidez e riqueza de
movimentos e expressividade facial aos bonecos e avatares?"** [usuário].

Base: as medidas quadro a quadro do Rick's Clips (aula 01, bonecos 2D por partes) e do Ryex e do Custki (avatares 3D do
Roblox; `Canal-Historias-Roblox/analises/07-quadro-a-quadro/`), mais os princípios clássicos da animação (os 12 princípios
da Disney, de Frank Thomas e Ollie Johnston, que todo estúdio usa). Tudo isto é **identidade visual** (`docs/identidades.md`),
menos a parte 5, que liga a atuação ao texto e à voz (**conteúdo**).

## 1. O diagnóstico: por que o nosso parecia duro [medido]

| | Rick's Clips | Ryex | Custki | Nossa prévia 2 |
|---|---|---|---|---|
| Área do boneco que muda por quadro (sem a câmera) | 0,08 a 0,12 | 0,03 a 0,13 | ~0 | 0,02 a 0,05 |
| Quadros com movimento | 97 a 100% | quase todos | poucos | 48 a 78% |
| Boca enquanto fala | troca a cada 2 a 4 quadros | rosto troca no corte | quase parada | não mexia |
| Cara de base | troca a cada 0,3 a 0,5 s | troca no corte ou na palavra | rara | troca por imagem inteira |

O Custki mostra que dá para ter sucesso com boneco quase parado, mas aí **a câmera e a montagem carregam tudo**. O Rick's
Clips e o Ryex mostram o contrário: o boneco nunca para. Quem quer "fluidez e riqueza" está no segundo grupo.

## 2. As 4 coisas que dão fluidez (o que mais pesa)

1. **Pose-chave + quadros do meio.** Um movimento bom é feito de poses fortes (as "chaves") e de 1 a 3 quadros de
   passagem entre elas. Pular direto de uma cara para outra parece troca de slide; com 1 quadro do meio (olho meio
   fechado antes de revirar, no Rick's Clips) parece vivo.
   *No nosso boneco:* entre duas caras, sempre 1 quadro de transição; entre duas poses de braço, 2 a 3 quadros.
2. **Tempo e espaçamento (acelera e freia).** Nada começa nem para de repente: sai devagar, acelera, freia antes de
   chegar ("ease in / ease out"). Gesto rápido = 4 a 8 quadros; gesto pesado (robô) = 12 a 20 quadros.
3. **Antecipação.** Antes da ação, um pequeno movimento para o lado contrário: abaixa antes de pular, puxa o braço para
   trás antes de apontar, fecha os olhos antes de gritar. Avisa o olho do público e dá força.
4. **Continuação e sobreposição.** As partes não param juntas: o corpo para, o braço passa um pouco e volta, o cabelo e
   o capuz chegam depois. E o "passou do ponto e voltou" (overshoot) de 1 a 2 quadros em toda pose.

## 3. As que dão riqueza (o boneco parece pensar)

- **Nunca parado ("moving hold"):** numa pose segurada, o boneco ainda respira (1 a 2% da altura), pisca e mexe de leve
  a cabeça. Regra das referências: nada parado por mais de ~0,5 s.
- **Ação secundária:** enquanto fala, faz outra coisa pequena (gira a caneca, balança o tablet, coça a cabeça).
- **Arcos:** braços e cabeça se movem em curva, nunca em linha reta.
- **Linha de ação e peso:** o corpo inteiro inclina para a emoção (para trás no susto, para a frente na raiva); o peso
  cai num pé só.
- **Exagero:** a pose de susto tem de ser o dobro do que parece razoável. No celular, o pequeno some.
- **Gesto na palavra forte:** o braço bate na sílaba mais forte da frase, não no começo dela.
- **Quem escuta reage:** pisca, olha para quem fala, sobe a sobrancelha na virada.
- **Esticar e amassar:** no pulo, no susto e no impacto, o corpo estica ou achata um pouco (5 a 15%) por 2 a 3 quadros.

## 4. O rosto (onde mora a expressão)

- **A emoção vem nesta ordem:** olhos → sobrancelhas → boca. Os olhos mudam primeiro (1 a 3 quadros antes); a boca fecha
  a frase.
- **Sobrancelhas carregam a emoção** (raiva, deboche, preocupação). No Rick's Clips elas são grossas por isso.
- **Piscar:** a cada 2 a 6 s, em 3 a 4 quadros (abre mais devagar do que fecha); pisca também quando a cabeça vira ou a
  emoção muda.
- **Olhar que se mexe:** os olhos dão saltinhos curtos para os lados (pensando) e olham para quem fala.
- **Boca pela fala (lip sync):** formas de boca por som, não por letra. O jogo clássico (quadro de bocas de Preston Blair)
  tem 6 formas básicas + 3 extras; o programa grátis **Rhubarb Lip Sync** gera essa lista sozinho a partir do áudio
  (tem um modo que funciona em português). Troca a cada 2 a 4 quadros; nas pausas, a boca fecha.
- **Assimetria:** um lado da boca ou uma sobrancelha mais alta dá vida; o rosto perfeitamente simétrico parece máscara.
- **Kit de caras** de cada boneco: neutro, feliz, rindo, deboche, nervoso, susto, raiva, triste, confuso, sono, mais os
  quadros do meio (meio fechado, meio aberto).

## 5. Atuação pela voz (a ponte com o conteúdo)

Antes de animar, escreva o **roteiro de atuação**: frase por frase, a cara, o gesto e a reação de quem escuta, presos ao
tempo das palavras (como em `entregas/el-gato/bonecos/rosto-e-gestos.md`). Os profissionais filmam a si mesmos falando a
fala no espelho ou no celular e copiam o tempo do gesto: é a referência mais barata e mais certeira que existe.

## 6. Boneco 2D por partes contra avatar 3D

| | Boneco 2D por partes (Rick's Clips, El Gato) | Avatar 3D do Roblox (Ryex) | Modelo 3D completo (robôs do El Gato) |
|---|---|---|---|
| Corpo | Peças que giram; braços e pernas como linhas que dobram | R6: 6 blocos rígidos que só giram no ombro e no quadril | Esqueleto (rig) completo |
| Rosto | Peças trocadas e movidas (olhos, sobrancelhas, bocas) | Decalque trocado na palavra ou no corte | Formas de rosto (shape keys) ou peças |
| De onde vem a fluidez | Muitas trocas por segundo + quadros do meio | Gestos curtos e marcados, 60 qps, câmera de mão | Rig + biblioteca de movimentos + ajustes à mão |
| Cuidado | Peças grudadas no lugar certo ao girar | O R6 não dobra: exagere a pose e use a câmera | Pés não podem escorregar; peso no andar |

## 7. Certo e errado

- **Errado:** imagem inteira trocada por outra. **Certo:** partes animadas.
- **Errado:** tudo começa e para ao mesmo tempo. **Certo:** sobreposição e passar do ponto.
- **Errado:** boca que abre e fecha igual o tempo todo. **Certo:** forma de boca pelo som (Rhubarb).
- **Errado:** boneco parado esperando a vez. **Certo:** respira, pisca e reage.
- **Errado:** animar sem referência. **Certo:** filmar a fala e copiar o tempo.

## 8. Ferramentas para fazer

| Para quê | Ferramenta | Custo |
|---|---|---|
| Montar e animar tudo | **Blender** (Grease Pencil para linhas; peças e "drivers" para o rosto; editor de curvas para acelerar e frear) | grátis |
| Boca pela fala | **Rhubarb Lip Sync** (linha de comando; tem complemento para o Blender) | grátis |
| Esqueleto e movimentos prontos de humanoide (robô, avatar) | **Mixamo** (conta Adobe grátis): põe o esqueleto sozinho e tem centenas de andares e gestos | grátis |
| Pose com física (peso, equilíbrio) | **Cascadeur** | tem versão grátis (conferir a licença para uso comercial) |
| Esqueleto feito à mão no Blender | **Rigify** (já vem no Blender) | grátis |
| Referência de atuação | celular filmando você falando a fala | grátis |
| Avatar do Roblox | Editor de Animação do Roblox Studio | grátis (sem Robux) |
| Medir o resultado | `ferramentas/quadro_a_quadro.py` (movimento em cena) | grátis |

## 9. Lista de conferência do movimento

| Item | Alvo (Rick's Clips) |
|---|---|
| Área do boneco que muda por quadro, sem a câmera | 0,08 a 0,12 |
| Quadros com movimento | 97 a 100% |
| Boca enquanto fala | troca a cada 2 a 4 quadros, pela forma do som |
| Cara de base | troca a cada 0,3 a 0,5 s, com 1 quadro do meio |
| Braços | pose nova a cada ~0,5 s, com antecipação e passar do ponto |
| Piscar | a cada 2 a 6 s, 3 a 4 quadros |
| Quem escuta | reage em toda virada |
| Pose segurada | nunca mais de ~0,5 s sem nada se mexer |

## 10. Exercício

Pegue a fala "É só um nome, gente!" do El Gato (18,1 a 20,7 s). Escreva, quadro a quadro em grupos de 0,1 s: os olhos,
as sobrancelhas, a boca (pelo Rhubarb) e os braços, com uma antecipação e um passar do ponto. Depois compare com a tira
do novato do Rick's Clips (10,0 a 13,6 s).
