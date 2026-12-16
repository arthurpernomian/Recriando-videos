# El Gato final em 1080x1920: bonecos na escala cheia, render (retoma sozinho), som e legenda
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; PY="/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I"; S=saida/final; mkdir -p $S
if [ ! -f $S/bonecos-ok ]; then $PY atuar.py elenco.py ../../entregas/el-gato/voz/palavras.csv C:/Users/Pichau/Desktop/Projetos/teste-astronauta-PRIVADO/pngs/gato recursos --escala 1.1 && touch $S/bonecos-ok; fi
r(){ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P montar.py -- recursos $S --lugar $1 --tamanho 1080x1920 --amostras 32 2>&1 | grep -E 'TEMPOS|rror'; }
for l in escola telas planeta cidade; do r $l; done
$PY juntar_tomadas.py $S $S/limpo.mp4 saida/som.wav --cor 0.9 --nitido --brilho
$PY ../som/legenda.py ../../entregas/el-gato/voz/palavras.csv ../../entregas/el-gato/legenda.json $S/legenda.ass 1080 1920
ffmpeg -v error -y -i $S/limpo.mp4 -vf "ass=$S/legenda.ass:fontsdir=../som/fontes" -c:v libx264 -preset slow -crf 16 -c:a copy -movflags +faststart saida/el-gato-final.mp4
ffmpeg -v error -y -i saida/el-gato-final.mp4 -c:v libx264 -preset slow -b:v 3400k -maxrate 6000k -bufsize 9000k -c:a copy -movflags +faststart saida/el-gato-final-chat.mp4; ls -la saida/el-gato-final*.mp4; echo FINAL-PRONTO
