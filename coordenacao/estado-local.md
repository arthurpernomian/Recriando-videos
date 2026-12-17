# Estado do LOCAL

Atualizado em 16/12/2026.

- Fiz: a 001 (PC conferido; ver abaixo), a 002 (protótipo do voo) e a **prévia 1 da 004** (no Drive privado, com a
  comparação medida na Entrega).
- Fiz: a **prévia da 003** (El Gato), no Drive, medida contra a aula 01.
- Fiz: a **prévia 2 da 004** e o vídeo lado a lado com o original (Drive privado).
- Fiz: a **prévia 3 da 004** e a **prévia 2 da 003**, com as correções pedidas, e mandei ao usuário os prompts v2.
- Próximo: boneco por partes (princípio 13), se o usuário aprovar; sem isso, montar com os PNGs dos prompts v2.
- Espero do usuário: a escolha sobre o boneco por partes e as imagens. Depois, o render final.
- Memória do PC: 15,8 GB de RAM; rodar um Blender por vez.

## O PC [medido em 16/12/2026]

| Item | Resultado |
|---|---|
| Placa de vídeo | NVIDIA GeForce RTX 5060 Ti, 16 GB, driver 610.88 |
| Blender | 5.3.1, em `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (fora do PATH: usar o caminho inteiro) |
| Render na placa | OptiX e CUDA aparecem. Cena de teste simples, 1080x1920: Cycles com 128 amostras, 7,7 s por quadro; EEVEE, 0,33 s (o 1º quadro demora mais) |
| Drive | Aparece em `G:\Meu Drive` e é a mesma conta que a NUVEM lê (a pasta "Rick Clips" tem o mesmo ID) |
| Pasta `Recriando-videos/` no Drive | Não existia; criada em `G:\Meu Drive\Recriando-videos`, ID `1OYmOCv7811-d6l-BSETNKATRDxQIHmt9` |
| Espaço livre | C: 837 GB |
| ffmpeg | 9.1, no PATH |
| Python | 3.12.10. O do sistema está **sem pacotes**; uso o ambiente que já existia, `C:\Users\Pichau\AppData\Local\kromo3d-venv\Scripts\python.exe` |
| Pacotes nesse ambiente | opencv, numpy 2.5.5, soundfile, requests, pandas, librosa, torch 2.11 (CUDA 12.8), demucs 4.1.0, faster-whisper 1.2.1, pillow 13 (instalei na 002) |
| Demucs na placa | Roda: separou os 61 s da aula 01 em uns 2 s |

## As ferramentas, testadas com o vídeo da aula 01 lido direto do G:

| Ferramenta | Resultado |
|---|---|
| `quadro_a_quadro.py` | Roda: 1.836 quadros em 13,5 s. Cortes iguais aos da NUVEM em todos os quadros |
| `folha_quadros.py` | Roda |
| `audio_faixas.py` | Roda inteiro (separação, eventos, BPM, transcrição) em 27 s |
| `resumo_referencias.py` | Não testado: só conferi que ele abre |
| `drive.py` | Não testado: o PC não tem as credenciais `GDRIVE_*`. Não faz falta, porque o LOCAL lê pelo G: |

Cuidados: o `quadro_a_quadro.py` pede um **arquivo** de saída e grava CSV puro, mesmo com nome `.gz` (compactar
depois). O `kromo3d-venv` é dividido com o canal do Kromo: não apagar nem trocar versões sem avisar.

## PARADO AQUI (16/12/2026, 06h30): o usuário precisou desligar o PC

**Pronto e no código:**
- `3d/el-gato/partes.py` + `atuar.py`: boneco por partes. Separa cabeça e tronco dos PNGs e desenha olhos, sobrancelhas, boca por
  sílaba, braços e pernas, quadro a quadro (molas, piscadas, gestos a cada ~0,4 s). Sai uma sequência de PNGs em
  `recursos/atuacao/<nome>/`, que o `kit.boneco` usa sozinho. É desenhado em Python, e não com rig dentro do Blender.
- `3d/el-gato/elenco.py`: o que cada personagem do El Gato faz. O do astronauta fica na pasta privada.
- `3d/el-gato/robo3d.py`: robô 3D de esqueleto de metal com 17 juntas (`criar`, `pose`, `andar`, `vivo`, `sentar`). Desenho nosso.
  Está na rua, no corredor (com a sombra), na sala, no carro e em volta do planeta.
- `3d/el-gato/mundo.py`: 4 ruas paralelas, 2 travessas, 10 lagos, grama em lâminas, 620 árvores, morros.
- `3d/el-gato/previa.sh`: render com 2 Blenders ao mesmo tempo. A placa foi de ~25% para 90 a 100% [medido], a pedido do usuário.

**Para continuar, nesta ordem:**
1. Astronauta, prévia 5 (720x1280, 32 amostras; bonecos e câmeras corrigidos em 22, 30, 34, 52 e 56 s): parou em 313 de 1836
   quadros. Retomar com `bash previa5.sh` na pasta privada (pula o que já existe, junta e faz o lado a lado).
2. El Gato: conferir a folha com a textura dos bonecos, as árvores do Poly Haven e as nuvens; depois
   `bash previa.sh saida/previa3 720x1280 32` e `juntar_tomadas.py`. **Apagar antes `saida/previa3`** (tem quadros da versão velha).
3. Medir as duas prévias (zoom, deriva, giro, movimento dos bonecos 0,08 a 0,12) e entregar. Isso ainda **não foi medido**.
4. Render final 1080x1920 das duas.

**Fora do git, só neste PC:** `3d/el-gato/recursos/` (inclui `modelos/arvores.blend` e a foto do cartaz da escola, que não vai para o
repositório público) e a pasta `teste-astronauta-PRIVADO`.

**Atualização (16/12/2026, 07h): astronauta prévia 5 pronta**, no Drive privado (`astronauta-previa5.mp4`, `lado-a-lado-previa5.mp4`,
`comparacao-previa5.png`). Média, os três vídeos medidos com a mesma conta [medido]:

| | Prévia 3 | Prévia 5 | Original |
|---|---|---|---|
| Zoom, %/s | 24,4 | 27,4 | 34,1 |
| Deriva, %/s | 21,2 | 24,2 | 24,7 |
| Giro, °/s | 2,4 | 2,8 | 4,0 |
| Parte do quadro que se mexe | 0,133 | 0,154 | 0,219 |
| Luz | 0,23 | 0,23 | 0,25 |
| Saturação | 0,63 | 0,63 | 0,54 |

Ainda falta: zoom e giro, cor forte demais (baixar o `--cor` para ~0,73), em 17 s o novato já está no banheiro no original e no nosso ainda
no corredor, e em 22 s o original é mais inclinado. A prévia 3 do El Gato está renderizando.

**Atualização (16/12/2026, 08h): astronauta prévia 6** (luz recortada, reflexos, relevo, sacos de dormir 3D, bonecos sem corte) e a mesma em
cores vivas, no Drive privado (`*previa6.mp4`, `*previa6-vivo.mp4`). Espera o usuário escolher a cor. Medidas [medido]:

| | Prévia 5 | Prévia 6 | Prévia 6 viva | Original |
|---|---|---|---|---|
| Zoom, %/s | 27,4 | 28,4 | 28,6 | 34,1 |
| Giro, °/s | 2,8 | 2,7 | 2,7 | 4,0 |
| Parte que se mexe | 0,154 | 0,168 | 0,169 | 0,219 |
| Saturação | 0,63 | 0,61 | 0,70 | 0,54 |
| Nitidez (mediana; o original foi medido em 1080p) | 845 | 1218 | 1198 | 2268 |

Render em duas filas; El Gato prévia 3 na sequência.

**Atualização (16/12/2026, 09h10): astronauta FINAL entregue** em 1080x1920, cor 1, com a voz e a mixagem da NUVEM (`astronauta-final.mp4` e
`lado-a-lado-final.mp4` no Drive privado). Sem legenda. Média [medido], final / original: zoom 30,1 / 34,1; deriva 24,9 / 24,7; giro 5,4 / 4,0;
parte que se mexe 0,186 / 0,219; luz 0,23 / 0,25; saturação 0,61 / 0,54. Espera a avaliação do usuário.
Ordem do usuário a seguir: El Gato (falta ele dizer se passa para o corpo novo), depois o vídeo do cachorro-quente.

**Atualização (16/12/2026, 10h10): El Gato prévia 3 completa** (62,5 s, 720x1280, com o áudio do `teste-mix-previa003`), no Drive:
`003-el-gato/previa3-003-com-som-720x1280.mp4`. Tarefas 003 e 005: robôs 3D, cidade maior, bonecos por partes, avatar do El Gato (tora com taco) e fotos no
covil. Média [medido]: zoom 37,1; deriva 18,0; giro 6,3; parte que se mexe 0,174; luz 0,17; saturação 0,63. Espera a avaliação do usuário; depois, final em
1080x1920. Próximo na fila: vídeo do cachorro-quente (espera o P01-beto).

**Atualização (16/12/2026, 11h25): El Gato prévia 4**, no Drive (`003-el-gato/previa4-003-som-novo-720x1280.mp4`): abertura com a cara do robô, avatar de madeira
polida no covil e na calçada, trilha e efeitos novos (−12 LUFS). Espera o usuário aprovar; depois, legenda (NUVEM) e final em 1080x1920. Na fila: vídeo do
cachorro-quente, que espera o P01-beto.

**Atualização (16/12/2026, 12h): El Gato prévia 5** no Drive (`003-el-gato/previa5-003-legenda-720x1280.mp4`): legenda pequena com vermelho e o Léo gritando
"El Gato!". A legenda foi feita aqui, a NUVEM não precisa fazer. Final em 1080x1920 rodando: `3d/el-gato/final.sh` (retoma sozinho).

**Atualização (16/12/2026, 14h30): El Gato FINAL entregue** em 1080x1920, 62,5 s, 30 qps, no chat e no Drive
(`003-el-gato/el-gato-final-1080x1920.mp4`). Legenda pequena com palavras de impacto em vermelho, o Léo grita "El Gato!", noites sem
clarear (pedido do usuário). Medido: -11,9 LUFS, pico -0,8 dB; a transcrição entendeu todas as falas. Falta a avaliação do usuário.
Próximo: vídeo do cachorro-quente, esperando a imagem P01-beto (pedidos V5).

**Atualização (16/12/2026, 22h20):** o usuário pediu para postar o El Gato no canal **KuBo**. Pacote em `entregas/el-gato/postagem.json` (17/12, 12h).
O token do KuBo só existe no ambiente da KROMO · NUVEM, que espera o ok dele no chat dela. **Ainda não postado.** Ele também pediu para apagar
os vídeos anteriores do canal (4 Shorts): nada apagado, esperando a confirmação. Prompt do Beto refeito (V6); falta ele mandar a imagem.

**Atualização (16/12/2026, 23h15): foto de perfil** (pedido do usuário): o Léo quase caindo de um prédio, segurando a placa "SE INSCREVE". Programas em
`3d/perfil/` (`boneco.py` desenha e dá volume, `cena.py` renderiza no Cycles, `circulo.py` mostra redonda e pequena); imagem em `entregas/perfil/`.
O usuário pediu mais realismo, com luz, profundidade, sombra e reflexos: boneco com volume, vidro, aço e tijolo. Falta a avaliação dele.

**El Gato no KuBo:** agendado pela KROMO · NUVEM para 17/12 às 12h, https://youtu.be/B6NggpBfvjU. Os 4 Shorts antigos já não aparecem na página pública.

**Cachorro-quente:** o P01-beto chegou e está certo (`entregas/cachorro-quente/bonecos/`). Os pedidos V6 funcionam no ChatGPT. Faltam P02 a P07.

**Cachorro-quente, prévia 1 entregue** (50,2 s, 720x1280), no chat e no Drive (`cachorro-quente/previa1-cachorro-quente-720x1280.mp4`). Voz do Marcão enviada pelo usuário;
narrador 5 dB acima do fundo (pedido dele). Falta a avaliação; depois, final em 1080x1920: `atuar.py --escala 1.1`, `cena/render.sh saida/cq/final 1080x1920 32`,
`cena/juntar.sh saida/cq/final saida/cq/cachorro-quente-final 1080 1920`.

**Cachorro-quente FINAL entregue** (16/12/2026, 15h45): 1080x1920, 50,2 s, -11,9 LUFS, no chat e no Drive (`cachorro-quente/cachorro-quente-final-1080x1920.mp4`).
Não postar sem o pedido do usuário.

**Cachorro-quente no KuBo:** agendado pela KROMO · NUVEM, com o ok do usuário no chat dela, para 17/12 às 18h: https://youtu.be/KdLoOpHVYOg (o El Gato sai às 12h).

**Enquetes no KuBo** (16/12/2026, com o ok do usuário, pelo navegador do app): "Você gritaria o nome do El Gato? 🤖" publicada; "De quem era a culpa? 🌭" programada para
17/12 às 19h. Caminho: aba Posts do canal → Enquete com texto → Postar ou seta → Programar post. Depois de programar, conferir na aba PROGRAMADO (o 1º clique não valeu).

**17/12/2026, 00h35: troca de sessão** [usuário]. Nada em andamento. Continuação: `coordenacao/passagem-pc.md`.

**Exército das IAs, prévia 1 entregue** (17/12/2026, 19h): 67,2 s, 720x1280, em duas versões (trilha original e tema da Akatsuki), no chat e no Drive (`exercito-das-ias/`). Tudo em 3D.
Voz 5,3 dB acima do fundo; -12,0 e -11,8 LUFS; a transcrição entendeu as falas. Falta a avaliação do usuário. Depois, final em 1080x1920:
`entregas/exercito/cena/render.sh saida/ex/final 1080x1920 32`, `som.py original|akatsuki` e `cena/juntar.py`. Fora do git (só neste PC, em `3d/el-gato/recursos/exercito/`): fotos, vídeos e voz do El Gato
e o tema da Akatsuki. Efeitos do Mixkit agora em `3d/el-gato/recursos/sfx/`. Não postar sem o ok.

**Exército, prévia 2 (Akatsuki) entregue** (17/12/2026, 19h40): 82,4 s, no chat e no Drive (`exercito-das-ias/previa2-exercito-akatsuki-720x1280.mp4`). Mais gritos do El Gato, coro robótico. A versão original (trilha própria)
ficou na prévia 1: o `som.py original` já anda no tempo novo, mas não foi conferido. Espera a avaliação.

**Exército das IAs FINAL (Akatsuki)** (17/12/2026, 20h25): 1080x1920, 82,4 s, -12,6 LUFS, pico -1,1 dB, no Drive (`exercito-das-ias/exercito-das-ias-akatsuki-1080x1920.mp4`, com `postagem.json` e `.srt`).
Usuário: "quando terminar, poste 21:00 no yt". Pedido de agendamento mandado à KROMO · NUVEM às 20h25; ela pede o ok dele no chat dela. Sem confirmação até agora.
