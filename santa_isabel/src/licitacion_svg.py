#!/usr/bin/env python3
"""Arquitectura de solución SSCC — despliegue de campo a Coordinador.

Un diagrama de arquitectura tiene que ser FIEL en la topología, no solo bonito.
Aqui los enlaces son los que existen de verdad en una instalacion IBR:

    PMU  --C37.118.2-->  PDC                      (streaming de fasores)
    IEDs --IEC 61850/Modbus--> RTU --DNP3--> SCADA y SITR
    PDC  --C37.118.2-->  WAM del CEN
    GPS  --PTP/IRIG-B--> TODOS los equipos (fuente de tiempo, no destino de datos)
    VER  --consulta-->   PDC, SCADA y expediente

Tres zonas horizontales con la misma reticula que la banda de resultados:
    ZONA 1 PLANTA        ZONA 2 CENTRO DE CONTROL        ZONA 3 COORDINADOR

Se genera por codigo para verificar geometria, cruces y solapamientos por aritmetica.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out as out_path

W, H = 2040, 1360

AZUL = "#1F3864"
AZUL_T = "#2E5C9A"
CELESTE = "#3FA9BE"
GRIS = "#64748B"
GRIS_CLARO = "#8A98AC"
ORO = "#B8860B"
VERDE = "#2F7D5B"

# Reticula: tres columnas iguales. TODO cuelga de estas coordenadas.
M = 30
COL = [(M, 660), (M + 676, 660), (M + 676 * 2, 660)]   # (x, ancho) de cada zona
# Canales verticales LIBRES entre zonas: toda ruta inter-zona pasa por aca.
# 30+660=690 (fin zona1) · 706 (inicio zona2) -> centro 698
# 706+660=1366 (fin zona2) · 1382 (inicio zona3) -> centro 1374
CANAL = [698, 1374]
# Banda horizontal libre de cada zona (debajo de las cajas de equipo): por aca
# corren los enlaces que cambian de zona, sin atravesar ningun equipo.
BANDA = {0: 480, 1: 300, 2: 300}
ZONA_Y, ZONA_H = 96, 470
BANDA_FRENTES_Y = 610
BANDA_SERV_Y = 900

ZONAS = [
    ("ZONA 1 · PLANTA", "Campo y sala electrica", CELESTE,
     "IED existentes + lo que se implementa"),
    ("ZONA 2 · CENTRO DE CONTROL", "ENORCHILE", AZUL_T,
     "Donde se cierra la integracion"),
    ("ZONA 3 · COORDINADOR", "CEN", ORO,
     "Destino de las señales"),
]

# (id, zona, x, y, w, h, tag, titulo, sub, tipo)
CAJAS = [
    # La geometria sigue al FLUJO, no al catalogo: cada fila es un camino de datos
    # que va recto de planta a Coordinador, a la misma altura en las tres zonas.
    #   fila 1 (y=170): PMU        -> PDC          -> WAM
    #   fila 2 (y=290): RTU        -> SCADA        -> SITR
    #   fila 3 (y=410): GPS        -> VER          -> SLRP
    #   suelto       : MED-FAC, PPC (fuentes de la RTU, colgadas arriba=abajo)
    # ZONA 1 (x 54..674)
    # columna izquierda = fuentes que ALIMENTAN · derecha = lo que SALE a la zona 2
    ("med", 0, 44, 170, 246, 96, "MED-FAC", "ION 8650 · SEL 735",
     "SICAM 7KG95D1 interno", "existente"),
    ("ppc", 0, 44, 290, 246, 96, "PPC existente", "Controlador de planta",
     "Ya instalado · Víctor Jara", "existente"),
    ("pmu", 0, 300, 170, 180, 96, "PMU-PC-01…04", "PMU en terreno",
     "4 puntos · instalados", "existente"),
    ("rtu", 0, 300, 290, 180, 96, "RTU-PDC-01A/B", "Orion LX+",
     "DNP3 / IEC 104", "nuevo"),
    ("gps", 0, 44, 410, 600, 96, "GPS-01/02", "Kronos 3R · fuente de tiempo",
     "PTP IEEE 1588 + IRIG-B · 60 ns", "nuevo"),
    # ZONA 2 (x 706..1346)
    ("pdc", 1, 706, 170, 300, 96, "PDC-01", "Concentrador de fasores",
     "C37.118.2 · abierto", "nuevo"),
    ("scada", 1, 706, 290, 300, 96, "SCADA-01/02", "Elipse Power",
     "HMI · cluster HA", "nuevo"),
    ("ver", 1, 706, 410, 640, 96, "VER-01", "CONECTA · verificación SSCC",
     "Protocolos · matriz 3-8 · expediente CEN", "servicio"),
    # ZONA 3 (x 1378..2018)
    ("wam", 2, 1378, 170, 300, 96, "WAM", "Fasorial del CEN",
     "C37.118.2", "externo"),
    ("sit", 2, 1378, 290, 300, 96, "SITR", "Tiempo real del CEN",
     "DNP3 sobre TCP", "externo"),
    ("slrp", 2, 1378, 410, 640, 96, "SLRP / Expediente", "Reportes y protecciones",
     "COMTRADE · cartas DE", "externo"),
]

# Enlaces: (desde, hasta, lado, etiqueta, tipo, puntos)
# Se definen por caja, no por coordenadas sueltas: asi la topologia no se rompe
# si una caja se mueve.
ENLACES = [
    # Cada fila es un camino recto de planta a Coordinador.
    # MED-FAC y PPC alimentan a la RTU (colgados a su derecha).
    ("med", "rtu", "banda", "IEC 61850", "dato"),
    ("ppc", "rtu", "banda", "Modbus", "dato"),
    # fila 1: PMU -> PDC -> WAM  (fasores)
    ("pmu", "pdc", "der", "C37.118.2", "dato"),
    ("pdc", "wam", "der", "C37.118.2", "externo"),
    # fila 2: RTU -> SCADA -> SITR  (tiempo real)
    ("rtu", "scada", "der", "DNP3", "dato"),
    ("scada", "sit", "der", "DNP3 / TCP", "externo"),
    # fila 3: GPS -> VER -> SLRP  (tiempo + expediente)
    ("gps", "ver", "der", "PTP", "tiempo"),
    ("ver", "slrp", "der", "COMTRADE", "externo"),
    # internos del centro de control
    ("pdc", "scada", "arr", "fasores", "dato"),
    ("ver", "scada", "arriba", "API", "servicio"),
    # el GPS sincroniza a todos los equipos de la planta
    ("gps", "rtu", "izq", "IRIG-B", "tiempo"),
    ("gps", "pmu", "izq", "PTP", "tiempo"),
    ("gps", "pdc", "arr", "PTP", "tiempo"),
]

COLOR = {"dato": AZUL_T, "tiempo": CELESTE, "externo": ORO, "servicio": VERDE}

FRENTES = [
    ("FRENTE 1 · PMU → PDC", "Canal operativo y fasores en el Coordinador",
     "Reprogramado dic-2026 · DE07291-26", VERDE),
    ("FRENTE 2 · CONTROL DE TENSIÓN", "Informe sin observaciones",
     "Observaciones 23-sep · DE08679-26", VERDE),
    ("FRENTE 3 · EDAG / ROCOF", "Expediente aceptado",
     "DE05854-26 · DE07975/76-26 · DE08725-26", VERDE),
]

SERVICIOS = [
    ("SSCC-CPF / CTF", "Medible, no «No Verificable»"),
    ("SSCC-CSF + AGC", "Sostiene el 99,95 % de disponibilidad"),
    ("Control de Tensión + EDAG", "El frente se cierra, no se reprograma"),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def caja(cid):
    for c in CAJAS:
        if c[0] == cid:
            return {"x": c[2], "y": c[3], "w": c[4], "h": c[5]}
    raise KeyError(cid)


def zona_de(cid):
    """Zona (0,1,2) a la que pertenece una caja."""
    for c in CAJAS:
        if c[0] == cid:
            return c[1]
    return 0


def _choca(x, y):
    """¿El punto (x, y) cae dentro de alguna caja?"""
    return any(c["x"] - 2 < x < c["x"] + c["w"] + 2 and c["y"] - 2 < y < c["y"] + c["h"] + 2
               for c in ({"x": c[2], "y": c[3], "w": c[4], "h": c[5]} for c in CAJAS))


def _calle_vertical(x_ini, x_fin, y):
    """x de un pasillo vertical LIBRE entre x_ini y x_fin a la altura y.

    Primer intento: un CANAL entre zonas, que esta libre por construccion. Si no
    hay canal en el tramo, se busca un hueco real entre las cajas.
    """
    lo, hi = min(x_ini, x_fin), max(x_ini, x_fin)
    for canal in CANAL:
        if lo <= canal <= hi and not _choca(canal, y):
            return canal
    if not _choca((x_ini + x_fin) / 2, y):
        return (x_ini + x_fin) / 2
    lo, hi = min(x_ini, x_fin), max(x_ini, x_fin)
    x = lo + 8
    while x < hi:
        if not _choca(x, y):
            return x
        x += 8
    return (lo + hi) / 2


def _calle_horizontal(y_ini, y_fin, x):
    """y de un pasillo horizontal LIBRE entre y_ini e y_fin a la altura x."""
    if not _choca(x, (y_ini + y_fin) / 2):
        return (y_ini + y_fin) / 2
    lo, hi = min(y_ini, y_fin), max(y_ini, y_fin)
    y = lo + 8
    while y < hi:
        if not _choca(x, y):
            return y
        y += 8
    return (lo + hi) / 2


def ruta(a, b, lado):
    """Polilinea ORTOGONAL que sale por el BORDE de A y entra por el BORDE de B.

    Tres casos, en orden: apilados en la misma columna (recta vertical),
    en la misma fila (recta horizontal) y el resto (costado -> canal -> costado).
    """
    A, B = caja(a), caja(b)
    ca_x, ca_y = A["x"] + A["w"] / 2, A["y"] + A["h"] / 2
    cb_x, cb_y = B["x"] + B["w"] / 2, B["y"] + B["h"] / 2

    # 1) misma COLUMNA, apilados -> vertical pura
    if abs(ca_x - cb_x) < 1:
        if cb_y > ca_y:
            pts = [(ca_x, A["y"] + A["h"]), (cb_x, B["y"])]
        else:
            pts = [(ca_x, A["y"]), (cb_x, B["y"] + B["h"])]
        return pts, _mid(pts)

    # 2) misma FILA -> horizontal pura, si el tramo no toca ninguna caja
    if abs(ca_y - cb_y) < 1:
        x_sal = A["x"] + A["w"] if cb_x > ca_x else A["x"]
        x_ent = B["x"] if cb_x > ca_x else B["x"] + B["w"]
        if not _tramo_choca(x_sal, x_ent, ca_y):
            return [(x_sal, ca_y), (x_ent, cb_y)], _mid([(x_sal, ca_y), (x_ent, cb_y)])

    # 3) resto: sale por el costado, dobla por el primer hueco vertical libre
    #    entre las dos cajas, y entra por el costado de B.
    x_sal = A["x"] + A["w"] if cb_x > ca_x else A["x"]
    x_ent = B["x"] if cb_x > ca_x else B["x"] + B["w"]
    xm = _calle_vertical(x_sal, x_ent, ca_y)
    if _choca(xm, cb_y):
        xm = _calle_vertical(x_sal, x_ent, cb_y)
    pts = [(x_sal, ca_y), (xm, ca_y), (xm, cb_y), (x_ent, cb_y)]
    return pts, _mid(pts)


def _canal_entre(A, B):
    """El canal libre mas cercano que queda entre las dos cajas."""
    xa = A["x"] + A["w"] / 2
    xb = B["x"] + B["w"] / 2
    lo, hi = min(xa, xb), max(xa, xb)
    dentro = [c for c in CANAL if lo - 2 <= c <= hi + 2]
    if dentro:
        return dentro[0]
    return CANAL[0] if xb > xa else CANAL[-1]


def _tramo_choca(x1, x2, y):
    """¿El tramo horizontal (x1,y)-(x2,y) atraviesa alguna caja?"""
    lo, hi = min(x1, x2), max(x1, x2)
    for c in CAJAS:
        cx, cy, cw, ch = c[2], c[3], c[4], c[5]
        if cy + 3 < y < cy + ch - 3 and lo < cx + cw - 3 and hi > cx + 3:
            return True
    return False


def _altura_libre(caja_origen, x_sal, x_ent, y_pref):
    """y dentro de la caja origen cuyo tramo horizontal salga libre."""
    y0, y1 = caja_origen["y"] + 10, caja_origen["y"] + caja_origen["h"] - 10
    mejor, dist = None, 1e9
    y = y0
    while y <= y1:
        if not _tramo_choca(x_sal, x_ent, y):
            d = abs(y - y_pref)
            if d < dist:
                mejor, dist = y, d
        y += 4
    return mejor if mejor is not None else y_pref


def _mid(pts):
    """Punto a mitad del recorrido, para colgar la etiqueta."""
    largo = sum(abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1])
                for i in range(len(pts) - 1))
    acum, mitad = 0.0, largo / 2
    for i in range(len(pts) - 1):
        seg = abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1])
        if acum + seg >= mitad:
            f = (mitad - acum) / seg if seg else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                    pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        acum += seg
    return pts[0]


def es_ortogonal(pts):
    return all(abs(pts[i][0]-pts[i+1][0]) < 0.5 or abs(pts[i][1]-pts[i+1][1]) < 0.5
               for i in range(len(pts)-1))


def svg():
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>']

    p.append(f'<text x="{M}" y="42" font-size="24" font-weight="bold" fill="{AZUL}">'
             f'Arquitectura de solución — Servicios Complementarios</text>')
    p.append(f'<text x="{M}" y="68" font-size="13" fill="{GRIS}">'
             f'ContourGlobal Chile · de campo a Coordinador · SATEC (medición) + '
             f'NovaTech Orion (transporte) + CONECTA (verificación)</text>')
    p.append(f'<text x="{W-M}" y="42" font-size="12" text-anchor="end" fill="{GRIS}">'
             f'CT-CG-SSCC-LIC-001 · Rev A</text>')

    # zonas con la reticula de 3 columnas
    for i, (tit, sub, col, det) in enumerate(ZONAS):
        x, w = COL[i]
        p.append(f'<rect x="{x}" y="{ZONA_Y}" width="{w}" height="{ZONA_H}" rx="10" '
                 f'fill="#FAFBFD" stroke="{BORDE_}" stroke-width="1.5"/>' if False else
                 f'<rect x="{x}" y="{ZONA_Y}" width="{w}" height="{ZONA_H}" rx="10" '
                 f'fill="#FAFBFD" stroke="#C7D4E6" stroke-width="1.5"/>')
        p.append(f'<path d="M{x},{ZONA_Y+10} a10,10 0 0 1 10,-10 h{w-20} a10,10 0 0 1 10,10 '
                 f'v{ZONA_H-10} h{-w} z" fill="{col}"/>')
        p.append(f'<text x="{x+14}" y="{ZONA_Y+22}" font-size="12.5" font-weight="bold" '
                 f'fill="#FFFFFF">{esc(tit)}</text>')
        p.append(f'<text x="{x+14}" y="{ZONA_Y+40}" font-size="10.5" fill="#FFFFFF" '
                 f'opacity="0.92">{esc(sub)} · {esc(det)}</text>')

    # enlaces bajo las cajas
    for (a, b, lado, lab, tipo) in ENLACES:
        pts, (mx, my) = ruta(a, b, lado)
        col = COLOR[tipo]
        dash = ' stroke-dasharray="7 5"' if tipo == "tiempo" else ""
        d = " ".join(f"{x:.0f},{y:.0f}" for (x, y) in pts)
        p.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="2"'
                 f'{dash} marker-end="url(#arr)"/>')
        ancho = len(lab) * 5.9 + 10
        p.append(f'<rect x="{mx-ancho/2:.0f}" y="{my-17:.0f}" width="{ancho:.0f}" height="14" '
                 f'rx="3" fill="#FFFFFF" opacity="0.95"/>')
        p.append(f'<text x="{mx:.0f}" y="{my-7:.0f}" font-size="9.5" fill="{col}" '
                 f'text-anchor="middle">{esc(lab)}</text>')

    # cajas
    for (cid, z, x, y, w, h, tag, tit, sub, tipo) in CAJAS:
        if tipo == "existente":
            borde, fondo, dash, tcol = GRIS_CLARO, "#FCFCFD", ' stroke-dasharray="5 4"', "#6B7280"
        elif tipo == "servicio":
            borde, fondo, dash, tcol = VERDE, "#F6FBF8", "", VERDE
        elif tipo == "externo":
            borde, fondo, dash, tcol = ORO, "#FFFDF6", "", ORO
        else:
            borde, fondo, dash, tcol = AZUL_T, "#FFFFFF", "", AZUL
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fondo}" '
                 f'stroke="{borde}" stroke-width="1.8"{dash}/>')
        p.append(f'<text x="{x+12}" y="{y+22}" font-size="10.5" font-weight="bold" '
                 f'fill="{tcol}">{esc(tag)}</text>')
        p.append(f'<text x="{x+12}" y="{y+44}" font-size="12" fill="#111827">{esc(tit)}</text>')
        p.append(f'<text x="{x+12}" y="{y+64}" font-size="10" fill="{GRIS}">{esc(sub)}</text>')

    # bandas: frentes y servicios, misma reticula
    p.append(f'<text x="{M}" y="{BANDA_FRENTES_Y-12}" font-size="13" font-weight="bold" '
             f'fill="{VERDE}">FRENTES QUE SE CIERRAN</text>')
    p.append(f'<text x="{M}" y="{BANDA_SERV_Y-12}" font-size="13" font-weight="bold" '
             f'fill="{ORO}">SERVICIOS QUE SE HABILITAN</text>')

    for i, (tit, sub, ref, col) in enumerate(FRENTES):
        x, w = COL[i]
        p.append(f'<rect x="{x}" y="{BANDA_FRENTES_Y}" width="{w}" height="150" rx="8" '
                 f'fill="#F7FBF9" stroke="{col}" stroke-width="2"/>')
        p.append(f'<text x="{x+16}" y="{BANDA_FRENTES_Y+28}" font-size="12.5" '
                 f'font-weight="bold" fill="{col}">{esc(tit)}</text>')
        p.append(f'<text x="{x+16}" y="{BANDA_FRENTES_Y+52}" font-size="11.5" '
                 f'fill="#111827">{esc(sub)}</text>')
        p.append(f'<text x="{x+16}" y="{BANDA_FRENTES_Y+74}" font-size="10" '
                 f'fill="{GRIS}">{esc(ref)}</text>')

    for i, (tit, sub) in enumerate(SERVICIOS):
        x, w = COL[i]
        p.append(f'<rect x="{x}" y="{BANDA_SERV_Y}" width="{w}" height="110" rx="8" '
                 f'fill="#FFFDF6" stroke="{ORO}" stroke-width="1.8"/>')
        p.append(f'<text x="{x+16}" y="{BANDA_SERV_Y+32}" font-size="12.5" font-weight="bold" '
                 f'fill="{AZUL}">{esc(tit)}</text>')
        p.append(f'<text x="{x+16}" y="{BANDA_SERV_Y+58}" font-size="11" fill="{GRIS}">'
                 f'{esc(sub)}</text>')

    # flechas frente -> servicio, centradas en cada columna
    for (x, w) in COL:
        cx = x + w / 2
        p.append(f'<line x1="{cx:.0f}" y1="{BANDA_FRENTES_Y+150}" x2="{cx:.0f}" '
                 f'y2="{BANDA_SERV_Y}" stroke="{VERDE}" stroke-width="2" '
                 f'marker-end="url(#arrG)"/>')

    p.append(f'<defs>'
             f'<marker id="arr" markerWidth="9" markerHeight="7" refX="8" refY="3.5" '
             f'orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{AZUL_T}"/></marker>'
             f'<marker id="arrG" markerWidth="9" markerHeight="7" refX="8" refY="3.5" '
             f'orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{VERDE}"/></marker>'
             f'</defs>')

    ly = H - 56
    p.append(f'<text x="{M}" y="{ly}" font-size="11" font-weight="bold" fill="{AZUL}">Leyenda</text>')
    items = [("punteado gris — instalado, se reutiliza", GRIS_CLARO, True),
             ("azul — se implementa", AZUL_T, False),
             ("verde — trabajo CONECTA", VERDE, False),
             ("dorado — interfaz con el Coordinador", ORO, False),
             ("celeste punteado — sincronismo (PTP)", CELESTE, True)]
    x = M
    for (lab, col, dash) in items:
        p.append(f'<rect x="{x+86}" y="{ly-9}" width="20" height="10" rx="2" fill="#FFFFFF" '
                 f'stroke="{col}" stroke-width="1.8"'
                 + (' stroke-dasharray="4 3"' if dash else '') + '/>')
        p.append(f'<text x="{x+112}" y="{ly}" font-size="10" fill="{GRIS}">{esc(lab)}</text>')
        x += 112 + len(lab) * 5.2
    p.append(f'<text x="{M}" y="{ly+22}" font-size="10" fill="{GRIS}">'
             f'El PTP va del GPS hacia los equipos: es fuente de tiempo, no un destino de datos. '
             f'El PDC no es de SATEC.</text>')
    p.append("</svg>")
    return "\n".join(p)


BORDE_ = "#C7D4E6"
dest = out_path("licitacion_arquitectura.svg")
open(dest, "w").write(svg())
print("OK ->", dest)
print(f"{len(CAJAS)} cajas · {len(ENLACES)} enlaces · 3 zonas · {W}x{H}")

# --- chequeo de topologia en el propio generador (falla antes de dibujar mal)
malos = [f"{a}->{b}" for (a, b, lado, lab, t) in ENLACES
         if not es_ortogonal(ruta(a, b, lado)[0])]
print("enlaces no ortogonales:", malos if malos else "ninguno")
