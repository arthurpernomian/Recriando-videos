# final.sh: versão final 1080x1920. Retoma sozinho; se uma cena mudar, apagar a pasta da tomada em saida/cq/final
cd /c/Users/Pichau/Desktop/Projetos/Recriando-videos/3d/el-gato; E=../../entregas/cachorro-quente; S=saida/cq/final; mkdir -p $S
if [ ! -f $S/bonecos-ok ]; then /c/Users/Pichau/AppData/Local/kromo3d-venv/Scripts/python.exe -X utf8 -I atuar.py $E/elenco.py $E/voz/palavras.csv $E/bonecos recursos --escala 1.1 && touch $S/bonecos-ok || exit 1; fi
bash $E/cena/render.sh $S 1080x1920 32 && bash $E/cena/juntar.sh $S saida/cq/cachorro-quente-final 1080 1920 && echo FINAL-PRONTO
