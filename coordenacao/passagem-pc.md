# Passagem de sessão: RECRIAR · PC

Escrita em 17/12/2026, 00h35, ao trocar de sessão ("Mude de sessão" [usuário]). Leia isto logo depois do `CLAUDE.md` e do `COLABORACAO.md`.

## Onde paramos

Tudo o que o usuário pediu nesta sessão foi entregue. **Nada em andamento, nenhum render rodando.**

| Trabalho | Situação |
|---|---|
| Astronauta (teste privado) | final entregue; nunca vai para o git nem para o YouTube |
| El Gato (003) | final entregue e público no KuBo: https://youtu.be/B6NggpBfvjU |
| Cachorro-quente | final entregue; agendado no KuBo para 17/12 às 18h: https://youtu.be/KdLoOpHVYOg |
| Enquetes do KuBo | a do El Gato no ar; a do cachorro-quente programada para 17/12 às 19h |
| Foto de perfil do KuBo | entregue e já em uso no canal (`entregas/perfil/`) |
| Thumbnails | sessão própria, THUMBNAILS · PC, na pasta `C:\Users\Pichau\Desktop\Projetos\Thumbnails`; o assunto é dela |

**Com o usuário:** comentar e fixar o comentário nos dois vídeos ("Você teria coragem de gritar o nome dele? 🤖" e "Foi o Lucas ou o Marcão? 🌭").

**Pendência pequena, sem cobrança:** pôr as 3 árvores do Poly Haven no `recursos.json`.

## Como trabalhar com o usuário

- Português simples e respostas curtas. Ele não programa.
- "Uma coisa de cada vez": entregar o atual antes de começar o próximo; nada incompleto.
- Nunca mandar algo diferente do pedido sem avisar antes e dizer por quê.
- Prévia sempre em 720x1280; 1080x1920 só no final, depois do ok dele.
- Imagens de personagem: ele gera no ChatGPT, com pedidos que mandam **editar** uma imagem aprovada (modelo: `entregas/cachorro-quente/prompts/`). Nunca esticar o corpo.
- Vozes: ElevenLabs no `eleven_v4`; narrador Jarnathan. A idade da voz tem de combinar com o personagem. Dizer depois quanto gastei.
- **O narrador é sempre o mais alto:** 5 dB acima do fundo enquanto fala.
- Legenda pequena, com as palavras de impacto em vermelho.
- Publicar, apagar ou mudar algo no YouTube: só com o ok dele para aquela ação.

## Onde está cada coisa

- Estilo, som, câmera e defeitos já vistos: skill `estilo-visual-recorte` (`.claude/skills/`). **Obrigatória** em todo vídeo com bonecos recortados.
- Motor: `3d/el-gato/` (`atuar.py`, `kit.py`, `materiais.py`, `mundo.py`, `montar.py`) e `3d/som/`.
- **Exemplo mais novo e completo de vídeo:** `entregas/cachorro-quente/` (`elenco.py`, `cena/lugares.py`, `cena/objetos.py`, `som.py`, `legenda.json`, `cena/final.sh`). Começar um vídeo
  novo copiando a forma dele; a história e o cenário são sempre novos.
- Python: `C:\Users\Pichau\AppData\Local\kromo3d-venv\Scripts\python.exe -X utf8 -I`. Blender: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Imagens dos bonecos do El Gato: `C:\Users\Pichau\Desktop\Projetos\teste-astronauta-PRIVADO\pngs\gato` (fora do git).
- Fotos de pessoa real: `3d/el-gato/recursos/foto-usuario/`, fora do git. Nunca publicar no repositório.
- Efeitos do Mixkit: baixados numa pasta temporária, que pode sumir. Os números estão no `som.py` de cada vídeo; baixar de novo de
  `https://assets.mixkit.co/active_storage/sfx/N/N-preview.mp3` e converter para `.npy` (44.100 Hz, estéreo). Não vão para o git.
- Drive: `G:\Meu Drive\Recriando-videos\` (`003-el-gato`, `cachorro-quente`, `foto-de-perfil`).
- Histórico desta sessão, entrega por entrega: `coordenacao/estado-local.md`.

## Postar no KuBo

1. Criar o `postagem.json` (modelo: `entregas/cachorro-quente/postagem.json`) e pôr vídeo, pacote e legenda `.srt` no Drive.
2. Mandar mensagem para a sessão **KROMO · NUVEM**, a única com a chave do canal. Ela pede o ok do usuário no chat dela antes de enviar.
3. Enquete: pelo navegador do app, aba Posts do canal. Depois de programar, conferir na aba Programado.

Outras sessões usam o mesmo PC e a mesma placa de vídeo (KROMO · PC, TTC · PC): não parar programa que não seja seu.
