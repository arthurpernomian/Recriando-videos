# Receita de som do estilo

Aprovada pelo usuário em 16/12/2026 ("Está ótimo") com o El Gato. O **método** é o [guia-de-audio.md](guia-de-audio.md), do usuário; aqui estão os **números e as
ferramentas** que deram certo. Exemplo completo: `3d/el-gato/som.py`.

## Ordem

1. Voz pronta e `palavras.csv` (o tempo de cada palavra).
2. **Mapa de som** pelo guia, com os tempos tirados do código da cena (`lugares.py`, `elenco.py`), não do olho: cada passo, porta, luz, palma e virada de câmera.
3. Trilha própria, com uma seção por cena. Depois os efeitos, um por ação. Por fim a mixagem.
4. Conferir com números, mandar só o som para o usuário ouvir, e então juntar no vídeo.

## Trilha (música que chama atenção, no jeito do Ryex)

Medido em 2 vídeos do Ryex (só o jeito; nunca copiar a música): 144 por minuto em meio tempo, Ré menor, grave de trap no volume da voz, bateria ~7 dB abaixo dela.

- Composta por código (`3d/som/instrumentos.py`): 808, bumbo, caixa, chimbal, cordas curtas, coro, braam, sino, cowbell, tambor, subida, sub drop. Sem licença de ninguém.
- **Um tema curto** (8 tempos) que volta com outro instrumento em cada cena. História nova = tema novo.
- **Abertura com pancada nos 2 primeiros décimos de segundo** e o drop na virada da imagem, antes de 1,5 s.
- A música **muda em toda virada**: recomeça a contagem do compasso no segundo exato do acontecimento.
- **Silêncio de 0,1 a 0,3 s antes das 2 ou 3 maiores pancadas.** É o que faz a pancada parecer grande.
- Cenas de tensão e de fala importante ficam só com sino, coro ou grave; a batida cheia é para ação e clímax.

## Efeitos

- Um efeito em quase toda ação (no Ryex, a cada ~0,4 s). O pico do som cai no quadro da ação.
- **2 a 4 camadas nas pancadas grandes** (ataque + corpo + estilhaço + grave). Som repetido (passo, batida) muda de tom e de lado a cada vez.
- Transição = whoosh; luz ou tela = estalo elétrico; metal = rangido + batida; susto = silêncio + golpe.
- Fonte: Mixkit (grátis, sem crédito obrigatório; não pode redistribuir o arquivo, então **não vai para o git**). Baixar para a pasta temporária.
- Fundo do lugar (room tone) baixinho em toda cena.

## Mixagem: alvos

| Item | Alvo |
|---|---|
| Intensidade final | −12 LUFS (−11,4 a −12), pico até −1 dB |
| Música + grave + efeitos contra a voz | **voz 5 dB acima do fundo**, medida só nos trechos em que ele fala (usuário, 16/12/2026, no cachorro-quente: "O audio do narrador precisa ser mais alto"; o alvo antigo, fundo acima da voz, caiu) |
| Espaço da voz | a música recua quando ele fala, e recua mais entre 500 e 5.000 Hz |
| Grave | mono abaixo de 120 Hz, com saturação para aparecer no celular |
| Palavras entendidas | transcrição automática do som final acerta pelo menos 97% do roteiro |

## Conferência

- Transcrever o som final e comparar com o `palavras.csv`. Palavra perdida = baixar a camada que está em cima dela.
- Tabela de volume por faixa a cada 3 s, e o desenho do som (espectrograma) com as viradas marcadas: silêncio, pico e brilho estão no lugar?
- Apito agudo acima de 8 kHz ou nota isolada mais forte que tudo: baixar ou descer o tom.
- Passar o checklist da parte 7 do guia. **Quem julga o gosto é o usuário, ouvindo:** as medidas só acham defeito.
