# previa.sh PASTA TAMANHO AMOSTRAS: renderiza o vídeo inteiro com 2 Blenders ao mesmo tempo (a placa fica mais ocupada).
# Cada fila é uma lista de LUGAR:TOMADAS; quadro que já existe é pulado, então dá para retomar.
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p $1
fila() { for x in "${@:4}"; do "$B" -b --factory-startup -P montar.py -- recursos $1 --lugar ${x%%:*} --tomadas ${x##*:} --tamanho $2 --amostras $3 2>&1 | grep -E 'MONTADO|TEMPOS|Error|Traceback|File "|rror:'; done; }
fila $1 $2 $3 cidade:01,03,05,06 escola:02 planeta:12 & fila $1 $2 $3 cidade:08,09,10,13,14 telas:11 & wait; echo FIM
