#!/usr/bin/env python3
"""Extrae de los BOMs reales de CONECTA el desglose de HH por fase y por tarea
(hoja 'Calculo HH'). Deterministico: lee celdas, no interpreta con LLM.

Filtra por nombre de OT/codigo, para no abrir los ~80 BOMs en cada corrida.
Uso:  python extraer_hh_fases.py                 # todas las OTs PMU/EDAG
      python extraer_hh_fases.py 5217 5223 5209  # solo las que matcheen
Salida: hh_fases_medido.json
"""
import glob, json, os, re, sys, warnings

import openpyxl

warnings.filterwarnings("ignore")

from paths import OPERACIONES as BASE, data as data_path
OUT = data_path("hh_fases_crudo.json")

# Las fases son exactamente estas 10 en la plantilla CONECTA (verificadas en Punta Colorada).
FASES = {"PLANIFICACIÓN", "LEVANTAMIENTO", "INGENIERÍA BÁSICA", "INGENIERÍA DE DETALLE",
         "IMPLEMENTACIÓN", "PRUEBAS FAT", "MONTAJE", "PRUEBAS", "CAPACITACIÓN", "CIERRE TÉCNICO"}


def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().upper())


def buscar_boms(filtro):
    out = []
    for y in ("5000_2025/2025", "5000_2026/2026"):
        base = os.path.join(BASE, y)
        if not os.path.isdir(base):
            continue
        for ot in sorted(os.listdir(base)):
            if filtro and not any(f in ot for f in filtro):
                continue
            p = os.path.join(base, ot, "3 Calculo de Oferta")
            if not os.path.isdir(p):
                continue
            for f in sorted(glob.glob(p + "/*.xlsm")):
                if not os.path.basename(f).startswith("~$"):
                    out.append((ot, f))
    return out


def leer_fases(ruta):
    wb = openpyxl.load_workbook(ruta, data_only=True, read_only=True)
    if "Calculo HH" not in wb.sheetnames:
        wb.close()
        return None
    filas = list(wb["Calculo HH"].iter_rows(values_only=True))
    wb.close()

    fases, actual = {}, None
    for r in filas:
        # columnas: 1 = nombre tarea/fase, 44 = dias, 45 = estdia?, 46 = Total HH por actividad
        nombre = r[1] if len(r) > 1 else None
        if nombre in (None, ""):
            continue
        nom = norm(nombre)
        if nom.startswith(("TOTAL", "NOMBRE DE LA TAREA", "HH ", "AP ", "AP")):
            actual = None
            continue
        if nom in FASES:
            actual = nom
            fases.setdefault(actual, [])
            continue
        if actual:
            hh = r[46] if len(r) > 46 else None
            if isinstance(hh, (int, float)) and 0 < hh < 5000:
                fases[actual].append((str(nombre).strip(), round(float(hh), 2)))
    return fases or None


def main():
    filtro = sys.argv[1:]
    casos = []
    for ot, f in buscar_boms(filtro):
        try:
            fases = leer_fases(f)
        except Exception as e:
            print("  ERR", os.path.basename(f), e, file=sys.stderr)
            continue
        if not fases:
            continue
        tot = round(sum(h for fs in fases.values() for _, h in fs), 2)
        casos.append({"ot": ot, "archivo": os.path.basename(f),
                      "hh_total": tot, "fases": fases})
        print(f"  {tot:8.1f} h  {ot[:56]}  ::  {os.path.basename(f)[:44]}")

    json.dump(casos, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("\nOK ->", OUT, "| casos con Calculo HH:", len(casos))


if __name__ == "__main__":
    main()
