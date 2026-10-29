"""Verificación ad-hoc del generador de cotización (no hay test runner en el proyecto).
Valida gen_cotizacion.py: que corra, sea idempotente y que lo inyectado coincida con el JSON fuente."""
import json, re, subprocess, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from paths import SRC as SRC_DIR, data as data_path, out as out_path

GEN = os.path.join(SRC_DIR, "cotizacion_html.py")
HTML = out_path("cotizacion.html")
SRC = data_path("cotizacion.json")
bad = []
def ck(n, c, d=""):
    print(("  OK   " if c else "  FAIL ") + n + ((f"  [{d}]") if d and not c else ""))
    if not c: bad.append(n)

r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
ck("generador exit 0", r.returncode == 0, r.stderr[-400:])
h = open(HTML).read()
subprocess.run([sys.executable, GEN], capture_output=True)
ck("idempotente", h == open(HTML).read())

i = h.index("const D = ")
blob = h[i:h.index("const esc", i)]
ck("sin </script> crudo en DATA", blob.lower().count("</script") == 0)
P = json.loads(re.search(r"const D = (\{.*?\});\nconst esc", h, re.S).group(1).replace("<\\/", "</"))
print("  OK   JSON embebido parsea")

S = json.load(open(SRC))

# --- fidelidad: lo inyectado == el JSON fuente (no se transcribe a mano) ---
ck("filas coinciden con la fuente", len(P["filas"]) == len(S["filas"]) == 8, f"{len(P['filas'])} vs {len(S['filas'])}")
ck("total UF coincide", P["total"]["uf"] == S["total_integrador"]["uf"])
ck("total CLP coincide", P["total"]["clp"] == S["total_integrador"]["clp"])
ck("HH coincide", P["totales"]["hh"] == S["totales"]["hh"])
ck("venta servicio coincide", P["totales"]["venta_servicio_uf"] == S["totales"]["venta_servicio_uf"])
ck("venta hardware coincide", P["hardware"]["venta_uf"] == S["hardware"]["venta_uf"])
ck("items de hardware coinciden", len(P["hardware"]["items"]) == len(S["hardware"]["items"]) == 6)
ck("items de logística coinciden", len(P["logistica"]["items"]) == len(S["logistica"]["items"]) == 5)
ck("fuera de alcance = [6]", P["fuera"] == [6], str(P["fuera"]))

# --- integridad del contenido ---
ck("E6 sin precio en el HTML", next(f for f in P["filas"] if f["num"] == 6)["venta_uf"] == 0)
ck("7 filas con precio", sum(1 for f in P["filas"] if f["venta_uf"] > 0) == 7)
ck("medidor sin muestra n", next(i for i in P["hardware"]["items"] if "SATEC" in i["item"])["n"] is None)
ck("5 equipos con muestra", sum(1 for i in P["hardware"]["items"] if i["n"]) == 5)
ck("advertencia de tarifa 2023 en el HTML", "agosto de 2023" in h)
ck("advertencia de muestra ausente en el HTML", ("sin n" in h) or ("sin muestra" in h))
ck("fuera de alcance explicado", "SCR/XR" in h and "USACH" in h)
ck("margen total 42,1%", P["total"]["margen_pct"] == 42.1)

# --- higiene del artefacto ---
ck("sin __DATA__", "__DATA__" not in h)
ck("sin rojo prohibido", not re.findall(r"#(dc2626|ef4444|d32f2f)", h, re.I))
ck("tildes", all(w in h for w in ("Cotización", "Logística", "advertencia", "ingeniería")))
ck("sin NaN ni undefined renderizados", "NaN" not in h and "undefined" not in h)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
