#!/usr/bin/env python3
"""Verificación numérica del diagrama de los tres frentes de ContourGlobal.

No confía en la vista: mide los rectángulos del SVG.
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
ck(f"lienzo 1860x1120 ({W}x{H})", (W, H) == (1860, 1120))

cajas = [(float(r.get("x")), float(r.get("y")), float(r.get("width")), float(r.get("height")))
         for r in raiz.iter(f"{ns}rect") if r.get("rx") == "8"]
ck("14 cajas", len(cajas) == 14, str(len(cajas)))


def solapan(a, b):
    return not (a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0]
                or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1])


pares = [(i, j) for i in range(len(cajas)) for j in range(i + 1, len(cajas))
         if solapan(cajas[i], cajas[j])]
ck("ninguna caja se solapa con otra", not pares, str(pares[:5]))
fuera = [i for i, (x, y, w, h) in enumerate(cajas) if x < 0 or y < 0 or x + w > W or y + h > H]
ck("todas las cajas dentro del lienzo", not fuera, str(fuera))

capas = [(float(r.get("x")), float(r.get("y")), float(r.get("width")), float(r.get("height")))
         for r in raiz.iter(f"{ns}rect") if r.get("rx") == "10"]
ck("3 capas (instalado / falta / resultado)", len(capas) == 3, str(len(capas)))

bandas = sorted((y, y + h) for (_, y, _, h) in capas)
huerfanas = [(x, y) for (x, y, w, h) in cajas if not any(y0 <= y + h / 2 <= y1 for y0, y1 in bandas)]
ck("cada caja cae dentro de una capa", not huerfanas, str(huerfanas))

# etiquetas de enlace: las que llevan texto no vacio
ETIQ = {"C37.118.2", "protocolo", "consulta", "tiempo", "PTP", "DNP3 / IEC 104",
        "cierra", "rehace", "verifica", "?"}
etiquetas = [(float(t.get("x")), float(t.get("y")), (t.text or "").strip())
             for t in raiz.iter(f"{ns}text") if (t.text or "").strip() in ETIQ]
ck("etiquetas de enlace presentes", len(etiquetas) >= 9, str(len(etiquetas)))

pisadas = [(px, py, txt) for (px, py, txt) in etiquetas
           if any((x - 0) <= px <= (x + w) and (y - 0) <= py <= (y + h)
                  for (x, y, w, h) in cajas)]
ck("ninguna etiqueta cae dentro de una caja", not pisadas, str(pisadas[:4]))

contenido = open(SVG, encoding="utf8").read()

# Los tres frentes tienen que estar nombrados con su carta
for frente, carta in (("FRENTE 1", "DE07291-26"), ("FRENTE 2", "DE08679-26"), ("FRENTE 3", "PDCE")):
    ck(f"el diagrama nombra {frente} con {carta}", frente in contenido and carta in contenido)

# La distincion que sostiene la propuesta
ck("separa lo instalado de lo que se implementa", "YA ESTÁ INSTALADO" in contenido)
ck("declara que el PDC no es de SATEC", "PDC no es de SATEC" in contenido)
for marca in ("SATEC", "NovaTech", "CONECTA"):
    ck(f"la arquitectura incluye {marca}", marca in contenido)
ck("no promete reemplazar la PMU existente", "4 puntos de monitoreo" in contenido)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
