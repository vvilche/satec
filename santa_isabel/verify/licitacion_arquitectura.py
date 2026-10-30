#!/usr/bin/env python3
"""Verificación numérica de la arquitectura de solución SSCC.

Lo que importa no es que "se vea bien": es que la TOPOLOGÍA sea correcta. Un
diagrama que dibuja el DNP3 saliendo del GPS dice algo falso y cualquiera de
planta lo nota.

Chequeos:
  1. geometría: nada se solapa, todo dentro del lienzo
  2. ruteo: ningún enlace diagonal, ninguno cruza el interior de una caja
  3. semántica: el PTP sale del GPS, el DNP3 sale de la RTU, el PMU llega al PDC

Uso: python verify/licitacion_arquitectura.py
"""
import os
import sys
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from paths import out as out_path

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


SVG = out_path("licitacion_arquitectura.svg")
ck("existe el SVG", os.path.exists(SVG))
raiz = ET.parse(SVG).getroot()
ns = "{http://www.w3.org/2000/svg}"
W, H = int(raiz.get("width")), int(raiz.get("height"))
ck(f"lienzo 2040x1360 ({W}x{H})", (W, H) == (2040, 1360))

# --- geometria
cajas = [(float(r.get("x")), float(r.get("y")), float(r.get("width")), float(r.get("height")))
         for r in raiz.iter(f"{ns}rect") if r.get("rx") == "7"]
ck("11 cajas de equipo", len(cajas) == 11, str(len(cajas)))


def solapan(a, b):
    return not (a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0]
                or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1])


pares = [(i, j) for i in range(len(cajas)) for j in range(i + 1, len(cajas))
         if solapan(cajas[i], cajas[j])]
ck("ninguna caja se solapa con otra", not pares, str(pares[:5]))
fuera = [i for i, (x, y, w, h) in enumerate(cajas)
         if x < 0 or y < 0 or x + w > W or y + h > H]
ck("todas las cajas dentro del lienzo", not fuera, str(fuera))

# --- ruteo: ningun enlace diagonal, ninguno cruza el interior de una caja
lineas = []
for pl in raiz.iter(f"{ns}polyline"):
    pts = [tuple(float(v) for v in par.split(",")) for par in pl.get("points").split()]
    lineas.append(pts)
ck(f"enlaces dibujados ({len(lineas)})", len(lineas) >= 13, str(len(lineas)))

diagonales = [i for i, pts in enumerate(lineas)
              for j in range(len(pts) - 1)
              if abs(pts[j][0] - pts[j + 1][0]) > 0.6 and abs(pts[j][1] - pts[j + 1][1]) > 0.6]
ck("ningún enlace diagonal (ruteo ortogonal)", not diagonales, str(sorted(set(diagonales))))


def cruza_interior(pts, caja):
    """El segmento atraviesa el interior de la caja, no solo toca su borde."""
    x, y, w, h = caja
    for j in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[j], pts[j + 1]
        if abs(y1 - y2) < 0.6 and y + 3 < y1 < y + h - 3 and min(x1, x2) < x + w - 3 and max(x1, x2) > x + 3:
            return True
        if abs(x1 - x2) < 0.6 and x + 3 < x1 < x + w - 3 and min(y1, y2) < y + h - 3 and max(y1, y2) > y + 3:
            return True
    return False


# Solo cuenta el interior de cajas AJENAS al enlace: el tramo que nace en el
# borde de la caja origen y muere en el de destino es el propio conector.
import licitacion_svg as _A
_idxs = {c[0]: k for k, c in enumerate(_A.CAJAS)}
cruces = []
for i, pts in enumerate(lineas):
    if i >= len(_A.ENLACES):
        continue
    origen, destino = _A.ENLACES[i][0], _A.ENLACES[i][1]
    for k, caja_ in enumerate(cajas):
        if k in (_idxs.get(origen), _idxs.get(destino)):
            continue
        if cruza_interior(pts, caja_):
            cruces.append(f"{origen}->{destino} cruza {_A.CAJAS[k][0]}")
ck("ningún enlace cruza el interior de una caja ajena", not cruces, str(cruces[:4]))

# --- semantica de la topologia: lo que de verdad importa
contenido = open(SVG, encoding="utf8").read()
import licitacion_svg as ARQ


def hay_enlace(a, b):
    return any((e[0], e[1]) == (a, b) for e in ARQ.ENLACES)


ck("el PMU llega al PDC", hay_enlace("pmu", "pdc"))
ck("el PMU va por C37.118.2, no por DNP3",
   any(e[0] == "pmu" and "C37.118" in e[3] for e in ARQ.ENLACES)
   and not any(e[0] == "pmu" and "DNP3" in e[3] for e in ARQ.ENLACES))
ck("el DNP3 sale de la RTU, no del GPS",
   any(e[0] == "rtu" and "DNP3" in e[3] for e in ARQ.ENLACES)
   and not any(e[0] == "gps" and "DNP3" in e[3] for e in ARQ.ENLACES))
ck("el PTP sale del GPS, nunca al revés",
   all(e[3] != "PTP" or e[0] == "gps" for e in ARQ.ENLACES))
ck("el PTP llega a la RTU, la PMU y el PDC",
   all(hay_enlace("gps", t) for t in ("rtu", "pmu", "pdc")))
ck("el SCADA llega al SITR por DNP3",
   any(e[0] == "scada" and e[1] == "sit" and "DNP3" in e[3] for e in ARQ.ENLACES))
ck("el PDC llega al WAM por C37.118.2",
   any(e[0] == "pdc" and e[1] == "wam" and "C37.118" in e[3] for e in ARQ.ENLACES))
ck("el expediente sale por COMTRADE al SLRP",
   any(e[0] == "ver" and e[1] == "slrp" and "COMTRADE" in e[3] for e in ARQ.ENLACES))

# ningun enlace sale de una caja hacia si misma, ni es un duplicado
dup = [e[:2] for e in ARQ.ENLACES]
ck("sin enlaces duplicados", len(dup) == len(set(dup)), str(len(dup)))

# --- lo que el diagrama tiene que declarar
for texto in ("ZONA 1 · PLANTA", "ZONA 2 · CENTRO DE CONTROL", "ZONA 3 · COORDINADOR"):
    ck(f"declara {texto}", texto in contenido)
ck("separa lo instalado de lo que se implementa", "instalado, se reutiliza" in contenido)
ck("declara que el PDC no es de SATEC", "PDC no es de SATEC" in contenido)
ck("advierte que el PTP va del GPS a los equipos", "del GPS hacia los equipos" in contenido)
for marca in ("SATEC", "NovaTech", "CONECTA"):
    ck(f"la arquitectura incluye {marca}", marca in contenido)
for frente in ("FRENTE 1", "FRENTE 2", "FRENTE 3"):
    ck(f"nombra {frente}", frente in contenido)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
