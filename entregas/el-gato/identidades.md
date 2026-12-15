# El Gato: identidades (definições em `docs/identidades.md`)

## Identidade de conteúdo: "Fato Absurdo Explicado" (a mesma da aula 01, aplicada à história do usuário)
7 batidas; pergunta perto da metade (34,8 s de 62,5 s); narrador Jarnathan (Eleven v4), 175 palavras; música ~17,5 dB
abaixo da voz, efeito em quase toda ação, −14 LUFS. Detalhes: `roteiro-final.txt`, `voz/LEIAME.md`, `cenas.md`.

## Identidade visual: "Recorte Detalhado" (nome [minha escolha], 16/12/2026)
Nasceu do "Recorte no Mundo 3D" da aula 01, com as mudanças pedidas pelo usuário em 16/12/2026:
**"nunca deixe o cenário no fundo vazio. Os robos de IA eu quero que sejam em 3D e ameaçadores estilo exterminador do
futuro. Preencha ao redor da cidade. Faça a cidade maior e coloque arvores, lagos para preencher. [...] Quero textura dos
objetos, detalhes, profundidade, luz e sombra. Isso tanto para os personagens quanto para os modelos 3D."** [usuário]

| O quê | Como é |
|---|---|
| Fundo | **Nunca vazio**: todo quadro tem algo atrás (casas, árvores, morros, luzes, céu com nuvens e estrelas) |
| Cidade | **Maior**, cercada de árvores, **lagos**, morros e mato até o horizonte; nada de chão liso acabando no vazio |
| Robôs | **3D de verdade**, ameaçadores, no clima de "O Exterminador do Futuro": esqueleto de metal, juntas expostas, olhos vermelhos, andar pesado. **Desenho nosso**: não copiar o T-800 (é personagem protegido) nem usar modelo que seja cópia dele |
| Modelos 3D | Textura, detalhe, profundidade, luz e sombra em tudo: modelos do Sketchfab/Poly Haven no lugar das caixas feitas por código, texturas do Poly Haven, luz com sombra |
| Bonecos (gente) | Por partes, do ChatGPT **com textura, volume, luz e sombra** (`bonecos/prompts/prompts-el-gato-v3-partes.txt`, versão 3.1); no Blender, recebem a luz da cena (mapa de relevo tirado da imagem), fazem sombra no chão e ganham luz de contorno |
| Animação | A da aula 01: boca por sílaba, cara a cada 0,3–0,5 s, braços a cada ~0,5 s (`bonecos/rosto-e-gestos.md`) |
| Câmera, transições, legenda | Iguais às da aula 01 |

**Diferente do original, de propósito:** o Rick's Clips usa bonecos chapados; aqui são texturizados, porque o usuário pediu.
No teste do astronauta (cópia fiel) os bonecos continuam chapados como no original.
