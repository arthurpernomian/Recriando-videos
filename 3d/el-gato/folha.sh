# folha.sh PASTA LUGAR TEMPOS -> PASTA/LUGAR.png (teste rápido)
rm -rf $1/$2; mkdir -p $1/$2
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P montar.py -- recursos $1/$2 --lugar $2 --tempos $3 --tamanho 405x720 --amostras 16 2>&1 | grep -E 'MONTADO|TEMPOS|Error|Traceback|File "|rror:' | head -20
/c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I -c "
import glob,sys
from PIL import Image
f=sorted(glob.glob('$1/$2/*/*.png')); i=[Image.open(x).convert('RGB') for x in f]; w,h=i[0].size; w,h=w*4//5,h*4//5; c=6
s=Image.new('RGB',(w*c,h*((len(i)+c-1)//c)))
for k,x in enumerate(i): s.paste(x.resize((w,h)),(k%c*w,k//c*h))
s.save('$1/$2.png'); print([x[-12:-4] for x in f])"
