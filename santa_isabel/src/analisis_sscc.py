#!/usr/bin/env python3
"""Mapa de los Servicios Complementarios en las cartas del Coordinador.

Una carta puede tocar VARIOS servicios a la vez, así que NO se clasifica de forma
excluyente: se cuenta cuántas cartas nombran cada servicio y cuántas empresas lo
tocan. Un conteo excluyente esconde el dato: si casi todas dicen "verificación",
un bloque de 2.000 cartas no te dice qué servicio tiene el problema.

Salida: data/sscc_conceptos.json — base de la academia y del catálogo LEGO.
Uso: python analisis_sscc.py
"""
import collections
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

FUENTE = os.path.expanduser(
    "~/CONECTA_Proyecto/CONECTA_Conocimiento/cartas_cen_full_20261029.json")

# (clave, nombre, patrón) — NO excluyentes: se evalúan todos sobre cada carta.
SERVICIOS = [
    ("cpf", "Control Primario de Frecuencia (CPF)", r"control primario|\bCPF\b"),
    ("csf", "Control Secundario de Frecuencia (CSF/AGC)",
     r"control secundario|\bCSF\b|\bAGC\b"),
    ("ctf", "Control Terciario de Frecuencia (CTF)", r"control terciario|\bCTF\b"),
    ("tension", "Control de Tensión y potencia reactiva",
     r"control de tensi[oó]n|potencia reactiva|\bQnight\b|\breactiva\b"),
    ("art38", "Artículo 3-8 NTSyCS", r"art[ií]culo\s*3\s*-?\s*8|art\.\s*3-8|\b3-8\b"),
    ("ibr", "Anexo Técnico IBR / art. 7-5", r"\bIBR\b|anexo t[eé]cnico|art\.?\s*7-5|\b7-5\b"),
    ("scr", "SCR / X_R y estabilidad", r"\bSCR\b|\bX[_/ ]?R\b"),
    ("pmu", "PMU y medición fasorial", r"\bPMU\b|fasorial|sincrofasor"),
    ("edag", "EDAG / ROCOF / deslastre",
     r"\bEDAG\b|\bROCOF\b|deslastre"),
    ("modelos", "Modelos de simulación (RMS/EMT)", r"\bmodelo|\bRMS\b|\bEMT\b"),
    ("medicion", "Medición y puntos de medida",
     r"medidor|punto de medida|transformador de medida"),
    ("comunicaciones", "Comunicaciones y enlaces (SITR/SLRP)",
     r"comunicaci|\bSITR\b|\bSLRP\b|enlace|telemedida"),
]

# Marcadores de PROCESO (transversales, no son un servicio)
PROCESO = [
    ("verificacion", "Proceso de verificación", r"verificaci"),
    ("desempeno", "Desempeño e indicadores", r"desempe[nñ]o|indicador"),
    ("atraso", "Atraso y reprogramación", r"atraso|reprograma|pr[oó]rroga|\bextempor"),
    ("anexos", "Anexos e Informe SSCC", r"anexo|informe sscc"),
    ("limitacion", "Informes de Limitación (IL)", r"informe de limitaci|limitaci[oó]n de"),
    ("economia", "Transferencias y remuneraciones",
     r"transferencia econ|remuneraci|pago|ingreso tarifario|licitaci"),
    # --- el ciclo de vida del tramite: es el 60% de las cartas y es lo que se
    # ensena. Sin estas fases, la academia no explica como se hace de verdad.
    ("protocolos", "Protocolos de verificación: envío y aprobación",
     r"protocolo"),
    ("informes_pruebas", "Informes de verificación y de pruebas",
     r"informe de verificaci|informes? de pruebas|informe t[eé]cnico"),
    ("resultado", "Resultado del proceso: aprobado u observado",
     r"resultado del proceso|aprueba|observaciones a|rechaza"),
    ("incumplimiento", "Incumplimiento, multas y sanciones",
     r"incumplimiento|multa|sancio|no verificable"),
    ("subastas", "Subastas y plataformas SSCC",
     r"subasta|plataforma|usuario nuevo"),
    ("actualizacion_estado", "Actualización de estado y antecedentes",
     r"actualiza|estado del proceso|antecedentes|solicita informaci"),
]

RX_SERV = [(k, n, re.compile(p, re.I)) for (k, n, p) in SERVICIOS]
RX_PROC = [(k, n, re.compile(p, re.I)) for (k, n, p) in PROCESO]


def a_fecha(s):
    s = (s or "").strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def main():
    cartas = json.load(open(FUENTE))
    sscc = [c for c in cartas if "Servicios Complementarios" in (c.get("materia_macro") or "")]

    def bloque(definiciones, rxs):
        salida = []
        for clave, nombre, rx in rxs:
            hit = [c for c in sscc
                   if rx.search(f"{c.get('materia_micro') or ''} {c.get('referencia') or ''}")]
            anios = collections.Counter()
            for c in hit:
                f = a_fecha(c.get("fecha"))
                if f:
                    anios[str(f.year)] += 1
            salida.append({
                "clave": clave,
                "nombre": nombre,
                "cartas": len(hit),
                "empresas": len({c.get("empresa") for c in hit}),
                "por_anio": dict(sorted(anios.items())),
                "muestra": [{"correlativo": c.get("correlativo"), "fecha": c.get("fecha"),
                             "empresa": c.get("empresa"),
                             "materia": (c.get("materia_micro") or "")[:170]}
                            for c in hit[:8]],
            })
        return sorted(salida, key=lambda x: -x["cartas"])

    servicios = bloque(SERVICIOS, RX_SERV)
    procesos = bloque(PROCESO, RX_PROC)

    # cartas que no nombran NINGÚN servicio técnico: hay que mirarlas, no esconderlas
    sin_servicio = [c for c in sscc
                    if not any(rx.search(f"{c.get('materia_micro') or ''} "
                                         f"{c.get('referencia') or ''}") for (_, _, rx) in RX_SERV)]

    salida = {
        "fuente": os.path.basename(FUENTE),
        "universo_total": len(cartas),
        "universo_sscc": len(sscc),
        "empresas": len({c.get("empresa") for c in sscc}),
        "criterio": "una carta puede tocar varios servicios; los conteos no suman el total",
        "servicios": servicios,
        "procesos": procesos,
        "cartas_sin_servicio_tecnico": len(sin_servicio),
        "muestra_sin_servicio": [
            {"correlativo": c.get("correlativo"), "empresa": c.get("empresa"),
             "materia": (c.get("materia_micro") or "")[:150]} for c in sin_servicio[:12]],
    }

    out = data_path("sscc_conceptos.json")
    json.dump(salida, open(out, "w"), ensure_ascii=False, indent=1)

    print("OK ->", out)
    print(f"universo {len(cartas)} · SSCC {len(sscc)} · empresas {salida['empresas']}")
    print(f"cartas sin servicio técnico nombrado: {len(sin_servicio)} "
          f"({100*len(sin_servicio)/len(sscc):.1f} %)")
    print("\n=== SERVICIOS (no excluyente)")
    for s in servicios:
        print(f"  {s['cartas']:5} cartas  {s['empresas']:4} emp  {s['nombre']}")
    print("\n=== PROCESO (transversal)")
    for s in procesos:
        print(f"  {s['cartas']:5} cartas  {s['empresas']:4} emp  {s['nombre']}")


if __name__ == "__main__":
    main()
