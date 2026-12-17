# teste1.sh: renderiza a abertura (cenas 1 e 2) em 720x1280, 2 Blenders ao mesmo tempo
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; S=saida/ex/teste1; rm -rf $S; mkdir -p $S
f(){ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P montar.py -- recursos $S --lugar estande --tomadas $1 --tamanho 720x1280 --amostras 32 --lugares ../../entregas/exercito/cena 2>&1 | grep -E 'TEMPOS|Traceback|rror'; }
f 01,02,03 & f 04 & wait
