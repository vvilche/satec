#!/usr/bin/env python3
"""Verificación del documento que se envía al Mandante.

Lo que tiene que garantizar no es que se vea bien: es que NO se haya colado
nada del análisis interno. Un documento con el nombre del incumbente, con el
"si la respuesta es no" o con los riesgos de CONECTA, no se envía.

Uso: python verificar_preguntas_cliente.py     exit 0 = todo OK
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from paths import data as data_path, out as out_path

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


CLI = data_path("preguntas_cliente.html")
INTC = data_path("preguntas_cliente.json")
INT = data_path("preguntas.json")
HTML = out_path("preguntas_cliente.html")

# --- 1. generadores y artefactos
# IMPORTANTE: los generadores se corren en una COPIA temporal, no sobre el árbol.
# Si se corrieran acá, reconstruirían preguntas_cliente.json desde preguntas.json
# y cualquier rastro interno inyectado desaparecería antes de que se lo busque:
# el verificador estaría de acuerdo consigo mismo y nunca fallaría.
_tmp = tempfile.mkdtemp(prefix="verif-cliente-")
try:
    for f in ("preguntas_cliente.py", "preguntas_cliente_html.py", "preguntas.py",
              "preguntas_html.py", "estilo.py"):
        shutil.copy(os.path.join(BASE_DIR, "src", f), os.path.join(_tmp, f))
    open(os.path.join(_tmp, "paths.py"), "w").write(
        f"import os\nDATA={os.path.join(_tmp, 'data')!r}\nOUT={_tmp!r}\n"
        "def data(n): return os.path.join(DATA, n)\n"
        "def out(n): return os.path.join(OUT, n)\n")
    os.makedirs(os.path.join(_tmp, "data"), exist_ok=True)
    # la copia parte del dato interno real, que es el origen de todo
    shutil.copy(INT, os.path.join(_tmp, "data", "preguntas.json"))
    r = subprocess.run([sys.executable, os.path.join(_tmp, "preguntas.py")],
                       capture_output=True, text=True)
    ck("preguntas.py exit 0 (en copia)", r.returncode == 0, r.stderr[-250:])
    for gen in ("preguntas_cliente.py", "preguntas_cliente_html.py"):
        r = subprocess.run([sys.executable, os.path.join(_tmp, gen)],
                           capture_output=True, text=True)
        ck(f"{gen} exit 0 (en copia)", r.returncode == 0, r.stderr[-250:])
    # el artefacto del árbol tiene que ser igual al que produce la copia limpia
    limpio = open(os.path.join(_tmp, "preguntas_cliente.html")).read()
    ck("out/preguntas_cliente.html coincide con su generador",
       open(HTML).read() == limpio)
finally:
    shutil.rmtree(_tmp, ignore_errors=True)

ck("existe data/preguntas_cliente.json", os.path.exists(INTC))
ck("existe out/preguntas_cliente.html", os.path.exists(HTML))

h = open(HTML).read()
D = json.load(open(INTC))
QS = [p for b in D["bloques"] for p in b["preguntas"]]

# --- 2. LA GARANTÍA: nada del análisis interno en el documento
INTERNO = {
    "el efecto de una respuesta negativa": "Si la respuesta es",
    "el rótulo del análisis": "Por qué se pregunta",
    "el nombre del incumbente (Saturn)": "Saturn",
    "la casa de estudios del incumbente": "Estudios Eléctricos",
    "el estado de la licitación (vencida)": "hoy es 29-oct",
    "el criterio de bloqueo": "bloqueante (sin respuesta",
    "el término de riesgo interno": "no se comprometen recursos",
}
for motivo, patron in INTERNO.items():
    ck(f"NO aparece {motivo}", patron not in h)

# --- 3. las preguntas reformuladas tampoco filtran su versión interna
for r_ in D["reformuladas"]:
    ck(f"{r_['n']} reformulada en el documento", r_["cliente"][:40] in h)
    ck(f"{r_['n']} no muestra el texto interno", r_["interno"][:40] not in h)

# --- 4. el documento sí tiene sus 26 preguntas y los 5 gaps
ck("26 preguntas en el documento", len(QS) == 26, str(len(QS)))
faltan = [p["n"] for p in QS if p["n"] not in h]
ck("todas las preguntas están en el HTML", not faltan, str(faltan[:5]))
for g in ("Gap 8", "Gap 9", "Gap 10", "Gap 13", "Gap 14"):
    ck(f"{g} referenciado", g in h)

# --- 5. es una carta de consulta, NO un formulario: no lleva campos para llenar
ck("sin columna de respuesta", "Respuesta del Mandante" not in h)
ck("sin bloque de observaciones", "Observaciones del Mandante" not in h)
ck("sin campos en blanco para escribir", 'class="campo"' not in h)
ck("sin bloque de firma", 'class="firma"' not in h)
ck("sin celdas de respuesta vacías", "td class='resp'" not in h and 'class="resp"' not in h)
ck("las prioritarias van marcadas", "Prioritaria" in h)
ck("tiene membrete de destinatario", 'class="destinatario"' in h)
ck("tiene referencia del asunto", 'class="ref"' in h)
ck("abre con tratamiento formal", "De nuestra consideración" in h)
ck("las prioritarias son las bloqueantes del interno", D["resumen"]["bloqueantes"] == 15,
   str(D["resumen"]["bloqueantes"]))

# --- 6. el interno NO se tocó: sigue teniendo su análisis
INTD = json.load(open(INT))
INTS = [p for b in INTD["bloques"] for p in b["preguntas"]]
ck("el file interno conserva por_que", all(p.get("por_que") for p in INTS))
ck("el file interno conserva si_no", all(p.get("si_no") for p in INTS))
ck("el interno sigue nombrando al incumbente",
   any("Saturn" in p["q"] for p in INTS))

# --- 7. ninguna pregunta del cliente habla en primera persona ni supone la oferta
PRIMERA = ["nuestra oferta", "la arrendamos", "nosotros", "¿cobran"]
sucias = [p["n"] for p in QS for f in PRIMERA if f in p["q"]]
ck("sin primera persona ni supuestos de la oferta", not sucias, str(sucias))

# --- 8. documento bien formado
ck("portada con bandas", 'class="hoja portada"' in h)
ck("encabezado de tres casillas", 'class="encabezado"' in h)
ck("estilo de propuesta inyectado", "--azul: #1F3864" in h)
ck("sin placeholders", not re.findall(r"__[A-Z]+__", h))

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
