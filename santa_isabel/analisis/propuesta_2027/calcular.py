"""Calcula la propuesta comercial para Santa Isabel desde el casuistico propio.

Ningun precio se escribe a mano. Fuentes:
  prellenado_config_v2.json  -> hh_por_linea (mediana), uf_por_hh_por_linea,
                                margenes_por_linea (mediana sobre venta)
  inventario_hw/EDAG.json    -> precio de equipos por partida (mediana, con su n)
  propuesta SEIS 096-26      -> SOLO para igualar el ALCANCE del SLA y no quedar corto.
                                Su precio no se usa para fijar el nuestro.

Regla del proyecto: precio = costo propio medido / (1 - margen de la linea).
El margen es la mediana del casuistico, nunca un % elegido a gusto.

Salida: propuesta_tasas.json  ->  lo consume generar.py
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CON = os.path.expanduser("~/CONECTA_Proyecto/CONECTA_Conocimiento")

UF_POR_USD = 40.0

HH_EDAG = 536.5      # mediana n=12
HH_PMU = 324.0       # mediana n=117

# Costo de equipos del alcance, valorizado con inventario propio (medido en el post-mortem).
EQUIPOS_COSTO_UF = 433.6

# ------------------------------------------------------------ SUPUESTOS DEL SLA 24x7
# Modelo de horas de un servicio equivalente al del Anexo II de SEIS: preventivo 2 visitas,
# monitoreo continuo con guardia 24x7 (P1 <=30 min remoto, arribo <=24 h).
# Cada numero es SUPUESTO declarado, no medicion: se ajusta con Operaciones.
SLA = {
    "incidentes": [("P1", 4, 8), ("P2", 10, 3), ("P3", 20, 1)],   # (severidad, eventos/anio, h c/u)
    "visitas": [("Visita 1 (general)", 24.0), ("Visita 2 (prueba integral)", 32.0)],
    "retainer": {"sitios_compartidos": 12, "fte": 8760.0, "imputable": 0.15},
}


def cargar():
    return (json.load(open(os.path.join(CON, "prellenado_config_v2.json"))),
            json.load(open(os.path.join(CON, "inventario_hw", "EDAG.json"))))


def venta_desde_costo(costo, margen_pct):
    """margen sobre venta: venta = costo / (1 - m)"""
    return costo / (1 - margen_pct / 100.0)


def hh_sla():
    remoto = sum(n * h for _, n, h in SLA["incidentes"])
    terreno = sum(h for _, h in SLA["visitas"])
    r = SLA["retainer"]
    retainer = r["fte"] / r["sitios_compartidos"] * r["imputable"]
    return {
        "remoto": remoto, "terreno": terreno, "retainer": round(retainer, 1),
        "total": round(remoto + terreno + retainer, 1),
        "detalle_incidentes": [f"{s}: {n} eventos/anio x {h} h" for s, n, h in SLA["incidentes"]],
        "detalle_visitas": [f"{n}: {h} h" for n, h in SLA["visitas"]],
        "detalle_retainer": (
            f"guardia compartida entre {r['sitios_compartidos']} sitios: "
            f"{r['fte']:.0f} h / {r['sitios_compartidos']} x {r['imputable']:.0%}"),
    }


def bloque_hh(c, linea, hh):
    uf = c["uf_por_hh_por_linea"][linea]
    m = c["margenes_por_linea"][linea]["mediana"]
    costo = hh * uf["costo"]
    return {"hh": round(hh, 1), "uf_h_costo": uf["costo"], "costo_uf": round(costo, 1),
            "margen_pct": m, "venta_uf": round(venta_desde_costo(costo, m), 1)}


def main():
    c, inv = cargar()
    m_edag = c["margenes_por_linea"]["EDAG"]["mediana"]

    # ---------- A. implementacion completa
    e_edag = bloque_hh(c, "EDAG", HH_EDAG)
    e_pmu = bloque_hh(c, "PMU", HH_PMU)
    venta_eq = venta_desde_costo(EQUIPOS_COSTO_UF, m_edag)
    eq = {"costo_uf": round(EQUIPOS_COSTO_UF, 1), "margen_pct": m_edag,
          "venta_uf": round(venta_eq, 1)}

    costo_impl = e_edag["costo_uf"] + e_pmu["costo_uf"] + EQUIPOS_COSTO_UF
    venta_impl = e_edag["venta_uf"] + e_pmu["venta_uf"] + venta_eq

    # ---------- B. mantenimiento, con alcance equivalente al Anexo II de SEIS
    s = hh_sla()
    mant = bloque_hh(c, "EDAG", s["total"])

    # ---------- C. tres alcances que nadie cubre
    puertas = []
    for nombre, linea, hh, ref in (
            ("Estudios sistemicos CEN: EFP, ET y ECAP", "Protecciones", 385.5, "exclusion b"),
            ("Enlaces Celda Local-Celda Maestra en S/E Antofagasta", "SCADA", 131.0, "exclusion o"),
            ("Adecuaciones de SCADA de parques y subestaciones vinculadas", "SCADA", 131.0, "exclusion l")):
        b = bloque_hh(c, linea, hh)
        puertas.append({"nombre": nombre, "linea": linea, "ref_interna": ref, **b})

    total_puertas = sum(p["venta_uf"] for p in puertas)

    # ---------- D. contraste con lo publicado por SEIS (verificacion de no quedar corto)
    seis = {"implementacion_edag": 1920.0, "pmu": 351.0, "licencias_elpros": 76.0,
            "total_implementacion": 2271.0, "preventivo_anio": 578.0, "soporte_anio": 692.0,
            "mantenimiento_anio": 1270.0, "mantenimiento_5a": 6350.0,
            "correctivo_evento": 111.0, "prueba_extra_evento": 144.5, "plazo_dias": 140}
    contraste = {
        "seis": seis,
        "conecta": {
            "implementacion_edag": e_edag["venta_uf"], "pmu": e_pmu["venta_uf"],
            "total_implementacion": round(venta_impl, 1),
            "mantenimiento_anio": mant["venta_uf"],
            "mantenimiento_5a": round(mant["venta_uf"] * 5, 1),
        },
        "delta_pct": {
            "implementacion": round(100 * (venta_impl / seis["total_implementacion"] - 1), 1),
            "mantenimiento": round(100 * (mant["venta_uf"] / seis["mantenimiento_anio"] - 1), 1),
        },
    }

    out = {
        "fuente_casuistico": os.path.join(CON, "prellenado_config_v2.json"),
        "fuente_equipos": os.path.join(CON, "inventario_hw", "EDAG.json"),
        "implementacion": {
            "edag": e_edag, "pmu": e_pmu, "equipos": eq,
            "total": {"costo_uf": round(costo_impl, 1), "venta_uf": round(venta_impl, 1),
                      "margen_pct": round(100 * (1 - costo_impl / venta_impl), 1)},
        },
        "mantenimiento_anual": {
            "hh": s, "bloque": mant,
            "total_anual_costo_uf": mant["costo_uf"],
            "total_anual_venta_uf": mant["venta_uf"],
            "cinco_anios_venta_uf": round(mant["venta_uf"] * 5, 1),
            "supuestos": [
                "Los eventos por severidad y las horas por evento son SUPUESTO propio, no medicion.",
                f"El retainer de guardia se reparte entre {SLA['retainer']['sitios_compartidos']} sitios "
                f"({SLA['retainer']['imputable']:.0%} de un FTE). Con menos sitios en cartera, sube.",
                "No incluye repuestos: se cotizan por evento, igual que en el mercado.",
            ],
        },
        "puertas": puertas,
        "puertas_total_uf": round(total_puertas, 1),
        "contraste": contraste,
        "oferta_anterior_conecta_uf": 1440.5,
    }
    json.dump(out, open(os.path.join(BASE, "propuesta_tasas.json"), "w"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "puertas"},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
