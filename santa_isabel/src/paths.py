"""Rutas del proyecto Santa Isabel — un solo lugar.

    santa_isabel/
      src/     generadores y cálculo
      data/    JSON intermedios (incluye el crudo de los BOMs)
      out/     HTML publicado
      verify/  verificadores
      docs/    handoff y la aritmética
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "out")
VERIFY = os.path.join(ROOT, "verify")
DOCS = os.path.join(ROOT, "docs")

for d in (SRC, DATA, OUT, VERIFY, DOCS):
    os.makedirs(d, exist_ok=True)

# --- fuentes externas (viven fuera del repo, son del usuario)
CONOCIMIENTO = os.path.expanduser("~/CONECTA_Proyecto/CONECTA_Conocimiento/")
OPERACIONES = os.path.expanduser("~/Documents/Conocimiento Conecta/Operaciones")

# --- artefactos
def data(name):
    return os.path.join(DATA, name)


def out(name):
    return os.path.join(OUT, name)
