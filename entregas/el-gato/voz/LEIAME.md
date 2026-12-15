# Voz do roteiro El Gato

## Teste de 15 s (15/12/2026)

Pedido: "Gerar na eleven labs. Crie um teste de 15 segundos para eu ver" [usuário].

- Arquivo: `el-gato-teste-15s.mp3` (batidas 1, 2 e o começo da 3).
- Voz: **Fernando Will - Narração - Storytelling** (`t1TKmKoH6lJCiXLYpLMd`), brasileira e jovem [minha escolha].
- Modelo `eleven_v3`, `language_code` pt, stability 0,5, seed 7. 214 caracteres; **gastou 94 créditos** [medido:
  7.175 → 7.269 de 188.707].
- Tratamento: silêncio cortado no começo e no fim, 0,3 s no fim, volume em −14 LUFS [medido: −14,0].
- Conferido pela transcrição: leu tudo certo. **180 palavras por minuto** (a meta em português; o Rick's Clips
  fala a 200 em inglês). Dura 14,3 s [medido].
- O roteiro inteiro (uns 860 caracteres) deve gastar uns 380 créditos e durar uns 58 s [inferido pela proporção].

## Rodada 2 (15/12/2026): "Outra voz. Jovem, expressiva. Não pode ser grossa a voz" [usuário]

O teste da Fernando Will foi recusado. Mesma fala e mesmos ajustes, com 3 vozes brasileiras jovens [minha escolha]:

| Voz | Tom mediano [medido] | Variação do tom | Duração | Resultado |
|---|---|---|---|---|
| Fernando Will (rodada 1) | 183 Hz | 7,0 semitons | 14,4 s | recusada pelo usuário |
| **A: Victor Pinho - Jovial and Energetic** (`LuQ9eaWO9yCQrR73VQFa`) | 182 Hz | 3,6 | 14,7 s | enviada: `teste-victor-pinho.mp3` |
| **B: Nikolas** (`qFUlzR6oDn8rdvk5O5jr`) | 210 Hz | 3,7 | 14,7 s | enviada: `teste-nikolas.mp3` |
| Weverton - Youthful, Energetic and Clear | 117 Hz | 3,1 | 16,0 s | **cortada**: grave demais para "não pode ser grossa" |

Tom medido com o pYIN (librosa). O da Fernando pode estar inflado por saltos de oitava [inferido]: ele soa mais grave
que o número. Lição: "grossa" é também timbre (a ressonância), e não só o tom; o ouvido do usuário decide.
Créditos: contador em 7269 depois da rodada (a conta pode atrasar; a estimativa é de uns 280 créditos).

## Rodada 3 (15/12/2026): "Teste a voz Hope do modelo V4. A do Jarnathan e o Nathan" [usuário]

As três com o modelo **`eleven_v4`** (o v4 usado em todas, para comparar igual) [minha escolha], `language_code` pt,
seed 7, a mesma fala. Conferidas pela transcrição: leram o texto inteiro [medido].

| Voz | Tom mediano | Variação | Duração | Velocidade | Observação |
|---|---|---|---|---|---|
| Hope - upbeat and clear (`tnSpp4vdxKPjI9w0GnoV`) | 211 Hz | 3,7 st | 16,2 s | 165 por min | voz feminina |
| Jarnathan - Confident and Versatile (`c6SfcYrb2t09NHXiT80T`) | 127 Hz | 6,5 st | 15,8 s | 161 por min | grave, perto da Weverton (117) |
| Nathan - Virtual Radio Host (`x70vRnQBMBu4FAYhjJbO`) | 131 Hz | 4,1 st | 16,4 s | 156 por min | grave |

- As três falam mais devagar que a meta (180 por minuto). Dá para acelerar uns 10% na edição sem estragar a voz.
- Na transcrição, "verdade ou desafio" saiu como "verdade o/ao desafio" nas três: pode ser sotaque. O ouvido decide.
- Créditos: o contador não tinha atualizado (7.551); são uns 280 pela proporção [inferido].
