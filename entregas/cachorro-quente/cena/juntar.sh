# juntar.sh PASTA SAIDA LARGURA ALTURA: tomadas + som + legenda
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; PY="/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I"; E=../../entregas/cachorro-quente
$PY juntar_tomadas.py $1 $1/limpo.mp4 saida/cq/som.wav --cor 0.92 --nitido --brilho && $PY ../som/legenda.py $E/voz/palavras.csv $E/legenda.json $1/legenda.ass $3 $4
ffmpeg -v error -y -i $1/limpo.mp4 -vf "ass=$1/legenda.ass:fontsdir=../som/fontes" -c:v libx264 -preset slow -crf 16 -c:a copy -movflags +faststart $2.mp4
ffmpeg -v error -y -i $2.mp4 -c:v libx264 -preset slow -b:v 3800k -maxrate 6500k -bufsize 9000k -c:a copy -movflags +faststart $2-chat.mp4; ls -la $2*.mp4
