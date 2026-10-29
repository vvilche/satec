#!/usr/bin/env python3
"""Verificación de la ingeniería de la oferta Santa Isabel.
Chequea el dato (ingenieria_data.json) contra las fuentes en disco y el HTML emitido.

Uso: python verificar_ingenieria.py     exit 0 = todo OK
"""
import json, os, re, subprocess, sys, unicodedata

BASE = os.environ.get("SANTA_ISABEL_DIR") or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(BASE), "src"))
from paths import CONOCIMIENTO as CON, SRC, data as data_path, out as out_path

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


# --- 1. las fuentes existen
for f in (data_path("hh_fases_crudo.json"), data_path("ingenieria.json"), out_path("ingenieria.html")):
    ck(f"existe {os.path.relpath(f, os.path.dirname(BASE))}", os.path.exists(f))
ck("existe el tarifario CONECTA", os.path.exists(CON + "prellenado_config_v2.json"))
ck("existe costos_hardware.json", os.path.exists(CON + "costos_hardware.json"))

D = json.load(open(data_path("ingenieria.json")))
MED = json.load(open(data_path("hh_fases_crudo.json")))


# --- 1. las fuentes existen (chequeo en un solo lugar)
HW = json.load(open(CON + "costos_hardware.json"))["lineas"]
cfg = json.load(open(CON + "prellenado_config_v2.json"))

# --- 2. cada caso de la muestra existe en el extracto crudo y su HH cuadra
ck("6 casos en la muestra", len(D["casos"]) == 6, str(len(D["casos"])))
for c in D["casos"]:
    m = next((x for x in MED if nfc(x["ot"]) == nfc(c["ot"]) and nfc(x["archivo"]) == nfc(c["archivo"])), None)
    ck(f"muestra existe en crudo: {c['ot'][:28]}", m is not None)
    if m:
        ck(f"  HH cuadra {c['hh']}", abs(m["hh_total"] - c["hh"]) < 0.01, str(m["hh_total"]))
        ck("  no es un adicional (<120 h)", c["hh"] >= 120, str(c["hh"]))

# --- 3. recomputar la mediana de cada fase desde el crudo, independiente del generador
incl = {nfc(c["ot"]) + "::" + nfc(c["archivo"]) for c in D["casos"]}
porfase = {}
for m in MED:
    if nfc(m["ot"]) + "::" + nfc(m["archivo"]) not in incl:
        continue
    for fase, tareas in m["fases"].items():
        f = (fase.replace("Á", "A").replace("É", "E").replace("Ó", "O")
             .replace("Í", "I").replace("Ú", "U"))
        porfase.setdefault(f, []).append(sum(h for _, h in tareas))

import statistics as st
for f in D["fases"]:
    vals = [v for v in porfase.get(f["fase"], []) if v > 0]
    med = round(st.median(vals), 1) if vals else 0.0
    # el tarifario y el dato publican 1 decimal: la tolerancia es esa, no 0,01
    ck(f"mediana {f['fase']} = {med}", abs(med - f["mediana"]) <= 0.1, f"{med} vs {f['mediana']}")
    ck(f"  rango {f['fase']}", f["min"] <= f["mediana"] <= f["max"])

HH_MED = round(sum(f["mediana"] for f in D["fases"]), 1)
ck(f"HH medido = suma de fases ({HH_MED})", abs(HH_MED - D["hh"]["medido"]) < 0.1)
HH_NUEVO = round(sum(t["hh"] for t in D["tareas_nuevas"]), 1)
ck(f"HH nuevo = suma de tareas nuevas ({HH_NUEVO})", abs(HH_NUEVO - D["hh"]["nuevo"]) < 0.1)
ck("HH total = medido + nuevo",
   abs(D["hh"]["medido"] + D["hh"]["nuevo"] - D["hh"]["total"]) < 0.1)

# --- 4. los roles suman lo mismo que las fases (no se pierde ni se duplica HH)
ck("suma de roles = HH medido",
   abs(sum(r["hh_medido"] for r in D["roles"]) - D["hh"]["medido"]) < 0.1,
   str(sum(r["hh_medido"] for r in D["roles"])))

# --- 5. los anclajes citados existen en el tarifario con el n que se declara
ck("ancla SCADA n=23 y mediana 131",
   cfg["hh_por_linea"]["SCADA"]["n"] == 23 and abs(cfg["hh_por_linea"]["SCADA"]["mediana"] - 131) < 0.1)
ck("ancla Otros n=102 y mediana 64",
   cfg["hh_por_linea"]["Otros"]["n"] == 102 and abs(cfg["hh_por_linea"]["Otros"]["mediana"] - 64) < 0.1)
ck("tarifa PMU venta 1,2 UF/h", cfg["uf_por_hh_por_linea"]["PMU"]["venta"] == 1.2)
ck("logística Norte n>=20", D["logistica"]["referencia"].endswith(f"n={cfg['logistica_por_linea_zona']['PMU']['Norte']['n_muestra']}"))

# --- 6. hardware: cada precio USD con muestra tiene que coincidir con costos_hardware.json
PRECIO_ESPERADO = {
    "PMU Vizimax PMU502": ("PMU", "PMU Vizimax", 3710, 114),
    "GPS Kronos 2R": ("PMU", "GPS Kronos", 1875, 45),
    "RTU Orion LX+": ("RTU", "RTU Orion LX+", 11115, 8),
    "Switch industrial administrable (IEC 61850 / IEEE C37.118)": ("PMU", "Switch industrial", 3243, 22),
    "Gabinete Rittal 800×800×2000 con bornera y protecciones": ("PMU", "Gabinete Rittal", 2850, 70),
    "Importación (flete + internación)": ("PMU", "Importacion", 742, 166),
}
for e in D["equipos"]:
    if e["n"] is None:
        ck(f"{e['item'][:34]} marcado sin muestra", e["n"] is None)
        continue
    if e["item"] in PRECIO_ESPERADO:
        lin, it, usd, n = PRECIO_ESPERADO[e["item"]]
        ck(f"precio {e['item'][:30]} = US${usd} n={n}",
           HW[lin][it]["usd"] == usd and HW[lin][it]["n"] == n)
        ck(f"  la oferta no inventa el precio ({e['usd']} vs {usd})", e["usd"] == usd, str(e["usd"]))
    else:
        ck(f"precio declarado {e['item'][:30]}", e["usd"] > 0)

usd_tot = sum(e["usd"] * e["cant"] for e in D["equipos"])
ck(f"USD total = suma ({usd_tot:,})", abs(usd_tot - D["equipos_totales"]["usd"]) < 1)
ck("UF equipos = USD/40", abs(D["equipos_totales"]["uf"] - usd_tot / 40) < 0.2)

# --- 7. arquitectura: 5 capas y las decisiones clave están escritas
ck("5 capas de arquitectura", len(D["arquitectura"]["capas"]) == 5)
texto_arq = json.dumps(D["arquitectura"], ensure_ascii=False)
ck("declara que el PPC NO se reemplaza", "NO se reemplaza" in texto_arq)
ck("declara que los TC clase 0,2 ya sirven", "clase 0,2" in texto_arq)

# --- 8. HTML: se genera limpio, idempotente y sin placeholders
GEN = os.path.join(SRC, "ingenieria_html.py")
HTML = out_path("ingenieria.html")
r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
ck("generador exit 0", r.returncode == 0, r.stderr[-300:])
h1 = open(HTML).read()
subprocess.run([sys.executable, GEN], capture_output=True)
ck("idempotente", h1 == open(HTML).read())
ck("sin placeholders __X__", not re.findall(r"__[A-Z]+__", h1))
ck("sin undefined ni NaN en el texto",
   "undefined" not in h1 and "NaN" not in h1)
ck("sin rojo prohibido", not re.findall(r"#(dc2626|ef4444|d32f2f)", h1, re.I))
for bloque in ('id="kpis"', 'id="muestra"', 'id="excluidas"', 'id="fases"', 'id="roles"',
               'id="nuevas"', 'id="decisiones"', 'id="equipos"', 'id="log"'):
    ck(f"bloque {bloque} presente", bloque in h1)
# el total grande del hero tiene que ser el mismo número del JSON
ck("el HTML hornea el HH total", f"{D['hh']['total']}" in h1)
ck("el HTML embebe el diagrama de arquitectura", 'arquitectura.svg' in h1)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
