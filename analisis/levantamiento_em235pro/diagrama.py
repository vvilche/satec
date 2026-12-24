#!/usr/bin/env python3
"""Dibuja el frente y las conexiones del SATEC EM235 PRO en SVG y resalta, por condición,
qué parte del medidor se mide.

El dibujo no copia el render del fabricante: es un esquema propio con la disposición
de borneras del quickstart PM335 PRO (BG0635 rev A2, fig. 2) y el frente del
datasheet EM235/PM335 PRO (ago-2025): pantalla 1,77", 4 pushbuttons, 2 LEDs.

svg_medidor(cond_id) devuelve el mismo medidor con los puntos de medición de esa
condición encendidos y el resto apagado. svg_zona(cond_id) es el recuadro de detalle.
"""


def _fam(mono):
    return ("ui-monospace,SFMono-Regular,Menlo,monospace" if mono
            else "-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif")


def _txt(x, y, t, s=11, c="#9aa7b6", a="start", w=500, mono=False):
    return (f"<text x='{x}' y='{y}' font-size='{s}' fill='{c}' text-anchor='{a}' "
            f"font-weight='{w}' font-family=\"{_fam(mono)}\">{t}</text>")


# ---- zonas por condición: qué bornes / qué parte del frente se mide ----
ZONAS = {
    "C1": dict(bornes=["L/+", "N/-"], frente=["alim"]),
    "C2": dict(bornes=["V1", "V2", "V3", "VN", "I1+", "I1-", "I2+", "I2-", "I3+", "I3-"],
               frente=["pantalla"]),
    "C3": dict(bornes=["I1+", "I1-", "I2+", "I2-", "I3+", "I3-"], frente=["pantalla"]),
    "C4": dict(bornes=["I1+", "I1-", "I2+", "I2-", "I3+", "I3-"], frente=["pantalla", "botones"]),
    "C5": dict(bornes=["R+", "R-"], frente=["rs485", "leds"]),
    "C6": dict(bornes=["L/+", "N/-", "V1", "V2", "V3", "VN"], frente=["alim", "pantalla"]),
}

# coordenadas de cada borne en la vista trasera (x, y, w, h) — deben coincidir con el dibujo
BORNES = {
    "R+": (60, 352, 26, 26), "R-": (94, 352, 26, 26),
    "L/+": (160, 352, 26, 26), "N/-": (194, 352, 26, 26),
    "V1": (270, 352, 26, 26), "V2": (304, 352, 26, 26),
    "V3": (338, 352, 26, 26), "VN": (372, 352, 26, 26),
    "I1+": (410, 352, 26, 26), "I1-": (450, 352, 26, 26),
    "I2+": (490, 352, 26, 26), "I2-": (530, 352, 26, 26),
    "I3+": (570, 352, 26, 26), "I3-": (610, 352, 26, 26),
    "I4+": (650, 352, 26, 26), "I4-": (690, 352, 26, 26),
}

# rectángulos del frente
FRENTE = {
    "pantalla": (100, 74, 96, 120),
    "botones": (208, 84, 28, 100),
    "leds": (214, 208, 16, 30),
    "rs485": (52, 336, 76, 60),
    "alim": (152, 336, 76, 60),
    "tension": (262, 336, 144, 60),
    "corriente": (402, 336, 316, 60),
}


def _borne(x, y, label, color, w=26, h=26, fs=11, label_dy=14, on=False):
    cx = x + w / 2
    if on:
        return (
            f"<rect x='{x-2}' y='{y-2}' width='{w+4}' height='{h+4}' rx='4' fill='none' "
            f"stroke='#ffd24d' stroke-width='2'/>"
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='3' fill='{color}' fill-opacity='.45' "
            f"stroke='{color}' stroke-width='1.4'/>"
            + _txt(cx, y + h + label_dy, label, fs, "#ffd24d", "middle", 700, True)
        )
    return (
        f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='3' fill='{color}' fill-opacity='.10' "
        f"stroke='{color}' stroke-opacity='.35' stroke-width='1'/>"
        + _txt(cx, y + h + label_dy, label, fs, "#5f6b78", "middle", 600, True)
    )


def _hl(rect, on=True):
    """Marco amarillo sobre una zona del frente."""
    if not on:
        return ""
    x, y, w, h = rect
    return (f"<rect x='{x-3}' y='{y-3}' width='{w+6}' height='{h+6}' rx='5' fill='none' "
            f"stroke='#ffd24d' stroke-width='2' stroke-dasharray='5 3'/>")


def svg_medidor(cond_id=None, ancho="100%"):
    """El medidor completo con los puntos de medición de la condición resaltados."""
    z = ZONAS.get(cond_id, dict(bornes=[], frente=[]))
    on_b = set(z["bornes"])
    on_f = set(z["frente"])

    s = [
        "<svg viewBox='0 0 960 470' width='%s' role='img' "
        "aria-label='Medidor SATEC EM235 PRO, puntos de medición %s'>" % (ancho, cond_id or ""),
        "<rect width='960' height='470' fill='#0b0e13'/>",
        _txt(40, 30, "SATEC EM235 PRO · DIN rail · 1.77\" TFT · 50 Hz · AC/DC", 14, "#d7dee7", "start", 650),
    ]
    if cond_id:
        s.append(_txt(920, 30, f"se mide: {cond_id}", 13, "#ffd24d", "end", 700, True))

    # riel DIN y cuerpo
    s.append("<rect x='36' y='112' width='400' height='18' rx='2' fill='#1b222b' stroke='#2a3340'/>")
    for x in range(50, 430, 40):
        s.append(f"<circle cx='{x}' cy='121' r='2' fill='#2a3340'/>")
    s.append("<rect x='70' y='48' width='250' height='228' rx='6' fill='#11161d' stroke='#2f3946' stroke-width='1.5'/>")
    s.append("<rect x='80' y='58' width='230' height='208' rx='3' fill='#0c1016' stroke='#394452'/>")
    s.append("<rect x='86' y='150' width='8' height='80' rx='2' fill='#8f9aa8' fill-opacity='.25'/>")

    # pantalla 1.77"
    s.append("<rect x='100' y='74' width='96' height='120' rx='2' fill='#f0f3f6' stroke='#e08a2e' stroke-width='1.2'/>")
    s.append("<rect x='100' y='74' width='96' height='14' fill='#dfe3e8'/>")
    s.append(_txt(104, 84, "V1 V2 V3", 8, "#333", "start", 700, True))
    s.append("<circle cx='132' cy='126' r='19' fill='none' stroke='#e07a2e' stroke-width='5'/>")
    s.append("<circle cx='132' cy='126' r='19' fill='none' stroke='#c0392b' stroke-width='5' stroke-dasharray='30 90' stroke-dashoffset='-36'/>")
    s.append("<circle cx='132' cy='126' r='19' fill='none' stroke='#3f7fd0' stroke-width='5' stroke-dasharray='20 100' stroke-dashoffset='-66'/>")
    s.append("<circle cx='132' cy='126' r='8' fill='#f0f3f6'/>")
    for i, w in enumerate((30, 22, 26, 16)):
        s.append(f"<rect x='160' y='{112 + i * 11}' width='{w}' height='4.5' rx='1' fill='#7d8a99'/>")
    s.append(_txt(104, 188, "P  kWh", 8, "#444", "start", 600, True))

    # 4 pushbuttons + 2 LEDs
    for i, glyph in enumerate(("▲", "▼", "◀", "✓")):
        y = 84 + i * 28
        s.append(f"<rect x='208' y='{y}' width='28' height='18' rx='3' fill='#1c2530' stroke='#3a4656'/>")
        s.append(_txt(222, y + 12.5, glyph, 9, "#9aa7b6", "middle", 700))
    s.append("<circle cx='222' cy='216' r='3.5' fill='#39a06a'/>")
    s.append("<circle cx='222' cy='230' r='3.5' fill='#c8871a'/>")
    s.append(_txt(222, 252, "RUN / COM", 8, "#6b7887", "middle", 600, True))

    # módulos opcionales
    s.append("<rect x='330' y='58' width='24' height='208' rx='3' fill='#0d1218' stroke='#2a3340' stroke-dasharray='4 3'/>")
    for i in range(3):
        s.append(f"<rect x='{333 + i * 7}' y='64' width='5' height='196' rx='2' fill='#161c24' stroke='#232b36'/>")
    s.append(_txt(330, 284, "hasta 4 módulos (opcional)", 9, "#55606d", "start", 500))

    # vista trasera
    s.append("<rect x='36' y='300' width='888' height='150' rx='6' fill='#0f141a' stroke='#2f3946'/>")
    s.append(_txt(52, 322, "vista trasera — borneras", 11, "#8b97a6", "start", 650))

    # resaltado de zonas del frente
    for zf in on_f:
        s.append(_hl(FRENTE[zf], True))

    # grupos
    s.append(_txt(60, 344, "COM1 · RS-485", 9, "#6b7887", "start", 700, True))
    s.append(_txt(160, 344, "ALIMENTACIÓN", 9, "#6b7887", "start", 700, True))
    s.append(_txt(270, 344, "TENSIÓN", 9, "#6b7887", "start", 700, True))
    s.append(_txt(410, 344, "CORRIENTE (HACS / DC · TC 1A/5A)", 9, "#6b7887", "start", 700, True))

    col = {"R+": "#7d8a99", "R-": "#7d8a99", "L/+": "#e0a63a", "N/-": "#e0a63a",
           "V1": "#4da3ff", "V2": "#4da3ff", "V3": "#4da3ff", "VN": "#4da3ff",
           "I1+": "#39a06a", "I1-": "#39a06a", "I2+": "#39a06a", "I2-": "#39a06a",
           "I3+": "#39a06a", "I3-": "#39a06a", "I4+": "#2f6f52", "I4-": "#2f6f52"}
    for lab, (x, y, w, h) in BORNES.items():
        s.append(_borne(x, y, lab, col[lab], w=w, h=h, on=(lab in on_b)))
    s.append(_txt(662, 406, "opcional", 8, "#55606d", "middle", 500, True))

    s.append(_txt(52, 436, "Disposición según quickstart PM335 PRO BG0635 rev A2 fig. 2 (serie PRO). "
                 "El EM235 del cliente: entradas HACS/DC de 40 mA, no TC 5A.", 9, "#55606d", "start", 500))
    s.append(_txt(52, 452, "Alimentación 88-264 V AC / 90-290 V DC (módulo AC/DC) o 24 V DC (9-36 V DC, módulo). "
                 "RS-485: 19200 bps, addr 1 · IP 192.168.0.203 · TCP 502.", 9, "#55606d", "start", 500))
    s.append("</svg>")
    return "\n".join(s)


def svg_frente():
    """Compatibilidad: el medidor completo sin condición resaltada."""
    return svg_medidor(None)


def svg_zona(cond_id):
    """Recuadro de detalle: qué se mide en esta condición, con los bornes encendidos."""
    key = {
        "C1": ("Alimentación auxiliar", [
            "ALIM L/+ N/- · 88-264 V AC / 90-290 V DC",
            "módulo 24 V DC (9-36 V DC) si aplica",
            "fusible / breaker 2 A y continuidad",
        ]),
        "C2": ("Ratio TC / TP y medida", [
            "lectura local vs valor de referencia",
            "ratio CT/PT configurado vs placa",
            "clase 0.2S del canal",
        ]),
        "C3": ("Polaridad de corriente", [
            "I1+/I1- por fase",
            "HACS: rojo/blanco = + · negro/naranja = -",
            "signo contra el flujo real",
        ]),
        "C4": ("Canal congelado / hold", [
            "salir de hold o modo de prueba",
            "comparar lectura con referencia",
            "sensor en lazo abierto",
        ]),
        "C5": ("Comunicaciones y registro", [
            "RS-485 COM1 / Ethernet / USB-C",
            "TCP 502 · 20000 · 2404 · 102",
            "Log Memory y wrap around",
        ]),
        "C6": ("Fuente y cadena de datos", [
            "medidor vs SCADA vs historiador",
            "mismo instante de comparación",
            "alimentación y entrada de medida",
        ]),
    }[cond_id]
    titulo, items = key
    z = ZONAS.get(cond_id, dict(bornes=[]))
    s = ["<svg viewBox='0 0 500 190' width='100%' role='img' aria-label='Zona a intervenir " + cond_id + "'>",
         "<rect width='500' height='190' fill='#0b0e13'/>",
         _txt(14, 24, f"{cond_id} · {titulo}", 13, "#4da3ff", "start", 700)]
    labs = z["bornes"]
    if labs:
        s.append(_txt(14, 48, "bornes a medir:", 10, "#6b7887", "start", 600, True))
        x = 14
        for lab in labs:
            w = 26 + 2 * len(lab)
            x = x + 6
            s.append(f"<rect x='{x}' y='58' width='{w}' height='22' rx='3' fill='#2b3442' stroke='#ffd24d' stroke-width='1.2'/>")
            s.append(_txt(x + w / 2, 73, lab, 10, "#ffd24d", "middle", 700, True))
            x += w
    y0 = 110 if labs else 52
    for i, it in enumerate(items):
        y = y0 + i * 24
        s.append(f"<circle cx='20' cy='{y - 4}' r='4' fill='#1d2531' stroke='#4da3ff'/>")
        s.append(_txt(32, y, it, 11.5, "#c3ccd7", "start", 500))
    s.append("</svg>")
    return "\n".join(s)
