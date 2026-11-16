#!/usr/bin/env python3
"""Calcula la propuesta de mantenimiento de Santa Isabel sobre el molde B de EDAG.

MOLDE B = el BOM de mantenimiento EDAG de South Energy:
    `260125 - South Energy - Mtto EDAGxCE Rev 0.xlsm`, hoja 'Calculo HH'.
Cada hora de esta propuesta sale de esa planilla. Nada se estima.

    Visita de Mtto preventivo      36 h
    Visita de Mtto preventivo 2    18 h
    Visita correctiva (1 al anio)  72 h
    Reportes (preventivo+correctivo) 36 h
    Soporte remoto anual            24 h  (de la oferta comercial del molde)
    Retainer de monitoreo 8x5      109,5 h (SUPUESTO heredado, compartido entre 12 sitios)
    ------------------------------------------------------------------
    Total                          295,5 h

Por que el molde B y no el A (Repsol/Metlen, 169 h): el A asume 9 h por visita, que es
media jornada. Santa Isabel es una celda con PMU asociada y sin personal local en la
zona; 9 h no alcanza para un diagnostico con falla. El B es el que aguanta.
Por que no el molde C (Sonnedix/Mainstream, 1.223 h): ese BOM son TRES parques en una
sola OT. Por celda no aplica a Santa Isabel, que es un sitio.

El precio NO se toma de SEIS ni de la lista del molde (76 UF/mes). Se calcula con el
costo propio por HH y el margen de la linea EDAG del casuistico. El precio del
competidor se usa solo para CONTRASTE, y se publica aparte para no contaminar el calculo.

Salida: propuesta_sonnedix.json
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CON = os.path.expanduser("~/CONECTA_Proyecto/CONECTA_Conocimiento")

# ---------------------------------------------------------------- molde B, MEDIDO
MOLDE = {
    "nombre": "B — South Energy",
    "visitas_preventivas": 2,
    "visitas_correctivas_incluidas": 1,
    "hh_soporte_remoto_anual": 24.0,
    "fuente_hh": "260125 - South Energy - Mtto EDAGxCE Rev 0.xlsm, hoja 'Calculo HH'",
    "fuentes_oferta": [
        "251004 - Sonnedix - Oferta Comercial - EDAGxCE Rev 0.docx",
        "260125 - South Energy - Oferta Comercial - EDAGxCE Rev B.docx",
    ],
    "alternativas_descartadas": {
        "A — Repsol/Metlen (169 h)":
            "9 h por visita: media jornada. No alcanza para diagnostico con falla.",
        "C — Sonnedix/Mainstream (1.223 h)":
            "Tres parques en una sola OT (Domeyko, Pampa Solar Norte, Diego de Almagro). "
            "Por celda no aplica a un sitio unico.",
    },
}

# ------------------------------------------------- HH por actividad: todas de la hoja Calculo HH
HH_ACTIVIDADES = [
    ("Visita de mantenimiento preventivo", 36.0,
     "BOM South Energy, 'Visita de Mtto preventivo': 36 h"),
    ("Visita de mantenimiento preventivo 2", 18.0,
     "BOM South Energy, 'Visita de Mtto preventivo 2': 18 h"),
    ("Visita correctiva (1 al anio, incluida)", 72.0,
     "BOM South Energy, 'Mantenimiento CORRECTIVO / visita 1': 72 h"),
    ("Reportes (uno por visita)", 36.0,
     "BOM South Energy, 'Reportes': 27 h preventivo + 9 h correctivo"),
    ("Soporte remoto anual", 24.0,
     "Oferta comercial del molde: '24 HH Soporte remoto anual'"),
]

# Retainer de monitoreo 8x5. El molde B no declara horario extendido; este supuesto
# ya venia de la propuesta 2027 y se mantiene para que las dos propuestas sean comparables.
RETAINER = {"fte": 8760.0, "sitios_compartidos": 12, "imputable": 0.15,
            "base": "SUPUESTO heredado de la propuesta 2027: guardia compartida entre 12 sitios"}

# Contraste con el competidor. Solo se publica en clave 'contraste', nunca en el calculo.
SEIS = {"preventivo_uf": 578.0, "soporte_uf": 692.0, "anual_uf": 1270.0, "cinco_anios_uf": 6350.0,
        "correctivo_evento_uf": 111.0, "prueba_extra_uf": 144.5, "visitas_anuales": 2,
        "fuente": "Anexo II de la propuesta 096-26 de SEISNRG, paginas 15 y 16"}


def venta_desde_costo(costo, margen_pct):
    return costo / (1 - margen_pct / 100.0)


def bloque(c, linea, hh):
    uf = c["uf_por_hh_por_linea"][linea]
    m = c["margenes_por_linea"][linea]["mediana"]
    costo = hh * uf["costo"]
    return {"hh": round(hh, 1), "uf_h_costo": uf["costo"], "costo_uf": round(costo, 1),
            "margen_pct": m, "venta_uf": round(venta_desde_costo(costo, m), 1)}


def main():
    c = json.load(open(os.path.join(CON, "prellenado_config_v2.json")))

    actividades = [{"actividad": n, "hh": h, "base": "MEDIDO", "fuente": f}
                   for n, h, f in HH_ACTIVIDADES]
    retainer = round(RETAINER["fte"] / RETAINER["sitios_compartidos"] * RETAINER["imputable"], 1)
    actividades.append({"actividad": "Retainer de monitoreo 8x5", "hh": retainer,
                        "base": "SUPUESTO", "fuente": RETAINER["base"]})

    hh_total = sum(a["hh"] for a in actividades)
    mant = bloque(c, "EDAG", hh_total)

    # contraste (no entra en el calculo)
    contraste = {
        "seis": SEIS,
        "delta_anual_uf": round(mant["venta_uf"] - SEIS["anual_uf"], 1),
        "delta_pct": round(100 * (mant["venta_uf"] / SEIS["anual_uf"] - 1), 1),
        "delta_5a_uf": round(mant["venta_uf"] * 5 - SEIS["cinco_anios_uf"], 1),
    }

    # implementacion: se hereda intacta de la propuesta 2027
    prev = json.load(open(os.path.join(BASE, "..", "propuesta_2027", "propuesta_tasas.json")))
    impl = prev["implementacion"]

    out = {
        "molde": MOLDE,
        "actividades": actividades,
        "hh": {
            "preventivo": 36.0 + 18.0,
            "correctivo_incluido": 72.0,
            "reportes": 36.0,
            "soporte_remoto": MOLDE["hh_soporte_remoto_anual"],
            "retainer_8x5": retainer,
            "total": round(hh_total, 1),
            "retainer": RETAINER,
        },
        "mantenimiento": {
            "bloque": mant,
            "anual_venta_uf": mant["venta_uf"],
            "cinco_anios_uf": round(mant["venta_uf"] * 5, 1),
        },
        "contraste_seis": contraste,
        "implementacion": impl,
        "total_primer_anio_uf": round(impl["total"]["venta_uf"] + mant["venta_uf"], 1),
        "cobertura": [
            "2 visitas preventivas al anio, con prueba de inyeccion",
            "1 visita correctiva en sitio al anio, incluida y sin tope de atenciones",
            "24 HH de soporte remoto al anio",
            "Informe tecnico por cada visita, preventiva y correctiva",
            "Horario de atencion declarado: dias habiles, 8:30 a 18:30",
        ],
        "no_cubre": [
            "Guardia de especialista con tiempos de respuesta por severidad (P1/P2/P3): "
            "el molde no la incluye y esta propuesta NO la ofrece. Si se requiere, se cotiza aparte.",
            "Repuestos: se cotizan por evento, igual que en Transelec y en el molde",
            "Enlaces de comunicacion: excluidos, igual que en Sonnedix y South Energy",
        ],
    }
    json.dump(out, open(os.path.join(BASE, "propuesta_sonnedix.json"), "w"),
              ensure_ascii=False, indent=1)
    print(json.dumps(out["hh"], ensure_ascii=False, indent=1))
    print(json.dumps(out["mantenimiento"], ensure_ascii=False, indent=1))
    print(json.dumps(contraste, ensure_ascii=False, indent=1))
    print("total primer anio UF:", out["total_primer_anio_uf"])


if __name__ == "__main__":
    main()
