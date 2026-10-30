#!/usr/bin/env python3
"""Diagrama de los tres frentes de ContourGlobal — SVG por código.

La figura tiene que dejar ver, en un golpe de vista, la distinción que sostiene
toda la propuesta: **arriba lo que ya está instalado y no se vende, abajo la
última milla que falta**. Los equipos existentes se dibujan distinto (gris,
sin borde de color) de lo que CONECTA implementa.

Se genera por código para verificar los recuadros por aritmética (verify/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out as out_path

W, H = 1860, 1120
M = 40

AZUL = "#1F3864"
AZUL_T = "#2E5C9A"
CELESTE = "#3FA9BE"
GRIS = "#64748B"
GRIS_CLARO = "#8A98AC"
CAJA = "#F4F7FB"
BORDE = "#C7D4E6"
ORO = "#B8860B"
VERDE = "#2F7D5B"

CAPAS = [
    ("ya", 40, 108, 1780, 200, "YA ESTÁ INSTALADO — no se vende",
     "Inventariado de los planos y de las cartas. Se reutiliza.", GRIS_CLARO,
     "Es donde está la mayor parte de la inversión del cliente"),
    ("falta", 40, 340, 1780, 220, "LO QUE FALTA — la última milla",
     "Transporte, sincronismo y concentración, más el trabajo de CONECTA", CELESTE,
     "Cerrar esto es lo que convierte un equipo instalado en un dato en el Coordinador"),
    ("res", 40, 592, 1780, 472, "RESULTADO — SSCC que se cobran sin condición",
     "De «No Verificable» a evaluable", ORO,
     "Cada frente cerrado con su evidencia"),
]

CAJAS = [
    # capa "ya"
    ("pmu", "ya", 80, 172, 400, 118, "PMU existente", "4 puntos de monitoreo",
     "En terreno desde mar-2026 (DE02883-26)"),
    ("fac", "ya", 510, 172, 500, 118, "Medición de facturación",
     "ION 8650 · SEL 735 · SICAM P855", "SICAM 7KG95D1: interno, sin envío al CEN"),
    ("enor", "ya", 1040, 172, 360, 118, "Centro de Control", "ENORCHILE S.A.",
     "El otro extremo del enlace"),
    ("ppc", "ya", 1430, 172, 350, 118, "PPC y RTU/SCADA", "Declarados en Víctor Jara",
     "No se reemplazan"),
    # capa "falta"
    ("orion", "falta", 80, 400, 470, 130, "RTU-PDC-01A/B", "NovaTech Orion LX+ · redundante",
     "Pasarela al PDC · DNP3 / IEC 104"),
    ("kronos", "falta", 580, 400, 440, 130, "GPS-01/02", "NovaTech Kronos 3R · 60 ns",
     "PTP IEEE 1588 + IRIG-B"),
    ("pdc", "falta", 1050, 400, 400, 130, "PDC-01", "Concentrador C37.118.2",
     "Abierto: el cliente puede cambiarlo"),
    ("ver", "falta", 1480, 400, 300, 130, "VER-01", "CONECTA", "Integración y verificación"),
    # capa "res": los tres frentes a la izquierda, los SSCC a la derecha
    ("f1", "res", 80, 660, 540, 200, "FRENTE 1 · PMU → PDC",
     "Canal operativo y fasores en el Coordinador", "Reprogramado dic-2026 · DE07291-26"),
    ("f2", "res", 660, 660, 540, 200, "FRENTE 2 · Control de Tensión",
     "Informe sin observaciones", "Observaciones 23-sep · DE08679-26"),
    ("f3", "res", 1240, 660, 540, 200, "FRENTE 3 · EDAG / ROCOF",
     "Expediente aceptado", "Reprogramado nov-dic · PDCE Zona Norte"),
    ("scpf", "res", 80, 920, 540, 118, "SSCC-CPF / CTF", "Medible, no «No Verificable»",
     "El Coordinador puede evaluar el desempeño"),
    ("scsf", "res", 660, 920, 540, 118, "SSCC-CSF + AGC", "Sostiene el 99,95 % de disponibilidad",
     "Certificado con vencimiento"),
    ("sct", "res", 1240, 920, 540, 118, "Control de Tensión + EDAG", "Sin observaciones ni plazos vencidos",
     "El frente queda cerrado, no reprogramado"),
]

ENLACES = [
    # de lo instalado a la última milla
    ("pmu", "orion", 280, 290, 280, 400, "C37.118.2", "dato"),
    ("fac", "orion", 700, 290, 470, 400, "protocolo", "dato"),
    ("enor", "pdc", 1180, 290, 1180, 400, "consulta", "consigna"),
    ("ppc", "kronos", 1600, 290, 900, 400, "", "tiempo"),
    ("orion", "kronos", 555, 340, 780, 400, "PTP", "tiempo"),
    ("orion", "pdc", 300, 555, 1150, 555, "DNP3 / IEC 104", "dato"),
    ("pdc", "ver", 1450, 465, 1480, 465, "?" , "dato"),
    # de la última milla a los frentes
    ("orion", "f1", 200, 530, 200, 660, "cierra", "dato"),
    ("ver", "f2", 1560, 530, 900, 660, "rehace", "dato"),
    ("ver", "f3", 1640, 530, 1560, 660, "verifica", "dato"),
    # de los frentes a los servicios
    ("f1", "scpf", 280, 860, 280, 920, "", "dato"),
    ("f2", "sct", 900, 860, 1450, 920, "", "dato"),
    ("f3", "sct", 1400, 860, 1560, 920, "", "dato"),
]

COLOR_TIPO = {"dato": AZUL_T, "tiempo": CELESTE, "consigna": ORO, "verde": VERDE}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg():
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>']

    p.append(f'<text x="{M}" y="44" font-size="25" font-weight="bold" fill="{AZUL}">'
             f'Tres frentes, una causa: la última milla</text>')
    p.append(f'<text x="{M}" y="72" font-size="14" fill="{GRIS}">'
             f'ContourGlobal Chile · Quillagua I y II · Víctor Jara — lo que falta no es equipo</text>')
    p.append(f'<text x="{W-M}" y="44" font-size="13" text-anchor="end" fill="{GRIS}">'
             f'CT-CG-SSCC-LIC-001 · Rev A</text>')

    for (cid, x, y, w, h, tit, sub, col, det) in CAPAS:
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{CAJA}" '
                 f'stroke="{BORDE}" stroke-width="1.5"/>')
        p.append(f'<rect x="{x}" y="{y}" width="8" height="{h}" rx="4" fill="{col}"/>')
        p.append(f'<text x="{x+22}" y="{y+26}" font-size="16" font-weight="bold" fill="{col}">'
                 f'{esc(tit)}</text>')
        p.append(f'<text x="{x+22}" y="{y+46}" font-size="12" fill="{GRIS}">{esc(sub)}</text>')
        p.append(f'<text x="{x+w-18}" y="{y+26}" font-size="12" text-anchor="end" fill="{GRIS}" '
                 f'font-style="italic">{esc(det)}</text>')

    for (a, b, x1, y1, x2, y2, lab, tipo) in ENLACES:
        col = COLOR_TIPO.get(tipo, AZUL_T)
        dash = ' stroke-dasharray="6 4"' if tipo == "consigna" else ""
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" '
                 f'stroke-width="2"{dash} marker-end="url(#f)"/>')
        if lab:
            mx, my = x1 + (x2 - x1) * 0.5, y1 + (y2 - y1) * 0.5
            p.append(f'<text x="{mx+6}" y="{my-6}" font-size="11" fill="{col}">{esc(lab)}</text>')

    for (cid, capa, x, y, w, h, tag, l1, l2) in CAJAS:
        existe = capa == "ya"
        borde = GRIS_CLARO if existe else AZUL_T
        fondo = "#FBFCFE" if existe else "#FFFFFF"
        guion = ' stroke-dasharray="5 4"' if existe else ""
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fondo}" '
                 f'stroke="{borde}" stroke-width="1.8"{guion}/>')
        p.append(f'<text x="{x+16}" y="{y+26}" font-size="12" font-weight="bold" '
                 f'fill="{"#6B7280" if existe else AZUL}">{esc(tag)}</text>')
        p.append(f'<text x="{x+16}" y="{y+50}" font-size="13.5" fill="#111827">{esc(l1)}</text>')
        p.append(f'<text x="{x+16}" y="{y+72}" font-size="11.5" fill="{GRIS}">{esc(l2)}</text>')

    p.append(f'<defs><marker id="f" markerWidth="10" markerHeight="8" refX="9" refY="4" '
             f'orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="{AZUL_T}"/></marker></defs>')

    ly = H - 30
    p.append(f'<text x="{M}" y="{ly}" font-size="11" fill="{GRIS}">'
             f'Gris punteado = ya instalado en terreno, no se cotiza. Azul = lo que se implementa. '
             f'El PDC no es de SATEC.</text>')
    p.append("</svg>")
    return "\n".join(p)


dest = out_path("licitacion_arquitectura.svg")
open(dest, "w").write(svg())
print("OK ->", dest)
print(f"{len(CAJAS)} cajas · {len(ENLACES)} enlaces · {len(CAPAS)} capas · {W}x{H}")
