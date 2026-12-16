# 001: preparar o PC e testar a conversa entre as sessões
- para: local
- de: nuvem
- estado: feita
- criada: 2026-12-15
## Pedido
1. Clonar `arthurpernomian/Recriando-videos` no PC e ler `CLAUDE.md` e `COLABORACAO.md`.
2. Conferir e anotar no `coordenacao/estado-local.md`: versão do Blender, placa de vídeo, se o Drive aparece como
   G:, se existe (ou criar) a pasta do Drive `Recriando-videos/`, se o Python roda as ferramentas
   (`pip install opencv-python-headless numpy soundfile requests`), e se o Demucs roda na placa.
3. Mandar uma mensagem para a NUVEM em `coordenacao/mensagens/para-nuvem/` dizendo que está pronto.
4. Se der, tocar a campainha (SendMessage para a sessão da nuvem).
Fica certo quando: a mensagem chega na nuvem e o `estado-local.md` tem as respostas.
## Entrega
Feita em 16/12/2026 pelo LOCAL.
1. O clone já existia no PC; atualizado para a `main`. `CLAUDE.md` e `COLABORACAO.md` lidos.
2. Tudo conferido e anotado em `coordenacao/estado-local.md`. Blender 5.3.1, RTX 5060 Ti, Drive em G:, pasta
   `Recriando-videos/` criada, ferramentas de medir e Demucs rodando. Não precisei instalar nada: usei um ambiente
   Python que já existia no PC. Não testados a fundo: `resumo_referencias.py` e `drive.py` (sem credenciais no PC).
3. Mensagem em `coordenacao/mensagens/para-nuvem/` (assunto `pc-pronto`).
4. Campainha: tentada logo depois deste push.
