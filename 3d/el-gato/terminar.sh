cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
r(){ "$B" -b --factory-startup -P montar.py -- recursos saida/previa3 --lugar $1 --tomadas $2 --tamanho 720x1280 --amostras 32 2>&1 | grep -E 'TEMPOS|rror'; }
(r telas 11; r escola 02) & r cidade 05,06,14 & wait
ffmpeg -v error -y -i "/g/Meu Drive/Recriando-videos/003-el-gato/teste-mix-previa003.mp4" -vn -c:a copy saida/mix.m4a
/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I juntar_tomadas.py saida/previa3 saida/el-gato-previa3.mp4 saida/mix.m4a --cor 0.9 --nitido --brilho
ffmpeg -v error -y -i saida/el-gato-previa3.mp4 -c:v libx264 -preset slow -b:v 3400k -maxrate 6000k -bufsize 9000k -c:a copy -movflags +faststart saida/el-gato-previa3-chat.mp4; ls -la saida/*previa3*.mp4; echo TUDO-PRONTO
