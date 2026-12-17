# folha.sh LUGAR TEMPOS [TAMANHO] -> saida/ex/LUGAR.png (teste rápido)
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; S=saida/ex; rm -rf $S/t-$1; mkdir -p $S/t-$1
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P montar.py -- recursos $S/t-$1 --lugar $1 --tempos $2 --tamanho ${3:-405x720} --amostras 24 --lugares ../../entregas/exercito/cena 2>&1 | grep -E 'MONTADO|EXERCITO|TEMPOS|Traceback|File "|rror' | head -20
/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I -c "
import glob
from PIL import Image
f=sorted(glob.glob('$S/t-$1/*/*.png')); i=[Image.open(x).convert('RGB') for x in f]; w,h=324,576; c=6
s=Image.new('RGB',(w*c,h*((len(i)+c-1)//c)))
for k,x in enumerate(i): s.paste(x.resize((w,h)),(k%c*w,k//c*h))
s.save('$S/$1.png'); print([x[-11:-4] for x in f])"
