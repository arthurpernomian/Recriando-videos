"""Cachorro-quente: as fichas dos bonecos. `tronco` segue a proporção da imagem de cada um (a roupa nunca é espremida nem esticada)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '3d', 'el-gato'))
from fichas import PADRAO  # noqa: E402

FICHAS = {'beto': dict(PADRAO, png='P01-beto', tronco=(390, 341), ombro_x=128, perna_x=66)}
ATORES = {}
