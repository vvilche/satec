#!/usr/bin/env python3
"""Diagrama de arquitectura de señales — Santa Isabel.

Qué equipo entrega qué dato, por qué protocolo y en qué sentido.
Ruteo ortogonal por canales: cada enlace baja a una "calle" libre entre columnas
antes de girar, así ninguna etiqueta cae encima de una caja ni de otra línea.

Salida: out/arquitectura.svg   Uso: python arquitectura_svg.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out as out_path

W, H = 1980, 1010
BG = "#0b1020"
PANEL = "#111a2e"
LINE = "#1e2a47"
INK = "#e6edf7"
MUT = "#8fa2c0"
AZUL = "#3b82f6"
VERDE = "#10b981"
AMBAR = "#d97706"
VIOLETA = "#7c5cff"
ROJO = "#e05252"

# ---------------------------------------------------------------- cajas
# id, x, y, w, h, titulo, subtitulo, items, estado
# estado: existe | conecta | tercero | cne
# Columnas x: 40 · 390 · 740 · 1090 · 1440  → huecos de 150 px para las etiquetas
CAJAS = [
    ("inv", 40, 120, 200, 112, "Inversores", "26 uds · 158,75 MWac",
     ["68,75 MWac c/u a 50 °C", "Curva P-Q de fábrica"], "existe"),

    ("ppc", 390, 120, 210, 112, "PPC", "Controlador de planta",
     ["Consigna P, Q y V", "SCADA a 1 s (344920)", "NO se reemplaza"], "existe"),

    ("rtu", 740, 120, 200, 112, "RTU Orion LX+", "NovaTech",
     ["Señales de estado", "Consignas AGC", "40+ protocolos"], "conecta"),

    ("cc", 1090, 120, 210, 112, "Centro de Control", "Del Mandante",
     ["Operación de la planta", "Ventanas de ensayo"], "existe"),

    ("cen", 1440, 120, 200, 112, "CEN", "Coordinador",
     ["AGC: consigna f y P", "Despacho Económico", "Informe SSCC"], "cne"),

    ("tc", 40, 300, 200, 100, "TC / TP existentes", "Clase 0,2 · 1600/1 A",
     ["Del plano ACSLD-201", "No se reemplazan"], "existe"),

    ("scada", 390, 300, 210, 100, "SCADA de planta", "Adquisición a 1 s",
     ["Medidas de 26 inversores", "Estaciones meteorológicas"], "existe"),

    ("medidor", 40, 470, 200, 140, "Medidor ref.", "Clase 0,2S",
     ["Frecuencia ±10 mHz", "Registro para CPF", "Gabinete nuevo"], "conecta"),

    ("pmu", 390, 470, 210, 140, "PMU", "IEEE C37.118.1",
     ["Sincronofasores P/Q/V/θ", "Bornes del T27", "Gabinete nuevo"], "conecta"),

    ("gps", 390, 680, 210, 100, "GPS Kronos 2R", "Sincronización",
     ["IRIG-B / PPS a PMU", "NTP al gabinete"], "conecta"),

    ("sw", 740, 470, 200, 140, "Switch industrial", "IEC 61850-3",
     ["VLAN medición separada", "VLAN de gestión"], "conecta"),

    ("pdc", 1090, 470, 210, 140, "Concentrador", "PDC de fasores",
     ["NO lo fabrica SATEC", "Licencia + servidor", "O es del Mandante"], "tercero"),

    ("evid", 1440, 470, 200, 140, "Capa de evidencia", "Tiempo común",
     ["COMTRADE", "Registros de ensayo", "Respaldos y licencias"], "conecta"),
]

ESTADOS = {
    "existe":  ("Ya existe", "#334155", "#94a3b8"),
    "conecta": ("Lo suministra CONECTA", "#16301f", "#7ddca8"),
    "tercero": ("Tercero / a definir", "#2a1f10", "#e0b073"),
    "cne":     ("Coordinador", "#221a3a", "#b9a6ff"),
}

# ---------------------------------------------------------------- enlaces
# origen, destino, protocolo, nota, tipo
# El ruteo es ortogonal: sale del borde, baja o sube a la calle asignada.
ENLACES = [
    ("inv", "ppc", "IEC 61850", "Consigna y realimentación", "dato"),
    ("ppc", "scada", "IEC 61850", "Estado y medidas", "dato"),
    ("tc", "medidor", "1 A · cable", "Corriente y tensión", "campo"),
    ("tc", "pmu", "1 A · cable", "Mismo devanado 0,2", "campo"),
    ("medidor", "sw", "Modbus TCP", "Medición de referencia", "dato"),
    ("pmu", "sw", "C37.118.2", "Trama de fasores", "fasor"),
    ("gps", "pmu", "IRIG-B", "Marco de tiempo", "tiempo"),
    ("sw", "pdc", "C37.118.2", "Concentración", "fasor"),
    ("scada", "rtu", "DNP3", "Estado y mando", "dato"),
    ("rtu", "cc", "ICCP", "Telemetría operativa", "dato"),
    ("cc", "cen", "Canal CEN", "Protocolo no levantado", "incompleto"),
    ("cen", "cc", "AGC / SE", "Consigna del Coordinador", "incompleto"),
    ("cc", "ppc", "Consigna P", "Setpoint al PPC", "dato"),
    ("pdc", "evid", "C37.118.2", "Fasores sincronizados", "fasor"),
]

TIPO_EST = {
    "dato": (AZUL, ""),
    "campo": (MUT, "5 3"),
    "tiempo": (VERDE, "2 3"),
    "fasor": (VIOLETA, ""),
    "incompleto": (ROJO, "7 5"),
}

CALLES = {}  # calle por enlace (offset vertical desde la línea base)


def caja(cid, x, y, w, h, titulo, sub, items, estado):
    _lab, bg, fg = ESTADOS[estado]
    o = [f'<g id="{cid}">']
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{LINE}"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="4" rx="2" fill="{fg}" opacity=".8"/>')
    o.append(f'<text x="{x+16}" y="{y+30}" fill="{INK}" font-size="15" font-weight="700">{titulo}</text>')
    o.append(f'<text x="{x+16}" y="{y+48}" fill="{MUT}" font-size="11">{sub}</text>')
    for i, it in enumerate(items):
        o.append(f'<circle cx="{x+20}" cy="{y+72+i*17}" r="2.5" fill="{fg}" opacity=".85"/>')
        o.append(f'<text x="{x+30}" y="{y+76+i*17}" fill="#c3cfe2" font-size="11">{it}</text>')
    o.append("</g>")
    return "\n".join(o)


def borde(cid):
    for c in CAJAS:
        if c[0] == cid:
            return c[1], c[2], c[3], c[4]
    raise KeyError(cid)


def conectar(a, b, proto, nota, tipo, calle):
    """Ruteo ortogonal con la etiqueta en un carril propio.

    La línea corre por una coordenada; la etiqueta va 14 px por encima de ESA
    MISMA coordenada horizontal, con fondo opaco. Nunca comparten píxeles.
    """
    ax, ay, aw, ah = borde(a)
    bx, by, bw, bh = borde(b)
    color, dash = TIPO_EST[tipo]
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""

    horizontal = abs(ay - by) < 30
    if horizontal:
        if bx > ax:
            x1, x2 = ax + aw, bx
        else:
            x1, x2 = ax, bx + bw
        y = ay + ah / 2
        d = f"M{x1},{y} L{x2},{y}"
        # etiqueta arriba del riel, nunca sobre él
        lx, ly = (x1 + x2) / 2, y - 18
    else:
        if bx >= ax:
            x1, x2 = ax + aw, bx
        else:
            x1, x2 = ax, bx + bw
        y1 = ay + ah / 2
        y2 = by + bh / 2
        d = f"M{x1},{y1} L{calle},{y1} L{calle},{y2} L{x2},{y2}"
        # etiqueta en el tramo vertical, desplazada a un lado del canal
        lx, ly = calle + 12, (y1 + y2) / 2 - 4

    o = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.9" opacity=".9"{dash_attr} '
         f'marker-end="url(#arr-{tipo})"/>']
    # ancho de etiqueta acotado al hueco real entre cajas (150 px menos margen)
    x1h, x2h = sorted((x1, x2))
    hueco = x2h - x1h
    medio = []
    if horizontal:
        # si hay una caja EN MEDIO del recorrido (p.ej. CEN→RTU pasa sobre CC),
        # la etiqueta se limita al primer tramo libre y se centra ahí
        medio = [c for c in CAJAS if c[0] not in (a, b) and x1h < c[1] < x2h]
        if medio:
            hueco = medio[0][1] - x1h
            lx = x1h + hueco / 2
    if hueco < 130:
        # recorrido corto: la etiqueta va rotada sobre un cuarto del tramo, fuera de las cajas
        horizontal = False
        calle = (x1h + x2h) / 2
    if horizontal:
        ancho_disp = max(56, hueco - 12)
        if not medio:
            lx = (x1h + x2h) / 2      # centrada en el hueco, no en el riel
    else:
        ancho_disp = 132

    texto = f"{proto} · {nota}"
    # se parte en dos líneas para no exceder el ancho disponible
    mitad = len(texto) // 2
    corte = texto.rfind(" ", 0, mitad + 12)
    if corte < 8:
        corte = texto.find(" ", mitad)
    if corte < 0:
        corte = mitad
    l1, l2 = texto[:corte].strip(), texto[corte:].strip()
    # el ancho del rótulo NO puede exceder el hueco disponible: se trunca por caracteres
    maxchars = max(6, int((ancho_disp - 10) / 5.6))
    l1, l2 = l1[:maxchars], l2[:maxchars]
    wlab = min(ancho_disp, max(len(l1), len(l2)) * 5.6 + 10)
    if horizontal:
        o.append(f'<rect x="{lx-wlab/2}" y="{ly-12}" width="{wlab}" height="28" rx="5" fill="{BG}"/>')
        o.append(f'<text x="{lx}" y="{ly}" fill="{color}" font-size="9.5" text-anchor="middle" '
                 f'font-weight="600" font-family="ui-monospace,monospace">{l1}</text>')
        o.append(f'<text x="{lx}" y="{ly+11}" fill="{MUT}" font-size="9" text-anchor="middle">{l2}</text>')
    else:
        # etiqueta rotada 90°, sobre el tramo vertical PERO desplazada al tercio
        # inferior del recorrido, donde no hay borde de caja a los lados
        ymed = y1 + (y2 - y1) * 0.66
        o.append(f'<g transform="translate({calle},{ymed}) rotate(-90)">')
        o.append(f'<rect x="{-wlab/2}" y="-12" width="{wlab}" height="28" rx="5" fill="{BG}"/>')
        o.append(f'<text x="0" y="0" fill="{color}" font-size="9.5" text-anchor="middle" '
                 f'font-weight="600" font-family="ui-monospace,monospace">{l1}</text>')
        o.append(f'<text x="0" y="11" fill="{MUT}" font-size="9" text-anchor="middle">{l2}</text>')
        o.append("</g>")
    return "\n".join(o)


def main():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family="Inter,system-ui,sans-serif">']
    o.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    o.append("<defs>")
    for t, (col, _) in TIPO_EST.items():
        o.append(f'<marker id="arr-{t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
                 f'markerHeight="6" orient="auto-start-reverse">'
                 f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    o.append("</defs>")

    o.append(f'<text x="40" y="46" fill="{INK}" font-size="22" font-weight="800">'
             f'Arquitectura de señales — Central Santa Isabel</text>')
    o.append(f'<text x="40" y="68" fill="{MUT}" font-size="12">Quién entrega qué dato, por qué protocolo y en '
             f'qué sentido. En rojo punteado, lo que NO está definido y hay que levantar antes de ofertar.</text>')

    # leyenda de estados, arriba a la derecha
    lx = 1560
    for i, (est, (lab, bg, fg)) in enumerate(ESTADOS.items()):
        y = 34 + i * 19
        o.append(f'<rect x="{lx}" y="{y}" width="10" height="10" rx="3" fill="{bg}" stroke="{fg}"/>')
        o.append(f'<text x="{lx+17}" y="{y+9}" fill="{MUT}" font-size="10">{lab}</text>')

    # zona del gabinete nuevo
    o.append(f'<rect x="24" y="448" width="500" height="352" rx="18" fill="none" stroke="{VERDE}" '
             f'stroke-dasharray="4 5" opacity=".3"/>')
    o.append(f'<text x="40" y="440" fill="{VERDE}" font-size="10" letter-spacing="1">'
             f'GABINETE NUEVO — lo que aporta CONECTA</text>')

    for c in CAJAS:
        o.append(caja(*c))

    # calles: una por enlace vertical, en los huecos entre columnas
    # Cada enlace baja por su PROPIA calle: no hay dos tramos verticales en el mismo x,
    # así las etiquetas del tramo vertical no se pisan entre sí.
    # calles al CENTRO de cada hueco (huecos de 150 px: 40+200=240 → 390)
    calles = {
        "ppc-scada": 315, "scada-rtu": 665, "rtu-cc": 1015, "cc-cen": 1365,
        "cen-rtu": 1330, "cen-cc": 1330, "cc-ppc": 965,
        "tc-medidor": 258, "tc-pmu": 315,
        "medidor-sw": 130, "pmu-sw": 665,
        "gps-pmu": 315, "sw-pdc": 1015, "pdc-evid": 1365,
    }
    for e in ENLACES:
        a, b, proto, nota, tipo = e
        o.append(conectar(a, b, proto, nota, tipo, calles.get(f"{a}-{b}", 520)))

    ly = 890
    o.append(f'<text x="40" y="{ly-8}" fill="{MUT}" font-size="10" letter-spacing="1">TIPO DE ENLACE</text>')
    for i, t in enumerate(["dato", "campo", "tiempo", "fasor", "incompleto"]):
        lab = {"dato": "Dato / telemetría", "campo": "Señal de campo (cable)",
               "tiempo": "Sincronización de tiempo", "fasor": "Sincronofasores",
               "incompleto": "No definido — a levantar"}[t]
        x = 40 + i * 300
        col, dash = TIPO_EST[t]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<line x1="{x}" y1="{ly+14}" x2="{x+36}" y2="{ly+14}" stroke="{col}" stroke-width="2"{d}/>')
        o.append(f'<text x="{x+44}" y="{ly+18}" fill="#c3cfe2" font-size="11">{lab}</text>')

    o.append(f'<text x="40" y="{ly+58}" fill="{ROJO}" font-size="11.5" font-weight="600">'
             f'Hallazgo: el enlace al CEN no tiene protocolo declarado en el expediente. El canal del Coordinador y '
             f'el concentrador de fasores se levantan en terreno, no se suponen.</text>')
    o.append(f'<text x="40" y="{ly+78}" fill="{MUT}" font-size="11">'
             f'El concentrador de fasores (PDC) no lo fabrica SATEC: si el Mandante ya opera uno, se reutiliza; '
             f'si no, es ítem aparte con licencia y servidor.</text>')
    o.append("</svg>")

    dest = out_path("arquitectura.svg")
    open(dest, "w").write("\n".join(o))
    print("OK ->", dest)
    print(f"cajas: {len(CAJAS)} | enlaces: {len(ENLACES)} | sin definir: "
          f"{sum(1 for e in ENLACES if e[4]=='incompleto')}")


if __name__ == "__main__":
    main()
