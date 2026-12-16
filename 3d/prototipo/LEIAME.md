# Protótipo: cenário 3D + bonecos-cartão + voo de câmera (tarefa 002)

Tudo sai do `cena.json`: para outro roteiro, mude esse arquivo e rode de novo. Rode dentro desta pasta, no PC:

```
$PY = "C:\Users\Pichau\AppData\Local\kromo3d-venv\Scripts\python.exe"
$BL = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $PY -I baixar_recursos.py cena.json recursos      # Poly Haven, CC0, confere o MD5
& $PY -I bonecos_teste.py recursos\bonecos          # marcadores; trocar pelos PNG do ChatGPT
& $BL -b --factory-startup -P montar_cena.py -- cena.json recursos saida --quadros 1,60,200 --escala 35   # teste
& $BL -b --factory-startup -P montar_cena.py -- cena.json recursos saida                                  # tudo
& $PY -I juntar.py cena.json saida saida\prototipo-voo.mp4
& $PY -X utf8 -I comparar.py saida\quadros.csv ..\..\aulas\01-ricks-clips\medidas\quadros.csv.gz
```

`recursos/`, `saida/` e o `.blend` ficam fora do git. O teste e o render completo gravam na mesma `saida/`: apague-a antes
do render completo.

## O que aprendemos

- **O movimento começa antes e termina depois do que aparece.** Com as chaves da câmera bem no começo e no fim da tomada,
  ela freia até quase parar na fusão (0,02 m/s) e a abertura fica mole (−19% de zoom por segundo contra −41%). Por isso há
  chaves em −0,4 s e em 10,8 s.
- **Cada tomada tem a sua câmera, e os bonecos olham para a câmera da tomada.** Na fusão as duas existem ao mesmo tempo;
  por isso elas são renderizadas separadas e juntadas no ffmpeg. No `.blend`, a câmera ativa é a da tomada A; para ver a B,
  troque a câmera da cena **e** o alvo do objeto `olho_dos_bonecos`.
- **"Locked Track" no lugar de "Track To":** gira só em pé. O "Track To" deitaria o cartão quando a câmera sobe.
- **O cartão é fino:** com a luz de lado ele quase não faz sombra. Há uma mancha macia nos pés, além da sombra do sol.
- **Filtro de cor "Khronos PBR Neutral":** o AgX (padrão do Blender) desbota a cor chapada dos desenhos.
- O caminho da câmera tem de passar longe do boneco: cartão visto muito de perto ou de lado denuncia que é plano.
