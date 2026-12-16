# Biblioteca visual

Olhe a folha **antes** de fazer aquela parte e compare o resultado com ela. Tudo aqui foi feito por nós e pode ir para o git.

| Folha | Olhe quando | O que tem de bater |
|---|---|---|
| [corpo.jpg](corpo.jpg) | pedir ou montar personagem | **o alvo:** esse corpo, essa cabeça e essa textura de roupa; forte = tronco, braços e pernas maiores |
| `referencia-estilo.png` | pedir imagem de personagem | anexar no ChatGPT e mandar **editar**, sem descrever formato |
| [caras.jpg](caras.jpg) | escrever a atuação | 20 caras; o nome embaixo é o que vai no `elenco.py` |
| [gestos.jpg](gestos.jpg) | escrever a atuação | 16 gestos; idem |
| [luz.jpg](luz.jpg) | iluminar um lugar | parecer com o lado CERTO; se parecer com o ERRADO, refazer |
| [superficies.jpg](superficies.jpg) | escolher material | relevo e brilho visíveis no tamanho do celular |
| [camera.jpg](camera.jpg) | planejar a câmera | tamanho do rosto e inclinação |

**Referência aprovada (privada):** `astronauta-original-e-nosso.png`, 12 momentos com o original em cima e a nossa recriação embaixo. Fica em
`teste-astronauta-PRIVADO/biblioteca/` no PC e na mesma pasta do Drive. **Nunca vai para o git** (vídeo de outra pessoa; o repositório é público).

**Aumentar a biblioteca:** quando o usuário elogiar uma cena, um personagem ou um objeto, salvar o quadro aqui (até ~300 KB), com uma linha na tabela
dizendo o que foi aprovado e a data. Quando reclamar, guardar o par errado/certo, como em `luz.jpg`.

**Refazer as folhas** (mudou uma cara, gesto ou material), dentro de `3d/el-gato/`: `biblioteca.py` (caras e gestos), depois `biblioteca_cena.py` no Blender
e `biblioteca_folhas.py`. O manequim é a `referencia-estilo.png`, com a ficha `fichas.PADRAO`.
