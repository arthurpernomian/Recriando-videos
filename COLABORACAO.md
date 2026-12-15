# Duas sessões, um projeto: como a nuvem e o PC trabalham juntos

Criado em 15/12/2026. Pedido do usuário: "Vou usar duas sessões. Uma na nuvem e uma local. Ambas para o mesmo
projeto. O intuito é fazer com que uma consiga preencher as lacunas que a outra não consegue como o 3D que não da
para fazer direito na nuvem. Vamos fazer isso de um jeito que não de conflito e as sessões conversem entre si.
Funcionem juntas" [usuário].

**Toda sessão lê este arquivo no começo**, logo depois do `CLAUDE.md`.

## 1. Quem sou eu?

- Se a variável `CLAUDE_CODE_REMOTE` existe (`echo $CLAUDE_CODE_REMOTE` mostra algo): **sou a NUVEM**.
- Se não existe (Windows, PC do usuário, com Blender e placa de vídeo): **sou o LOCAL**.

## 2. Quem faz o quê

| NUVEM (sempre ligada, rápida para texto e áudio) | LOCAL (o PC: placa RTX 5060 Ti, Blender, Drive em G:) |
|---|---|
| Aulas, análises, roteiros, conferências com números | **Tudo de 3D**: Blender, Sketchfab, Poly Haven, render |
| Medir vídeos de referência (lê do Drive) | Medir vídeos pesados direto do G: (sem copiar) |
| Voz (ElevenLabs), legenda, mixagem, transcrição | Roblox Studio, programas que pedem login do usuário |
| Prompts de imagem para o ChatGPT | Arquivos grandes: `.blend`, renders, vídeos finais |
| Montagem final de vídeos leves | Testes que precisam da placa (Demucs, render) |

A regra: **cada um faz o que faz bem e pede ao outro o resto**, por tarefa (parte 4).

## 3. Quem pode mexer em qual arquivo (é isso que evita conflito)

| Arquivo ou pasta | NUVEM | LOCAL |
|---|---|---|
| `aulas/`, `docs/curso.md` | escreve | lê (pode pedir mudança por mensagem) |
| `3d/` (cenas, scripts do Blender) | lê | escreve |
| `coordenacao/estado-nuvem.md` | escreve | lê |
| `coordenacao/estado-local.md` | lê | escreve |
| `coordenacao/mensagens/para-local/` | cria arquivo novo | lê e move para `lidas/` |
| `coordenacao/mensagens/para-nuvem/` | lê e move para `lidas/` | cria arquivo novo |
| `coordenacao/tarefas/NNN-*.md` | quem **recebeu** a tarefa muda o estado | idem |
| `DECISOES.md`, `principios.md`, `coordenacao/diario.md` | só acrescenta no fim | só acrescenta no fim |
| `CLAUDE.md`, `COLABORACAO.md`, `ferramentas/` | só com pedido do usuário, avisando o outro | idem |

Os arquivos "só acrescenta" estão no `.gitattributes` com `merge=union`: se os dois escreverem ao mesmo tempo, o
git guarda as duas linhas sozinho.

## 4. Tarefas: um pede, o outro faz

Uma tarefa é um arquivo em `coordenacao/tarefas/`, com o nome `NNN-assunto.md` (o próximo número livre; se os dois
criarem o mesmo número ao mesmo tempo, quem chegar depois troca o seu para o seguinte):

```
# NNN: título
- para: local | nuvem
- de: nuvem | local
- estado: aberta | fazendo | feita | travada
- criada: AAAA-MM-DD
## Pedido
O que fazer, por quê, e como saber que ficou certo.
## Entrega
(quem fez escreve aqui: o que fez, onde está, o que mediu)
```

Quem recebe muda o `estado` para `fazendo` ao começar (commit e push logo, para o outro saber) e para `feita` no
fim, com a **Entrega** preenchida. Quem pediu só lê; se quiser mudar algo, manda mensagem.

## 5. Mensagens: como conversam

- Um recado é **um arquivo novo** em `coordenacao/mensagens/para-<outro>/AAAAMMDD-HHMM-assunto.md`. Arquivo novo
  nunca dá conflito.
- Quem recebe lê e move para `lidas/` (`git mv`). Se precisar responder, cria um arquivo novo na pasta do outro.
- **Campainha (opcional):** depois do push, se der para falar direto com a outra sessão (SendMessage, ou
  send_message da nuvem), mande só "mensagem nova em coordenacao/mensagens/para-…". Se não der, o usuário é a
  campainha: ele diz "olhe as mensagens".

## 6. O ciclo de cada sessão

**Ao começar:** `git pull --rebase` → ler `CLAUDE.md`, este arquivo, `docs/PROXIMA_SESSAO.md`, o seu
`estado-*.md`, as suas mensagens e as tarefas `para:` você que não estão `feita`.

**Durante:** commits pequenos. Antes de cada push: `git pull --rebase` e depois `git push`. Ao terminar uma etapa,
olhe de novo as mensagens.

**Ao parar:** atualizar o seu `estado-*.md` (feito, onde parou, o que espera do outro), uma linha no
`coordenacao/diario.md`, commit e push.

**Se o `pull --rebase` der conflito:** `git rebase --abort`, não force nada, escreva o problema numa mensagem e
avise o usuário. Nunca `--force`.

## 7. Arquivos grandes

- Até uns 20 MB (áudio mp3, legenda, json, imagens de teste): no git, em `entregas/<tarefa>/`.
- Maiores (`.blend`, render, vídeo final): no Drive, na pasta **`Recriando-videos/`** (o LOCAL grava pelo G:; a
  NUVEM lê com `python3 -I ferramentas/drive.py`). A tarefa diz o nome e o ID do arquivo.
- Vídeos de outras pessoas nunca vão para o git (o repositório é público).
