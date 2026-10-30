#!/usr/bin/env python3
"""Arquitectura del servicio SSCC de CONECTA — SVG.

No es la arquitectura de los equipos del cliente (esa es `licitacion_svg.py`):
es la de CONECTA como empresa que atiende SSCC. Cinco capas:

   1  CONOCIMIENTO   el corpus, la academia, el padrón de dolor
   2  DIAGNÓSTICO    cómo se detecta qué pieza necesita cada cliente
   3  CATÁLOGO       las 16 piezas y los 6 sets (el LEGO)
   4  EJECUCIÓN      quién hace qué, con qué equipo y con qué contrato
   5  RESULTADO      el cliente cobra el servicio

Con lazos de retroalimentación: cada cliente nuevo vuelve al padrón, y cada
pieza que falla en terreno vuelve a la academia.

Se genera por código para verificar geometría, cruces y solapamientos.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out as out_path

W, H = 2000, 1480
M = 40

AZUL = "#1F3864"
AZUL_T = "#2E5C9A"
CELESTE = "#3FA9BE"
GRIS = "#64748B"
GRIS_CLARO = "#8A98AC"
ORO = "#B8860B"
VERDE = "#2F7D5B"
VIOLETA = "#6B4C9A"

# (id, x, y, w, h, titulo, subtitulo, color)
CAPAS = [
    ("c1", 40, 96, 1920, 190, "1 · CONOCIMIENTO",
     "Lo que CONECTA sabe y el cliente no: el corpus, el padrón y la academia", CELESTE,
     "2.619 cartas SSCC · 206 empresas · 48 unidades No Verificable medidas"),
    ("c2", 40, 330, 1920, 170, "2 · DIAGNÓSTICO",
     "De qué pieza necesita este cliente, medido y no supuesto", AZUL_T,
     "Se entra por el dolor, no por el catálogo"),
    ("c3", 40, 544, 1920, 260, "3 · CATÁLOGO LEGO",
     "16 piezas contratables, 6 sets, cada una con qué cierra y qué falla", VIOLETA,
     "El cliente arma su alcance; ninguna pieza se vende suelta sin diagnóstico"),
    ("c4", 40, 848, 1920, 180, "4 · EJECUCIÓN",
     "Ingeniería, equipos, protocolo y expediente, con responsable por pieza", VERDE,
     "Lo que se entrega y quién responde"),
    ("c5", 40, 1072, 1920, 130, "5 · RESULTADO",
     "El cliente pasa de «No Verificable» a evaluable y cobra el servicio", ORO,
     "De costo regulatorio a ingreso"),
]

# (id, capa, x, y, w, h, tag, titulo, sub, tipo)
CAJAS = [
    # capa 1
    ("corpus", "c1", 70, 160, 420, 100, "CORPUS",
     "Cartas del Coordinador", "13.915 totales · 2.619 SSCC"),
    ("padron", "c1", 520, 160, 420, 100, "PADRÓN DE DOLOR",
     "238 empresas clasificadas", "132 con incumplimiento · 131 PMU"),
    ("balance", "c1", 970, 160, 420, 100, "BALANCE SSCC",
     "Desempeño hora por hora", "20 unidades 720 h sin verificar"),
    ("academia", "c1", 1420, 160, 510, 100, "ACADEMIA",
     "Contenido educativo por pieza", "Qué exige · qué cierra · qué falla"),

    # capa 2
    ("dolor", "c2", 70, 386, 420, 96, "ENTRADA",
     "El cliente llega con un dolor", "Informe observado o servicio en 0"),
    ("cruce", "c2", 520, 386, 420, 96, "CRUCE",
     "Dolor → pieza", "Qué pieza cierra este dolor"),
    ("alcance", "c2", 970, 386, 420, 96, "ALCANCE",
     "Piezas mínimas + dependencias", "Qué bloquea qué"),
    ("set", "c2", 1420, 386, 510, 96, "SET PROPUESTO",
     "La combinación que se cotiza", "Comparte diagnóstico y ventana"),

    # capa 3
    ("fam1", "c3", 70, 606, 450, 92, "F1",
     "Instrumentación y dato", "P01 a P04"),
    ("fam2", "c3", 550, 606, 450, 92, "F2",
     "Servicios de frecuencia", "P05 a P08"),
    ("fam3", "c3", 1030, 606, 450, 92, "F3",
     "Control de tensión", "P09 a P11"),
    ("fam4", "c3", 1510, 606, 420, 92, "F4",
     "Normativa y modelos", "P12 a P14"),
    ("fam5", "c3", 310, 720, 450, 70, "F5",
     "Integración y comunicaciones", "P15 y P16"),
    ("setlgo", "c3", 1030, 720, 900, 70, "SETS",
     "S1 Arranque · S2 Desbloqueo · S3 Frecuencia · S4 Tensión · S5 Expediente · S6 Completo",
     "El cliente arma su alcance"),

    # capa 4
    ("ing", "c4", 70, 902, 450, 96, "INGENIERÍA",
     "Protocolos y expediente", "Servicio de CONECTA"),
    ("eq", "c4", 550, 902, 450, 96, "EQUIPOS",
     "Medición, RTU, GPS", "SATEC · NovaTech · PDC abierto"),
    ("prueba", "c4", 1030, 902, 450, 96, "ENSAYOS",
     "Ejecución en terreno", "Con ventana y criterio de aborto"),
    ("exp", "c4", 1510, 902, 420, 96, "EXPEDIENTE",
     "Respuesta al Coordinador", "Dos ciclos incluidos"),

    # capa 5
    ("res1", "c5", 70, 1126, 450, 76, "HABILITADO",
     "El servicio se cobra", "Deja de ser No Verificable"),
    ("res2", "c5", 550, 1126, 450, 76, "EVALUABLE",
     "El Coordinador puede medir", "El ingreso no es condicional"),
    ("res3", "c5", 1030, 1126, 450, 76, "TRAZABLE",
     "Archivos y registros", "Repetible si cambia el sistema"),
    ("res4", "c5", 1510, 1126, 420, 76, "REUTILIZABLE",
     "La pieza sirve al próximo", "Vuelve al corpus"),
]

# Enlaces por caja (desde, hasta, etiqueta, tipo) — el ruteo los resuelve
ENLACES = [
    # capa 1
    ("corpus", "padron", "se clasifica", "dato"),
    ("balance", "padron", "se cruza", "dato"),
    ("padron", "academia", "se documenta", "dato"),
    ("corpus", "academia", "se cita", "dato"),
    # 1 -> 2
    ("academia", "dolor", "prepara", "dato"),
    ("dolor", "cruce", "", "dato"),
    ("cruce", "alcance", "", "dato"),
    ("alcance", "set", "", "dato"),
    # 2 -> 3
    ("set", "fam4", "baja a piezas", "dato"),
    ("alcance", "fam1", "", "dato"),
    # 3 -> 4
    ("fam2", "eq", "se ejecuta", "dato"),
    ("fam1", "ing", "", "dato"),
    ("fam3", "prueba", "", "dato"),
    ("fam4", "exp", "", "dato"),
    # 4 -> 5
    ("ing", "res1", "", "dato"),
    ("eq", "res2", "", "dato"),
    ("prueba", "res3", "", "dato"),
    ("exp", "res4", "", "dato"),
]

COLOR = {"dato": AZUL_T, "tiempo": CELESTE, "retro": ORO}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def centro(cid):
    for c in CAJAS:
        if c[0] == cid:
            return c[2] + c[4] / 2, c[3] + c[5] / 2
    raise KeyError(cid)


def caja(cid):
    for c in CAJAS:
        if c[0] == cid:
            return {"x": c[2], "y": c[3], "w": c[4], "h": c[5]}
    raise KeyError(cid)


def ruta(a, b):
    """Ruta ortogonal de A a B: recta si estan alineadas, si no en Z."""
    A, B = caja(a), caja(b)
    ax, ay = A["x"] + A["w"] / 2, A["y"] + A["h"] / 2
    bx, by = B["x"] + B["w"] / 2, B["y"] + B["h"] / 2
    if abs(ax - bx) < 1:
        return [(ax, A["y"] + A["h"]), (bx, B["y"])] if by > ay else \
               [(ax, A["y"]), (bx, B["y"] + B["h"])]
    if abs(ay - by) < 1:
        return [(A["x"] + A["w"], ay), (bx, by)] if bx > ax else \
               [(A["x"], ay), (bx, by)]
    ym = (A["y"] + A["h"] + B["y"]) / 2 if by > ay else (B["y"] + B["h"] + A["y"]) / 2
    return [(ax, A["y"] + A["h"] if by > ay else A["y"]), (ax, ym), (bx, ym),
            (bx, B["y"] if by > ay else B["y"] + B["h"])]


def mid(pts):
    largo = sum(abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1])
                for i in range(len(pts)-1))
    ac, m = 0.0, largo/2
    for i in range(len(pts)-1):
        seg = abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1])
        if ac + seg >= m:
            f = (m-ac)/seg if seg else 0
            return (pts[i][0]+(pts[i+1][0]-pts[i][0])*f, pts[i][1]+(pts[i+1][1]-pts[i][1])*f)
        ac += seg
    return pts[0]


def svg():
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>']

    p.append(f'<text x="{M}" y="44" font-size="25" font-weight="bold" fill="{AZUL}">'
             f'Arquitectura del servicio SSCC</text>')
    p.append(f'<text x="{M}" y="72" font-size="14" fill="{GRIS}">'
             f'De un dolor medido a una pieza contratable: conocimiento, diagnóstico, '
             f'catálogo LEGO, ejecución y resultado</text>')
    p.append(f'<text x="{W-M}" y="44" font-size="12" text-anchor="end" fill="{GRIS}">'
             f'CONECTA · arquitectura de servicio · Rev A</text>')

    for (cid, x, y, w, h, tit, sub, col, det) in CAPAS:
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FAFBFD" '
                 f'stroke="#C7D4E6" stroke-width="1.4"/>')
        p.append(f'<rect x="{x}" y="{y}" width="8" height="{h}" rx="4" fill="{col}"/>')
        p.append(f'<text x="{x+22}" y="{y+28}" font-size="15" font-weight="bold" '
                 f'fill="{col}">{esc(tit)}</text>')
        p.append(f'<text x="{x+22}" y="{y+48}" font-size="11.5" fill="{GRIS}">{esc(sub)}</text>')
        p.append(f'<text x="{x+w-16}" y="{y+28}" font-size="11" text-anchor="end" '
                 f'fill="{GRIS}" font-style="italic">{esc(det)}</text>')

    for (a, b, lab, tipo) in ENLACES:
        pts = ruta(a, b)
        col = COLOR[tipo]
        d = " ".join(f"{x:.0f},{y:.0f}" for (x, y) in pts)
        p.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="2" '
                 f'marker-end="url(#arr)"/>')
        if lab:
            mx, my = mid(pts)
            wl = len(lab) * 5.6 + 10
            p.append(f'<rect x="{mx-wl/2:.0f}" y="{my-16:.0f}" width="{wl:.0f}" '
                     f'height="13" rx="3" fill="#FFFFFF" opacity="0.95"/>')
            p.append(f'<text x="{mx:.0f}" y="{my-6:.0f}" font-size="9.5" fill="{col}" '
                     f'text-anchor="middle">{esc(lab)}</text>')

    for (cid, capa, x, y, w, h, tag, tit, sub, *rest) in CAJAS:
        tipo = rest[0] if rest else None
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="#FFFFFF" '
                 f'stroke="{AZUL_T}" stroke-width="1.6"/>')
        p.append(f'<text x="{x+12}" y="{y+20}" font-size="10" font-weight="bold" '
                 f'fill="{AZUL}">{esc(tag)}</text>')
        p.append(f'<text x="{x+12}" y="{y+40}" font-size="12.5" fill="#111827">{esc(tit)}</text>')
        p.append(f'<text x="{x+12}" y="{y+58}" font-size="10" fill="{GRIS}">{esc(sub)}</text>')

    # lazo de retroalimentacion: resultado vuelve al conocimiento
    p.append(f'<path d="M 1730,1202 L 1972,1202 L 1972,210 L 1932,210" fill="none" '
             f'stroke="{ORO}" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#arrO)"/>')
    # horizontal, junto al tramo inferior del lazo: rotada no cabe en el alto util
    p.append(f'<text x="1750" y="1222" font-size="10" fill="{ORO}">'
             f'cada cliente y cada pieza vuelven al corpus</text>')

    p.append(f'<defs><marker id="arr" markerWidth="9" markerHeight="7" refX="8" refY="3.5" '
             f'orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{AZUL_T}"/></marker>'
             f'<marker id="arrO" markerWidth="9" markerHeight="7" refX="8" refY="3.5" '
             f'orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{ORO}"/></marker></defs>')

    ly = H - 50
    p.append(f'<text x="{M}" y="{ly}" font-size="11" fill="{GRIS}">'
             f'La academia y el catálogo son dos productos distintos: la academia se vende sola; '
             f'el catálogo se contrata por pieza o por set. Ninguna pieza se cotiza sin diagnóstico.'
             f'</text>')
    p.append("</svg>")
    return "\n".join(p)


dest = out_path("servicio_sscc.svg")
open(dest, "w").write(svg())
print("OK ->", dest)
print(f"{len(CAJAS)} cajas · {len(ENLACES)} enlaces · {len(CAPAS)} capas · {W}x{H}")

# chequeo de topologia
malos = []
for (a, b, _, _) in ENLACES:
    pts = ruta(a, b)
    if not all(abs(pts[i][0]-pts[i+1][0]) < .6 or abs(pts[i][1]-pts[i+1][1]) < .6
               for i in range(len(pts)-1)):
        malos.append(f"{a}->{b}")
print("enlaces no ortogonales:", malos if malos else "ninguno")
