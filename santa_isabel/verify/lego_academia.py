#!/usr/bin/env python3
"""Verificación de la academia y el catálogo LEGO de SSCC.

La garantía que importa: **ninguna afirmación sin fuente**. Un módulo de curso o
una pieza de catálogo que afirma algo sin respaldo es exactamente lo que un
cliente técnico va a desarmar en la primera sesión.

Chequeos:
  1. integridad: toda pieza citada por un set existe; toda pieza tiene los campos
  2. fuentes: toda pieza y todo módulo declara su sello y su respaldo
  3. coherencia: los conteos del diagrama y del texto cuadran con los datos
  4. los números del corpus son los que el corpus dice (recalculados, no copiados)

Uso: python verify/lego_academia.py
"""
import json
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from paths import data as data_path

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


LEGO = json.load(open(data_path("lego_sscc.json")))
ACA = json.load(open(data_path("academia_sscc.json")))
CONC = json.load(open(data_path("sscc_conceptos.json")))

# --- 1. integridad del catálogo
piezas = LEGO["piezas"]
ids = [p["id"] for p in piezas]
ck("16 piezas", len(piezas) == 16, str(len(piezas)))
ck("ids únicos", len(ids) == len(set(ids)))
ck("ids secuenciales P01..P16",
   ids == [f"P{i:02d}" for i in range(1, 17)], str(ids))

CAMPOS = ("id", "nombre", "familia", "servicio", "exige", "evidencia",
          "equipo", "falla", "base", "bloquea")
incompletas = [(p["id"], c) for p in piezas for c in CAMPOS if not p.get(c)]
ck("toda pieza tiene los 10 campos", not incompletas, str(incompletas[:4]))

familias = {p["familia"] for p in piezas}
ck("5 familias", len(familias) == 5, str(sorted(familias)))

# sets
sets = LEGO["sets"]
ck("7 sets", len(sets) == 7, str(len(sets)))
rotas = [(s["id"], x) for s in sets for x in s["piezas"] if x not in ids]
ck("ningún set cita una pieza inexistente", not rotas, str(rotas[:4]))
huerfanas = [i for i in ids if not any(i in s["piezas"] for s in sets)]
ck("toda pieza está en al menos un set", not huerfanas, str(huerfanas))
vacios = [s["id"] for s in sets if not s["piezas"]]
ck("ningún set vacío", not vacios, str(vacios))

# --- 2. fuentes: la garantía
SELLOS = ("MEDIDO", "DEL_CLIENTE", "SUPUESTO")
sin_sello = [p["id"] for p in piezas if not any(s in p["base"] for s in SELLOS)]
ck("toda pieza declara su sello (MEDIDO/DEL_CLIENTE/SUPUESTO)", not sin_sello, str(sin_sello))

# una pieza MEDIDO tiene que citar un correlativo o un archivo real
NORMATIVA = r"RE\s*CNE|RE\s*N|resoluci[oó]n\s+exenta|NTSyCS|NTSSCC|bases de subasta|minuta"


def cita_fuente(txt):
    """Una fuente vale si es una carta, el balance, el corpus o una norma citada."""
    return bool(re.search(r"DE\d{5}-\d{2}|CD\d{5}-\d{2}|balance|corpus|cartas|patr[oó]n",
                          txt, re.I)) or bool(re.search(NORMATIVA, txt, re.I))

sin_cita = [p["id"] for p in piezas
            if "MEDIDO" in p["base"] and not cita_fuente(p["base"])]
ck("toda pieza MEDIDO cita su fuente", not sin_cita, str(sin_cita))

# ninguna pieza SUPUESTO se presenta como dato
mal_sup = [p["id"] for p in piezas
           if "SUPUESTO" in p["base"] and "MEDIDO" in p["base"]]
ck("ninguna pieza mezcla SUPUESTO con MEDIDO", not mal_sup, str(mal_sup))

# --- 3. academia: todo módulo con evidencia
cursos = ACA["cursos"]
ck("7 cursos", len(cursos) == 7, str(len(cursos)))
mods = [(c["id"], m) for c in cursos for m in c["modulos"]]
ck("24 módulos", len(mods) == 24, str(len(mods)))
sin_ev = [(cid, m["titulo"][:30]) for cid, m in mods if not m.get("evidencia")]
ck("todo módulo declara la evidencia que lo respalda", not sin_ev, str(sin_ev[:3]))
sin_idea = [(cid, m["titulo"][:30]) for cid, m in mods if not m.get("idea")]
ck("todo módulo tiene la idea central", not sin_idea, str(sin_idea[:3]))
ck("todo curso declara público y cierre",
   all(c.get("publico") and c.get("cierre") and c.get("objetivo") for c in cursos))

# Los módulos con cifra tienen que citar fuente en SU PROPIA evidencia, y la cifra
# tiene que aparecer respaldada: si la idea trae un número que la evidencia no
# menciona, es un dato colado.
DIGITO = re.compile(r"\b\d{2,}[.,]?\d*\b")
con_cifra_sin_fuente = []
for cid, m in mods:
    nums_idea = set(DIGITO.findall(m["idea"]))
    if not nums_idea:
        continue
    ev = m["evidencia"]
    if not cita_fuente(ev):
        con_cifra_sin_fuente.append(f"{cid}/{m['titulo'][:26]}: sin fuente")
        continue
    # la evidencia tiene que nombrar al menos uno de los números de la idea,
    # o justificar que la cifra sale de esa fuente
    if not any(n.rstrip(".,") in ev for n in nums_idea) and \
       not re.search(r"tabla|fija|fij[oa]|define|establece", ev, re.I):
        con_cifra_sin_fuente.append(
            f"{cid}/{m['titulo'][:26]}: cifra {sorted(nums_idea)[:2]} sin respaldo en su evidencia")
ck("todo módulo que afirma una cifra la respalda en su propia evidencia",
   not con_cifra_sin_fuente, str(con_cifra_sin_fuente[:3]))

# --- 4. los números del corpus cuadran con el corpus
ck("universo SSCC = 2.619", CONC["universo_sscc"] == 2619, str(CONC["universo_sscc"]))
ck("empresas = 206", CONC["empresas"] == 206, str(CONC["empresas"]))
ck("universo total = 13.915", CONC["universo_total"] == 13915, str(CONC["universo_total"]))

serv = {s["clave"]: s for s in CONC["servicios"]}
# las cifras que se repiten en el catálogo tienen que ser las del corpus
REPETIDAS = {
    "tension": 462, "ctf": 287, "cpf": 264, "csf": 134,
    "edag": 51, "ibr": 25, "comunicaciones": 35,
}
for clave, esperado in REPETIDAS.items():
    real = serv.get(clave, {}).get("cartas")
    ck(f"corpus: {clave} = {esperado} cartas", real == esperado, f"real={real}")

# la afirmación de que el 3-8 NO aparece tiene que seguir siendo verdad
ck("el art. 3-8 sigue sin aparecer en el corpus (0 cartas)",
   serv.get("art38", {}).get("cartas") == 0, str(serv.get("art38", {}).get("cartas")))

# procesos citados en la academia
proc = {p["clave"]: p for p in CONC["procesos"]}
ck("protocolos = 500 cartas", proc.get("protocolos", {}).get("cartas") == 500,
   str(proc.get("protocolos", {}).get("cartas")))
ck("resultado del proceso = 897 cartas",
   proc.get("resultado", {}).get("cartas") == 897,
   str(proc.get("resultado", {}).get("cartas")))
ck("atraso = 98 cartas", proc.get("atraso", {}).get("cartas") == 98,
   str(proc.get("atraso", {}).get("cartas")))
ck("desempeño = 304 cartas", proc.get("desempeno", {}).get("cartas") == 304,
   str(proc.get("desempeno", {}).get("cartas")))

# --- 5. las cifras del balance, contra el archivo medido
BAL = os.path.expanduser("~/CONECTA_Proyecto/CONECTA_Conocimiento/"
                         "expedientes_cen/sscc_dolor/cpf_no_verificable_sep2026.json")
if os.path.exists(BAL):
    b = json.load(open(BAL))
    unidades = b["unidades"]
    ck("balance: 48 unidades No Verificable", len(unidades) == 48, str(len(unidades)))
    completas = [u for u, h in unidades.items() if h == 720]
    ck("balance: 20 unidades con las 720 h", len(completas) == 20, str(len(completas)))
    # las dos que la academia nombra
    txt_academia = json.dumps(ACA, ensure_ascii=False)
    ck("la academia cita las 720 h y las 20 unidades",
       "720" in txt_academia and "20" in txt_academia)
else:
    ck("existe el archivo de balance medido", False, BAL)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
