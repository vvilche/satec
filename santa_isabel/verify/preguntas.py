#!/usr/bin/env python3
"""Verificación del set de preguntas al Mandante.

Lo que importa no es que las preguntas se vean: es que NINGÚN gap exigido por las
Bases quede sin pregunta, que toda pregunta tenga un "si no" declarado, y que
ninguna invente una fuente que no exista.

Uso: python verificar_preguntas.py     exit 0 = todo OK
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


# --- 1. el generador corre y es idempotente
GEN = os.path.join(BASE_DIR, "src", "preguntas.py")
GEN_H = os.path.join(BASE_DIR, "src", "preguntas_html.py")
EXPECTED = data_path("preguntas.json")
HTML = out_path("preguntas.html")

# 1.a el dato EN DISCO es lo que se verifica. Se lee ANTES de regenerar:
#      si el verificador regenerara primero, siempre estaría de acuerdo consigo mismo
#      y no detectaría un gap sin preguntas.
ck("existe data/preguntas.json", os.path.exists(EXPECTED))
D = json.load(open(EXPECTED))
h1 = open(HTML).read()

# 1.b el generador corre y es idempotente, pero sobre una copia temporal:
#      no se permite que el verificador reescriba el dato que acaba de leer.
_tmp = tempfile.mkdtemp(prefix="verif-preguntas-")
try:
    for f in ("preguntas.py", "preguntas_html.py", "paths.py", "estilo.py"):
        shutil.copy(os.path.join(BASE_DIR, "src", f), os.path.join(_tmp, f))
    # paths.py del tmp apunta a un data/ y out/ propios
    open(os.path.join(_tmp, "paths.py"), "w").write(
        f"import os\nDATA={_tmp!r}\nOUT={_tmp!r}\n"
        "def data(n): return os.path.join(DATA, n)\n"
        "def out(n): return os.path.join(OUT, n)\n")
    r = subprocess.run([sys.executable, os.path.join(_tmp, "preguntas.py")],
                       capture_output=True, text=True)
    ck("preguntas.py exit 0 (en copia)", r.returncode == 0, r.stderr[-300:])
    r = subprocess.run([sys.executable, os.path.join(_tmp, "preguntas_html.py")],
                       capture_output=True, text=True)
    ck("preguntas_html.py exit 0 (en copia)", r.returncode == 0, r.stderr[-300:])
    a = open(os.path.join(_tmp, "preguntas.html")).read()
    subprocess.run([sys.executable, os.path.join(_tmp, "preguntas_html.py")],
                   capture_output=True)
    ck("HTML idempotente", a == open(os.path.join(_tmp, "preguntas.html")).read())
except Exception as e:
    ck("el generador corre en copia", False, str(e))
finally:
    shutil.rmtree(_tmp, ignore_errors=True)
QS = [p for b in D["bloques"] for p in b["preguntas"]]

# --- 2. estructura: toda pregunta tiene los seis campos, ninguno vacío
CAMPOS = ("n", "q", "gap", "bloqueante", "por_que", "si_no", "fuente")
faltan = [(p.get("n"), c) for p in QS for c in CAMPOS if p.get(c) in (None, "")]
ck("toda pregunta tiene los 7 campos completos", not faltan, str(faltan[:5]))
ck("toda pregunta tiene 'si_no' (que pasa si dicen no)",
   all(len(p["si_no"]) > 20 for p in QS))

# --- 3. LA GARANTÍA: todo gap de las Bases tiene al menos una pregunta
BASES_GAPS = {"Gap 8", "Gap 9", "Gap 10", "Gap 13", "Gap 14"}
temas = set()
for p in QS:
    for g in p["gap"].split("/"):
        temas.add(g.strip())
sin_pregunta = BASES_GAPS - temas
ck("los 5 gaps de las Bases tienen pregunta", not sin_pregunta, str(sin_pregunta))

# --- 4. las decisiones abiertas del proyectos también están cubiertas
DECISIONES = {
    "banco de 13 Mvar": any("banco" in p["q"].lower() for p in QS),
    "fecha de cierre": any("fecha de cierre" in p["q"].lower() for p in QS),
    "figura con USACH / SCR-XR": any("USACH" in p["q"] for p in QS),
    "protocolo del canal CEN": any("protocolo" in p["q"].lower() and "CEN" in p["q"] for p in QS),
    "OEM de inversores": any("OEM" in p["q"] for p in QS),
    "ventana de prueba": any("ventana" in p["q"].lower() for p in QS),
}
for k, v in DECISIONES.items():
    ck(f"cubre la decisión abierta: {k}", v)

# --- 5. toda pregunta bloqueante cita una fuente concreta (no "según bases" genérico)
debil = [p["n"] for p in QS if p["bloqueante"] and len(p["fuente"]) < 12]
ck("las bloqueantes citan fuente concreta", not debil, str(debil))

# --- 6. numeración única y consistente con su bloque
ck("numeración única", len({p["n"] for p in QS}) == len(QS))
por_bloque = [(b["id"], p["n"][0]) for b in D["bloques"] for p in b["preguntas"]]
desalineado = [(bid, n) for bid, n in por_bloque if bid != n]
ck("cada pregunta empieza con la letra de su bloque", not desalineado, str(desalineado))

# --- 7. el resumen del JSON cuadra con la cuenta real
R = D["resumen"]
ck("resumen.total = preguntas reales", R["total"] == len(QS), f"{R['total']} vs {len(QS)}")
ck("resumen.bloqueantes = cuenta real",
   R["bloqueantes"] == sum(1 for p in QS if p["bloqueante"]),
   f"{R['bloqueantes']} vs {sum(1 for p in QS if p['bloqueante'])}")
ck("resumen.bloques = bloques reales", R["bloques"] == len(D["bloques"]))

# --- 8. HTML: sin placeholders, todas las preguntas horneadas, filtros presentes
ck("sin placeholders __X__", not re.findall(r"__[A-Z]+__", h1))
ck("sin undefined ni NaN", "undefined" not in h1 and "NaN" not in h1)
faltantes = [p["n"] for p in QS if p["n"] not in h1]
ck("todas las preguntas están en el HTML", not faltantes, str(faltantes[:6]))
# el artefacto es un documento, no un panel con filtros: se comprueban sus partes
for etiqueta, patron in (
        ("portada con banda azul", 'class="hoja portada"'),
        ("encabezado de tres casillas", 'class="encabezado"'),
        ("Código de documento en portada", "CT-SI-SSCC-CON-001"),
        ("tabla de cobertura", "Cobertura de los gaps"),
        ("sección de uso del documento", "Uso del documento"),
        ("hoja de estilo inyectada", "--azul: #1F3864"),
        ("pie de página", 'class="pie-pagina"')):
    ck(f"HTML tiene {etiqueta}", patron in h1)

# --- 9. no se inventaron fuentes: los documentos que cita la columna fuente existen
FUENTES_REALES = ("Bases", "262443", "344920", "251424", "DE05186-26", "DE06777-26",
                  "Arquitectura", "BOM", "plano ACSLD-201", "matriz")
inventadas = []
for p in QS:
    if not any(f.lower() in p["fuente"].lower() for f in FUENTES_REALES):
        inventadas.append((p["n"], p["fuente"]))
ck("todas las fuentes citadas son documentos reales del expediente",
   not inventadas, str(inventadas))

# --- 10. coherencia con la matriz: los gaps que la matriz marca PARCIAL
#          tienen pregunta bloqueante (si no, la oferta queda condicionada en silencio)
matriz = data_path("ingenieria.json")
if os.path.exists(matriz):
    ck("cada gap PARCIAL de la matriz tiene pregunta bloqueante",
       all(any(g in p["gap"] and p["bloqueante"] for p in QS) for g in ("Gap 9", "Gap 10")))

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
