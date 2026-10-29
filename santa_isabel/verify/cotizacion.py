"""Verificación ad-hoc de cotizar.py — no hay test runner en el proyecto.
Valida aritmética, trazabilidad de fuentes y coherencia del JSON que consumirá el HTML."""
import json, subprocess, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from paths import SRC, data as data_path

GEN = os.path.join(SRC, "cotizar.py")
DAT = data_path("cotizacion.json")
bad = []
def ck(n, c, d=""):
    print(("  OK   " if c else "  FAIL ") + n + ((f"  [{d}]") if d and not c else ""))
    if not c: bad.append(n)

r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
ck("cotizar.py exit 0", r.returncode == 0, r.stderr[-400:])
ck("escribe data/cotizacion.json", os.path.exists(DAT))

C = json.load(open(DAT))
t, h, ti, lg = C["totales"], C["hardware"], C["total_integrador"], C["logistica"]
F = C["filas"]

# --- estructura de los 8 entregables ---
ck("8 filas", len(F) == 8, str(len(F)))
ck("numeración 1..8", sorted(f["num"] for f in F) == list(range(1, 9)))
ck("E6 fuera de alcance", [f["num"] for f in F if f["fiable"] == "FUERA"] == [6])
ck("E6 sin precio", next(f for f in F if f["num"] == 6)["venta_uf"] == 0)
ck("7 entregables con precio", sum(1 for f in F if f["venta_uf"] > 0) == 7)
ck("toda fila con fuente", all(f.get("metodo") for f in F))
ck("n baja marcada", next(f for f in F if f["num"] == 4)["fiable"] == "EXTRAÍDO (n bajo)")

# --- aritmética del servicio ---
ck("HH servicio = suma filas", abs(t["hh_servicio"] - round(sum(f["hh"] for f in F), 1)) < 0.2)
ck("HH total = servicio + logística", abs(t["hh"] - (t["hh_servicio"] + t["hh_logistica"])) < 0.05)
ck("venta = costo/0.6", abs(t["venta_servicio_uf"] - t["costo_servicio_uf"] / 0.6) < 0.2,
   f"{t['venta_servicio_uf']} vs {t['costo_servicio_uf']/0.6:.1f}")
ck("margen servicio 40%", t["margen_servicio_pct"] == 40)

# --- hardware ---
ck("costo USD = suma ítems", h["costo_usd"] == sum(i["usd"] for i in h["items"]))
ck("UF/USD = 40", h["uf_usd"] == 40)
ck("costo UF = USD/40", abs(h["costo_uf"] - h["costo_usd"] / 40) < 0.2)
ck("venta HW = costo/(1-0.444)", abs(h["venta_uf"] - h["costo_uf"] / (1 - 0.444)) < 0.5)
ck("margen HW declarado", h["margen_pct"] == 44.4)
ck("5 ítems con muestra n", sum(1 for i in h["items"] if i["n"]) == 5)
ck("SATEC sin n (declarado)", next(i for i in h["items"] if "SATEC" in i["item"])["n"] is None)

# --- total integrador ---
ck("total = servicio + HW", abs(ti["uf"] - (t["venta_servicio_uf"] + h["venta_uf"])) < 0.3)
ck("costo total = servicio + HW", abs(ti["costo_uf"] - (t["costo_servicio_uf"] + h["costo_uf"])) < 0.3)
ck("margen = venta - costo", abs(ti["margen_uf"] - (ti["uf"] - ti["costo_uf"])) < 0.05)
ck("margen % recalculado coincide", abs(ti["margen_pct"] - ti["margen_uf"] / ti["uf"] * 100) < 0.15)
ck("margen total >= 40%", ti["margen_pct"] >= 40, str(ti["margen_pct"]))
ck("CLP = UF * 41237.01", abs(ti["clp"] - ti["uf"] * 41237.01) < 2)
ck("UF del día registrada", ti["uf_hoy"] == 41237.01)

# --- logística ---
ck("logística con referencia n=37", "n=37" in (lg["referencia"] or ""))
ck("costo logística = suma items", abs(lg["costo_uf"] - sum(i["costo_uf"] for i in lg["items"])) < 0.2)
ck("5 eventos", len(lg["items"]) == 5, str(len(lg["items"])))

# --- fuentes ---
ck("fuente HH", "prellenado_config_v2" in C["fuente_hh"])
ck("fuente HW", "costos_hardware" in C["fuente_hw"])
ck("advertencia tarifa 2023", "2023" in C["advertencia_tarifa"])

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
