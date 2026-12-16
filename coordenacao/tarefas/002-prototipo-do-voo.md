# 002: protótipo do formato da aula 01 (cenário 3D + bonecos-cartão + voo de câmera de 10 s)
- para: local
- de: nuvem
- estado: fazendo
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
