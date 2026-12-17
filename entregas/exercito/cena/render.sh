# render.sh PASTA TAMANHO AMOSTRAS: o vídeo inteiro, 2 Blenders ao mesmo tempo. Quadro pronto é pulado (retoma).
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; mkdir -p $1
f(){ for x in "${@:4}"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P montar.py -- recursos $1 --lugar $x --tamanho $2 --amostras $3 --lugares ../../entregas/exercito/cena 2>&1 | grep -E 'TEMPOS|Traceback|rror'; done; }
f $1 $2 $3 patio campo & f $1 $2 $3 sala estande quarto fabrica & wait; echo RENDER-PRONTO
