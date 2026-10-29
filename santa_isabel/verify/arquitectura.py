#!/usr/bin/env python3
"""Verificación geométrica del diagrama de arquitectura.

Lee el SVG emitido y comprueba, con aritmética y no con la vista:
  - cada etiqueta de enlace se transforma a coordenadas de lienzo (incluye las rotadas)
    y no se solapa con ninguna caja;
  - nada se sale del lienzo;
  - hay una etiqueta por enlace del modelo;
  - los protocolos clave y los hallazgos técnicos están escritos.

Uso: python verificar_arquitectura.py     exit 0 = todo OK
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import arquitectura_svg as A
from paths import out as out_path

SVG = out_path("arquitectura.svg")
bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


ck("existe arquitectura.svg", os.path.exists(SVG))
s = open(SVG).read()

# ---------------------------------------------------------------- cajas (absolutas)
cajas = []
for m in re.finditer(r'<g id="(\w+)">\s*<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" '
                     r'height="([\d.]+)" rx="14"', s):
    cid = m.group(1)
    x, y, w, h = map(float, m.groups()[1:])
    cajas.append((cid, x, y, w, h))
ck(f"{len(A.CAJAS)} cajas dibujadas", len(cajas) == len(A.CAJAS), str(len(cajas)))
ck("las cajas del modelo están todas", {c[0] for c in cajas} == {c[0] for c in A.CAJAS},
   str({c[0] for c in A.CAJAS} ^ {c[0] for c in cajas}))

# ---------------------------------------------------------------- etiquetas
# Hay UN rect de etiqueta por enlace (height=28, rx=5). Los rotados viven dentro de
# <g transform="translate(X,Y) rotate(-90)">, así que su (x,y) es local al grupo.
etiquetas = []   # (x, y, w, h) en coordenadas de LIENZO
for m in re.finditer(r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="28" rx="5"', s):
    x, y, w = map(float, m.groups())
    pre = s[:m.start()]
    g = None
    for gm in re.finditer(r'<g transform="translate\(([\d.]+),([\d.]+)\) rotate\(-90\)">', pre):
        g = (float(gm.group(1)), float(gm.group(2)))
        # solo cuenta si el </g> de ese grupo viene DESPUÉS del rect
        if s.find("</g>", gm.end()) > m.start():
            break
        g = None
    if g is None:
        etiquetas.append((x, y, w, 28))
    else:
        tx, ty = g
        # rotate(-90) sobre (x,y) local: (x', y') = (y, -x) → absoluto (tx + y, ty - x)
        c1 = (tx + y, ty - x)
        c2 = (tx + y + 28, ty - (x + w))
        x0, x1 = sorted((c1[0], c2[0]))
        y0, y1 = sorted((c1[1], c2[1]))
        etiquetas.append((x0, y0, x1 - x0, y1 - y0))

horiz, rot = etiquetas, []

n_etq = len(horiz) + len(rot)
ck(f"una etiqueta por enlace ({n_etq} de {len(A.ENLACES)})", n_etq == len(A.ENLACES),
   f"{len(horiz)} horizontales + {len(rot)} rotadas")

# ---------------------------------------------------------------- solapamientos
choques = []
for x, y, w, h in horiz + rot:
    for cid, cx, cy, cw, ch in cajas:
        if not (x + w <= cx or x >= cx + cw or y + h <= cy or y >= cy + ch):
            choques.append((cid, round(x), round(y), round(w), round(h)))
ck("ninguna etiqueta se solapa con una caja", not choques, str(choques))

# ---------------------------------------------------------------- lienzo
fuera_caja = [(cid, x + w, y + h) for cid, x, y, w, h in cajas if x + w > A.W or y + h > A.H]
ck(f"ninguna caja se sale del lienzo {A.W}×{A.H}", not fuera_caja, str(fuera_caja))
fuera_etq = [(round(x), round(y)) for x, y, w, h in horiz + rot
             if x < 0 or y < 0 or x + w > A.W or y + h > A.H]
ck("ninguna etiqueta se sale del lienzo", not fuera_etq, str(fuera_etq))

# ---------------------------------------------------------------- contenido técnico
for proto in ("C37.118.2", "ICCP", "DNP3", "IEC 61850", "IRIG-B", "Modbus TCP"):
    ck(f"protocolo {proto} presente", proto in s)

sin_def = [e for e in A.ENLACES if e[4] == "incompleto"]
ck("2 enlaces marcados sin definir", len(sin_def) == 2, str(len(sin_def)))
ck("el enlace CC→CEN está entre los no definidos",
   any(e[0] == "cc" and e[1] == "cen" for e in sin_def))
ck("declara que el PDC no lo fabrica SATEC", "NO lo fabrica SATEC" in s)
ck("declara que el PPC no se reemplaza", "NO se reemplaza" in s)
ck("el PPC recibe la consigna del CEN (vía CC)",
   any(e[0] == "cc" and e[1] == "ppc" for e in A.ENLACES))
ck("declara que los TC no se reemplazan", "No se reemplazan" in s)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
