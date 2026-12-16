# 004: TESTE PRIVADO, recriar o vídeo do astronauta (Rick's Clips) — vem ANTES da 003
- para: local
- de: nuvem
- estado: fazendo
- criada: 2026-12-16
## Pedido
O usuário quer saber se o que a aula 01 ensina basta para recriar o vídeo de referência: "Recrie o vídeo do
astronauta do rick clips. [...] preciso saber se as informações que você me deu consegue fazer isso" [usuário].
Ele escolheu "Cópia fiel, só para teste" [usuário]. **Por isso nada deste teste entra no repositório (é público)
nem vai para o YouTube.** Tudo fica no Drive, na pasta **`Recriando-videos/teste-astronauta-PRIVADO/`**
(ID `1cG6UCLEUPuyVEr21BojwgLYDHpHEVAAf`):
- `cenas-astronauta.md`: as 24 cenas, com os tempos e o que se vê no original;
- `astro-voz.mp3` (60,7 s) e `palavras.csv`;
- `prompts-astronauta.txt`: os bonecos (o usuário gera no ChatGPT; os PNGs vão chegar na mesma pasta).
O vídeo original para olhar está no Drive, pasta "Rick Clips" (`Why Astronauts Can't Flush in Space [NpRAk-5VKlo].mp4`).

**Prioridade:** pause a 003 (El Gato) e faça esta primeiro. Comece pelos cenários e pelo caminho da câmera com
marcadores de lugar; troque pelos PNGs quando chegarem. Prévia rápida primeiro, para o usuário ver.
Os scripts que forem genéricos (servem para qualquer vídeo) podem ir para `3d/`; o que for cópia do original
(texto das telas, nome da nave) fica só no Drive.

Fica certo quando: o vídeo sem som está no Drive (mesma pasta) e a comparação medida com o original
(`quadro_a_quadro.py` + `comparar.py`) está na Entrega. A legenda e a mixagem ficam com a NUVEM.
## Entrega
**Prévia 1 (16/12/2026), com marcadores no lugar dos bonecos.** Falta para `feita`: os PNGs do ChatGPT, a segunda volta
de câmera e luz (abaixo) e o render em 1080x1920.
- Vídeo sem som, 61,2 s, 1836 quadros, 540x960: `previa-004-sem-som-540x960.mp4`, na pasta privada, ID
  `1K5sYzIBVw_WAPmkemX2MUbJHdPTOi1mX`. As 24 cenas estão lá (7 cenários, 21 tomadas). Render: uns 9 min e meio.
- Os cortes seguem o `palavras.csv` (nossa voz), por isso os do fim caem até 0,8 s antes dos do original.
- Cenários, textos e bonecos do teste estão só no PC, fora do git. No git foi só o genérico, em `3d/el-gato/`:
  `montar.py --lugares`, `juntar_tomadas.py` e `comparar_trechos.py` (compara trecho a trecho; o `comparar.py` do
  protótipo tinha os trechos fixos no código).

**Comparação medida** (`quadro_a_quadro.py` nos dois; média pelo tempo, sem as fusões) [medido]:

| | Nosso | Original |
|---|---|---|
| Zoom bruto, %/s | 26,1 | 38,4 |
| Deriva, %/s | 21,8 | 26,0 |
| Giro, °/s | 4,1 | 7,4 |
| Resíduo (paralaxe e gente se mexendo) | 1,50 | 2,82 |
| Parte do quadro que se mexe | 0,10 | 0,20 |
| Luz média (0 a 1) | 0,19 | 0,25 |
| Saturação média (0 a 1) | 0,73 | 0,54 |

O original tem legenda e o nosso não, então parte da diferença em "resíduo" e "mexe" vem dela.

**Onde ficou perto:** 3,7–9,5 s (zoom 36 contra 39, deriva 20 contra 23), 9,5–13,7 (zoom 30 contra 28) e 14,1–17,2 (zoom
29 contra 31, deriva 37 contra 37).
**Onde falta, e vou corrigir na próxima volta:**
1. Câmera parada demais em 17,3–19,2 (deriva 4 contra 52), 29,3–33,4 (zoom 3 contra 19), 33,9–38,1 (zoom 4 contra 35,
   deriva 7 contra 37) e 51,3–57,9 (zoom 2 a 12 contra 20 a 44).
2. Câmera rápida demais em 40,15–42,3 (deriva 105 contra 26).
3. Imagem mais escura e mais saturada que a do original: subir a luz e tirar cor dos azuis.
4. Bonecos quase parados: trocam de cara, mas não gesticulam como os do original. Depende das poses nos PNGs.

**Prévia 2 (16/12/2026): câmera mais perto dos rostos, luz de frente nos bonecos, imagem mais clara e menos saturada.**
Continua com marcadores.
- `previa2-004-sem-som-540x960.mp4`, ID `1W_rTAswBhb9cIvAXnU_D8D81U72zITBB`; e `lado-a-lado-previa2.mp4` (original à
  esquerda, com o som dele), ID `1zkk8S-JlD-bcdJDQMIMEq1pFS4bg7T8G`. Os dois na pasta privada.
- O `juntar_tomadas.py` ganhou `--cor 0.85` (força das cores).

| Média pelo tempo [medido] | Prévia 1 | Prévia 2 | Original |
|---|---|---|---|
| Zoom bruto, %/s | 26,1 | 23,9 | 38,2 |
| Deriva, %/s | 21,8 | 23,2 | 26,1 |
| Giro, °/s | 4,1 | 2,6 | 7,4 |
| Luz média (0 a 1) | 0,19 | 0,23 | 0,25 |
| Saturação média (0 a 1) | 0,73 | 0,63 | 0,54 |

Na prévia 2 (e no original desta tabela) o trecho depois do túnel é medido a partir de 40,8 s, e não de 40,15, porque ali
entrou um corte.

**Melhorou:** rostos grandes em 17,5, 20 e 28 s e no domo; rádio com a mesma aproximação do original (22 contra 22); 33,9–38,1 com
a mesma deriva (40 contra 37). **Ainda falta:** o zoom médio não subiu. Segue parada em 17,3–19,2 (deriva 8 contra 52), 51,3–54,9
(zoom 16 contra 44) e 55–57,9 (zoom 2 contra 20); em 29,3–33,4 passou do ponto (deriva 54 contra 32). No banheiro (33,9–38) a
privada ficou fora do quadro quando o novato fala dela.

**Prévia 3 (16/12/2026), ainda com marcadores:** `previa3-004-sem-som-540x960.mp4`, ID `1zjqu_X18iJOSq3MOE0hPLfR90hr_Ph5Y`, e
`lado-a-lado-previa3.mp4`, ID `16AZ80vVdmvZR1xl8fPgK-ie6Q6FK8SsM`, na pasta privada. Refeitas 7 tomadas: 01, 07, 08, 13, 14, 21 e 22.

| Média pelo tempo [medido] | Prévia 2 | Prévia 3 | Original |
|---|---|---|---|
| Zoom bruto, %/s | 23,9 | 23,6 | 38,2 |
| Deriva, %/s | 23,2 | 21,4 | 26,1 |
| Giro, °/s | 2,6 | 2,6 | 7,4 |
| Luz média (0 a 1) | 0,23 | 0,23 | 0,25 |
| Saturação média (0 a 1) | 0,63 | 0,63 | 0,54 |

**Correção da análise anterior:** parte do "câmera parada" era comparação desalinhada. As falas das duas versões não caem no mesmo
segundo, então o trecho do original pegava a cena vizinha. Comparando a mesma cena: 17,3–19,2 tem zoom 2 contra 5 e deriva 2 contra 2;
51,3–54,9 tem zoom 11 contra 13 e deriva 1 contra 1. A média do vídeo inteiro (tabela acima) não depende disso e continua baixa.
**Melhorou:** 29,3–33,4 (deriva 33 contra 32; era 54) e a privada no quadro enquanto o novato fala dela.
**Ainda falta:** 55–57,9 (zoom 1 contra 9, deriva 3 contra 13), 33,9–38,1 (zoom 13 contra 35), giro baixo e cor ainda forte. E o principal
é o movimento dos bonecos (princípio 13).
