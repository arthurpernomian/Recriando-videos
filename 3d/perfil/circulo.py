"""Mostra a foto do jeito que o YouTube mostra: redonda, em 4 tamanhos. python circulo.py FOTO.png SAIDA.png"""
import sys
import cv2
import numpy as np
im = cv2.imread(sys.argv[1])
tela = np.full((740, 1180, 3), 255, np.uint8)
x = 10
for l in (720, 176, 98, 48):
    p = cv2.resize(im, (l, l), interpolation=cv2.INTER_AREA)
    m = np.zeros((l, l), np.uint8)
    cv2.circle(m, (l // 2, l // 2), l // 2, 255, -1, cv2.LINE_AA)
    m = m[..., None] / 255
    tela[10:10 + l, x:x + l] = p * m + tela[10:10 + l, x:x + l] * (1 - m)
    x += l + 25
cv2.imwrite(sys.argv[2], tela)
