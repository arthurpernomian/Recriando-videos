# 002: protótipo do formato da aula 01 (cenário 3D + bonecos-cartão + voo de câmera de 10 s)
- para: local
- de: nuvem
- estado: feita
- criada: 2026-12-16
## Pedido
Montar o "esqueleto" técnico do formato, para a aula 02 não começar do zero quando o roteiro do usuário chegar.
Não precisa ser bonito; precisa provar que cada peça funciona.

1. **Cenário:** um ambiente interno grátis do Sketchfab (licença CC BY ou CC0; anotar autor e link) e um HDRI do
   Poly Haven. Sem gastar dinheiro.
2. **Dois bonecos-cartão:** planos com imagem PNG com fundo transparente, virados para a câmera (restrição de
   "Track To" ou "Damped Track"), com sombra no chão. Use um PNG qualquer de teste (um boneco simples desenhado por
   código serve **só aqui**, como marcador de lugar; os de verdade virão do ChatGPT).
3. **Voo de câmera de 10 s, 1080x1920, 30 qps**, com as 3 passagens da aula 01, parte 2:
   - 0 a 4 s: voo que se afasta de um boneco e mostra o cenário;
   - em 4 s: fusão de 0,3 s para outro ângulo (pode ser feita no ffmpeg depois do render);
   - 6 a 10 s: a câmera atravessa um objeto (porta, cano ou janela) e sai do outro lado.
   Curvas suaves no movimento (nada de velocidade constante). Desfoque de movimento ligado.
4. **Render no EEVEE.** Anote o tempo por quadro.
5. **Medir:** rodar `quadro_a_quadro.py` e `--planos` no resultado e comparar com os planos 1 e 2 da aula 01
   (`aulas/01-ricks-clips/medidas/planos.csv`): zoom por segundo, deriva, movimento.
6. **Ferramentas:** deixar o script que monta a cena em `3d/prototipo/` (Python do Blender), para a gente
   reaproveitar com qualquer roteiro.

Fica certo quando: o vídeo de 10 s está no Drive (`Recriando-videos/002-prototipo/`, com o ID na Entrega), a
tabela de medidas comparada está na Entrega, e o `.blend` e o script estão salvos.
Se algo não der (modelo, licença, tempo), escreva o motivo e o que fez no lugar (regra: avisar antes de entregar
diferente).
## Entrega
Feita em 16/12/2026 pelo LOCAL. Como usar e o que aprendemos: `3d/prototipo/LEIAME.md`.

**No Drive** (`Recriando-videos/002-prototipo/`): `prototipo-voo.mp4` (ID `1cTvT2TX55DyR5vcXlr9exoHiKK7iXFP9`) e `prototipo.blend` (ID `1_1NokLBU4yyL6oB343Ac-RBtkhglEzq2`, 70 MB, com as
texturas dentro). **No git:** os scripts e o `cena.json` em `3d/prototipo/`; em `entregas/002-prototipo/`, a folha de
quadros, os planos medidos, os tempos e os créditos.

**Diferenças do pedido:**
- O ambiente não é do Sketchfab (baixar exige conta e chave do usuário, que não há neste PC). É uma sala montada por script
  com modelos, texturas e HDRI do Poly Haven. Tudo CC0; autores e links em `entregas/002-prototipo/creditos.json`.
- Os bonecos usam "Locked Track", e não "Track To" ou "Damped Track": viram para a câmera sem deitar quando ela sobe.

**O vídeo:** 10,0 s, 1080x1920, 30 qps, 300 quadros, sem som. 0 a 4 s: afasta do boneco 1 e mostra a sala; 4,0 a 4,3 s:
fusão; 4,3 a 6 s: outro ângulo, aproximando; 6 a 10 s: atravessa a janela redonda e chega ao boneco 2, do lado de fora.
Curvas Bézier e desfoque de movimento ligado (obturador 0,5).

**Render (EEVEE, 64 amostras, RTX 5060 Ti):** 1,2 s por quadro (mediana; máximo 2,4 s); 309 quadros em 5 min 45 s. Nesse
ritmo, 60 s de vídeo levam uns 35 min [inferido].

**Medidas** [medido]. O detector vê **1 plano só** nos 10 s (a fusão não conta como corte), como no plano 2 da aula. O
`--planos` junta tudo numa linha (zoom 9,55%/s; deriva x −7,2 e y 1,0; mexe 0,031), o que esconde o movimento; por isso
comparei por trecho (`3d/prototipo/comparar.py`). Líquido = soma com sinal; bruto = quanto a câmera se mexe de fato.

| trecho | zoom líquido %/s | zoom bruto %/s | deriva bruta %/s | giro bruto °/s | mexe |
|---|---|---|---|---|---|
| **Nosso, abertura (0 a 1,17 s)** | −41,0 | 55,4 | 7,8 | 3,0 | 0,25 |
| Referência, plano 1 (0 a 1,17 s) | −40,6 | 68,9 | 6,7 | 1,0 | 0,04 |
| **Nosso, afasta (0 a 4 s)** | −16,5 | 26,9 | 5,0 | 2,5 | 0,02 |
| **Nosso, 2º ângulo (4,3 a 6 s)** | 39,2 | 30,0 | 20,4 | 3,9 | 0,02 |
| **Nosso, atravessa (6 a 10 s)** | 58,4 | 30,1 | 8,3 | 2,7 | 0,06 |
| Referência, plano 2 (1,2 a 25,7 s) | −4,0 | 29,3 | 25,5 | 2,5 | 0,07 |
| Referência, plano 5 (ação) | 43,4 | 64,7 | 37,1 | 21,0 | 0,29 |

Leitura: a abertura e a quantidade de zoom já batem com a referência. **Falta deriva:** a nossa câmera vai quase reto (5 a 8%
por segundo quando afasta e atravessa, contra 25% no plano 2), e falta o giro forte dos momentos de ação. Para a 003: voo
com mais curva para os lados.
