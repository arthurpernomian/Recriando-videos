# Projeto: aprender a recriar qualquer vídeo

Criado em 15/12/2026. **Responda em português do Brasil, em linguagem simples.**

As sessões não lembram umas das outras: tudo o que foi decidido fica salvo neste repositório.
Ao começar, leia este arquivo, o `COLABORACAO.md` e o `docs/PROXIMA_SESSAO.md` antes de qualquer trabalho.
A sessão do PC (LOCAL) lê também a `coordenacao/passagem-pc.md`, logo depois do `COLABORACAO.md` (17/12/2026, ok do usuário: "Pode colocar").

**Duas sessões trabalham neste projeto ao mesmo tempo: a NUVEM e o LOCAL (o PC)** (15/12/2026) [usuário].
Quem é quem, quem mexe em qual arquivo, tarefas e mensagens: `COLABORACAO.md`. Siga à risca; é o que evita conflito.

## Objetivo

Pedido do usuário (15/12/2026): "Claude você vai me ensinar a recriar um vídeo. Eu vou te dar um vídeo
referência e você vai me ensinar passo a passo como o que eu deveria fazer, em que ordem, o porquê… 'esse é o
jeito certo', 'assim não funciona por causa disso', 'esse tipo de vídeo pede desse jeito, mas se for outro estilo
tem que ser assim', 'essas ações vão gerar esse resultado'. O objetivo final vai ser me ensinar a recriar qualquer
tipo de vídeo." [usuário]

O curso começou no repositório `arthurpernomian/Canal-Historias-Roblox` e passou para este em 15/12/2026
("Mude a sessão para outro repositório", nome escolhido: `recriando-videos`) [usuário].

## Regras

- Cada vídeo de referência vira uma aula em `aulas/NN-nome/aula.md`, no formato de `docs/curso.md` (8 partes).
- O que vale para qualquer vídeo vai para `principios.md` (a matéria que se acumula).
- Toda decisão do usuário vai no mesmo dia para `DECISOES.md`, com a data e as palavras dele.
- O que o usuário aprovou é a referência fixa; não muda sem pedido dele.
- Nunca mande algo diferente do que foi pedido; se for ficar diferente, avise antes e diga por quê (regra do
  usuário de 15/12/2026, vinda do canal do Kromo).
- Medir em vez de achar: toda afirmação sobre o vídeo leva [medido], [observado], [inferido] ou [indeterminado].
- Não copiar história, falas, personagens, arte, música e voz das referências: só o jeito de fazer.
- Vídeos de referência não entram no git (pesados); ficam no Drive ou no scratchpad.
- Chaves e tokens nunca no chat nem no repositório.
- Ao mudar de sessão: atualizar o seu `coordenacao/estado-*.md` (e a NUVEM, o `docs/PROXIMA_SESSAO.md`), commit e
  push, e só então abrir a nova.
- Antes de todo push: `git pull --rebase`. Nunca `--force`.

- **Estilo visual** (16/12/2026, ok do usuário: "Pode colocar"): todo vídeo com bonecos recortados em cenário 3D segue a skill `estilo-visual-recorte` (`.claude/skills/estilo-visual-recorte/`). Decisão visual nova do usuário entra na skill no mesmo dia.
- **Identidades** (16/12/2026): toda informação extraída é separada em identidade visual e identidade de conteúdo (`docs/identidades.md`) [usuário].
- **Cópia fiel** (16/12/2026): "preciso que o seu tutorial consiga uma cópia fiel ao original. Caso contrário, você está deixando informações passarem" [usuário]. Toda diferença entre a cópia e o original volta para a aula como correção; toda aula termina com uma lista de conferência da cópia fiel.
## Ferramentas (copiadas do canal do Kromo em 15/12/2026)

Rode o Python com `-I`. Dependências: `pip install opencv-python-headless numpy soundfile requests`
(o áudio também usa demucs e faster-whisper; ver o começo de `ferramentas/audio_faixas.py`).

| Arquivo | O quê |
|---|---|
| `ferramentas/quadro_a_quadro.py` | Mede cada quadro: cortes, câmera (deslocamento, zoom, giro), tremor, luz e cor; `--planos` junta em planos |
| `ferramentas/audio_faixas.py` | Separa voz, bateria, baixo e resto; volume, eventos, BPM, palavras com tempo, LUFS |
| `ferramentas/folha_quadros.py` | Folhas de quadros para olhar o vídeo |
| `ferramentas/resumo_referencias.py` | Junta as medidas numa tabela |
| `ferramentas/drive.py` | Lê o Google Drive do usuário (só leitura) |
