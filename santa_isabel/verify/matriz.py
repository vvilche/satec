#!/usr/bin/env python3
"""Verificación ad-hoc — matriz Santa Isabel (gen_matriz.py → matriz_santa_isabel.html).
El proyecto no tiene test runner ni build: esto cubre el generador y el artefacto emitido.
Uso: python3 hermes-verify-matriz.py
"""
import json, re, subprocess, sys, tempfile, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from paths import SRC, out as out_path

GEN = os.path.join(SRC, "matriz.py")
HTML = out_path("matriz.html")
bad = []

def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + ((f"  [{detail}]") if detail and not cond else ""))
    if not cond:
        bad.append(name)

# --- generador: corre limpio e idempotente ---
r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
ck("generador exit 0", r.returncode == 0, r.stderr[-400:])
h = open(HTML).read()
subprocess.run([sys.executable, GEN], capture_output=True)
ck("idempotente (2 corridas = mismo HTML)", h == open(HTML).read())

# --- payload embebido ---
i = h.index("const DATA =")
ck("sin </script> crudo en DATA", h[i:h.index("const esc", i)].lower().count("</script") == 0)
D = json.loads(re.search(r"const DATA = (\{.*?\});\nconst esc", h, re.S).group(1).replace("<\\/", "</"))
print("  OK   JSON embebido parsea")

E, A, G, S, k = D["entregables"], D["activo"], D["gaps"], D["saturn"], D["kpi"]
est = [e["estado"] for e in E]
ck("8 entregables / 5 gaps / 6 cartas / 4 SSCC",
   (len(E), len(G), len(D["expediente"]), len(S)) == (8, 5, 6, 4))
ck("kpi = conteo real de estados",
   (k["cubiertos"], k["parciales"], k["no_cubiertos"]) ==
   (est.count("CUBIERTO"), est.count("PARCIAL"), est.count("NO CUBIERTO")), str(k))
ck("numeración 1..8", sorted(e["n"] for e in E) == list(range(1, 9)))
ck("estados válidos", set(est) <= {"CUBIERTO", "PARCIAL", "NO CUBIERTO"})

# --- el punto del turno: Saturn 2e cubre SOLO CPF ---
m = {s["sscc"]: s["saturn"] for s in S}
ck("CPF = SÍ", m.get("CPF") == "SÍ", str(m.get("CPF")))
ck("CSF / CT / CTF = NO", all(m.get(x) == "NO" for x in ("CSF", "CT", "CTF")), str(m))
ck("1 solo de 4 servicios en Saturn 2e", sum(v == "SÍ" for v in m.values()) == 1)
ck("nota de CSF cita DE06777-26",
   "DE06777-26" in next(s for s in S if s["sscc"] == "CSF")["nota"])
e2 = next(e for e in E if e["n"] == 2)
e4 = next(e for e in E if e["n"] == 4)
ck("E2 advierte 'solo CPF usa __sat2e__'", "solo CPF usa la carpeta __sat2e__" in e2["falta"])
ck("E2 diferencia CSF / CT / CTF", all(x in e2["somos"] for x in ("CSF:", "CT:", "CTF:")))
ck("E2 conserva el formato CPF (t,f,p,po @1s)", "t,f,p,po" in e2["somos"] and "1 s" in e2["somos"])
ck("E4 separa el formato de entrega por servicio",
   "solo CPF produce" in e4["somos"] and "telemetría AGC" in e4["somos"])

# --- no regresión: datos leídos de los planos ---
ck("trafo T27 176,25 MVA · 220/23 kV · YNd11",
   all(x in A["trafo_principal"] for x in ("176,25", "220", "YNd11")))
ck("TC de medición CL:0.2 1600/1A",
   "CL:0.2" in A["tc_medicion"] and "1600/1A" in A["tc_medicion"])
ck("PPC declarado EXISTE con fuente doc 344920", "EXISTE" in A["ppc"] and "344920" in A["ppc"])
ck("PPC cita muestreo 1 s", "1 segundo" in A["ppc"])
ck("medidor descrito como MFM", "MFM" in A["marca_medidor"])
ck("E1 declara los planos leídos", "leídos" in next(e for e in E if e["n"] == 1)["somos"].lower())

# --- expediente técnico inyectado (§5.2 del handoff) ---
ck("tabla #docs presente y renderizada",
   'id="docs"' in h and "DATA.docs.map" in h)
ck("8 documentos del expediente", len(D.get("docs", [])) == 8, str(len(D.get("docs", []))))
ck("docs traen doc_id, tipo y uso no vacíos",
   all(isinstance(d.get("doc_id"), int) and d.get("tipo") and d.get("usado") for d in D["docs"]))
ck("el estudio P-Q (262443) declara el banco de 13 Mvar",
   "13 Mvar" in next(d for d in D["docs"] if d["doc_id"] == 262443)["usado"])

# --- integridad del HTML ---
ck("tabla #saturn presente", 'id="saturn"' in h)
ck("bloque #tecnicos presente", 'id="tecnicos"' in h)
ck("sin __DATA__ sin reemplazar", "__DATA__" not in h)
ck("sin rojo prohibido", not re.findall(r"#(dc2626|ef4444|d32f2f)", h, re.I))
ck("tildes correctas", all(w in h for w in ("Diagnóstico", "Medición", "tensión", "telemetría", "protección")))

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
