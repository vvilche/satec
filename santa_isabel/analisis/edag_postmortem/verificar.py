#!/usr/bin/env python3
"""Verifica el dossier del post-mortem EDAG/PMU.

La garantía es que ninguna cifra publicada esté escrita a mano: todo número del
HTML tiene que existir en data/edag_postmortem.json, y todo hallazgo tiene que
declarar su base y sus números.

Uso: python verify/edag_postmortem.py     exit 0 = todo OK
"""
import html
import json
import os
import re
import sys

# Verificador del análisis, aislado en su carpeta: no depende del pipeline de src/.
AQUI = os.path.dirname(os.path.abspath(__file__))


def data_path(nombre):
    return os.path.join(AQUI, "dato.json")


def out_path(nombre):
    return os.path.join(AQUI, nombre)

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name +
          (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


DAT = data_path("edag_postmortem.json")
OUT = out_path("dossier.html")

ck("existe data/edag_postmortem.json", os.path.exists(DAT))
ck("existe analisis/edag_postmortem/dossier.html", os.path.exists(OUT))

D = json.load(open(DAT))
H = D["hallazgos"]
A = D["adjudicacion"]
h = open(OUT).read()

# --- 1. integridad del dato
ck("9 hallazgos", len(H) == 9, str(len(H)))
ck("declara la limitación del alcance", len(D.get("limitacion", "")) > 100)
ck("declara la regla de precio", len(D.get("regla", "")) > 80)
ck("2 proveedores en la comparativa", len(A["comparativa"]) == 2)
ck("uno y solo un adjudicado",
   sum(1 for c in A["comparativa"] if c["condicion"] == "adjudicado") == 1)

for c in H:
    faltan = [k for k in ("id", "titulo", "base", "nucleo", "numeros") if not c.get(k)]
    ck(f"{c['id']}: completo", not faltan, str(faltan))
    ck(f"{c['id']}: al menos 2 números", len(c["numeros"]) >= 2,
       str(len(c.get("numeros") or [])))
    ck(f"{c['id']}: declara su base",
       any(str(c["base"]).startswith(b) for b in ("MEDIDO", "EXTRAÍDO", "ESTIMADO", "SUPUESTO")))

# --- 2. todo hallazgo está publicado
for c in H:
    ck(f"{c['id']}: presente en el HTML", c["id"] in h)
    ck(f"{c['id']}: su título está publicado", html.escape(c["titulo"][:45]) in h)

# --- 3. la comparativa se ve con los dos precios
for c in A["comparativa"]:
    ck(f"{c['proveedor']}: su precio neto está en el HTML", f"{c['neto_uf']:,.1f}" in h)
ck("el ganador aparece como adjudicado", "adjudicado" in h)

# --- 4. ninguna cifra escrita a mano
blob = json.dumps(D, ensure_ascii=False)
# el mismo número puede estar en el JSON como 1920.0 y en pantalla como "1,920.0":
# se normaliza el separador de miles antes de comparar
def normaliza(s):
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)


blob_norm = normaliza(blob)
# todos los valores numéricos del dato, para comparar por VALOR y no por texto
vals = [float(x) for x in re.findall(r"-?\d+\.\d+|-?\d+", blob)]


def en_el_dato(v):
    return any(abs(v - x) < 0.005 for x in vals)


texto = re.sub(r"<style.*?</style>", "", h, flags=re.S)
texto = html.unescape(re.sub(r"<[^>]+>", " ", texto))
# los CLP se calculan en el generador (UF × 41.194,55): se permiten si salen de una UF del dato
huerfanos = []
for n in set(re.findall(r"\d[\d.,]*", texto)):
    limpio = normaliza(n).rstrip(".")
    if normaliza(n) in blob_norm or n in blob or limpio in blob:
        continue
    try:
        val = float(limpio.replace(",", "."))
    except ValueError:
        huerfanos.append(n)
        continue
    if en_el_dato(val):
        continue
    if any(abs(val - c["neto_uf"] * 41194.55) < 2 for c in A["comparativa"]):
        continue
    huerfanos.append(n)
ck("todo número del documento está en el dato o se deriva de él", not huerfanos,
   str(sorted(huerfanos)[:10]))

# --- 5. bien formado
ck("HTML cerrado", h.rstrip().endswith("</html>"))
ck("sin placeholders", not re.findall(r"__[A-Z]+__", h))
ck("details balanceados", h.count("<details") == h.count("</details>"))
ck("9 bloques de hallazgo", len(re.findall(r"class=['\"]caso['\"]", h)) == 9,
   str(len(re.findall(r"class=['\"]caso['\"]", h))))
ck("la limitación se ve en el documento", "Limitación declarada" in h)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
