# junta o El Gato com o som novo. Espera o render das cenas, se passar o arquivo de saída dele
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato
if [ -n "$1" ]; then until grep -q "TRES-CENAS-PRONTAS" "$1"; do sleep 5; done; fi
PY="/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I"
$PY juntar_tomadas.py saida/previa3 saida/el-gato-previa4.mp4 saida/som.wav --cor 0.9 --nitido --brilho
ffmpeg -v error -y -i saida/el-gato-previa4.mp4 -c:v libx264 -preset slow -b:v 3400k -maxrate 6000k -bufsize 9000k -c:a copy -movflags +faststart saida/el-gato-previa4-chat.mp4; ls -la saida/*previa4*.mp4; echo TUDO-PRONTO
