"""Verifica la propuesta Santa Isabel contra los datos de origen.

Recalcula cada cifra desde el casuistico y comprueba que el HTML publicado la contenga.
Un numero inventado tiene que hacer fallar este archivo.

Ademas controla dos candados:
  - el documento del cliente NO delata la fuente interna (carta, competidor, sus montos)
  - el SLA tiene horas suficientes para el 24x7 que promete

    python3 verificar.py      # exit 0 si todo cuadra
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
TASAS = os.path.join(BASE, "propuesta_tasas.json")
HTML = os.path.join(BASE, "propuesta_santa_isabel.html")
CASU = os.path.expanduser("~/CONECTA_Proyecto/CONECTA_Conocimiento/prellenado_config_v2.json")

# lo que el documento del cliente NO puede contener
PROHIBIDOS = ["08985", "seis", "seisnrg", "096-26", "adjudic", "post-mortem", "postmortem",
              "competidor", "1.270", "2.271", "6.350", "1.920", "578 uf", "692 uf",
              "prellenado_config", "inventario_hw", "punto 11", "literal ("]

FALLOS = []
CHECKS = [0]


def chk(nombre, cond, detalle=""):
    CHECKS[0] += 1
    if not cond:
        FALLOS.append(f"{nombre} {detalle}")


def uf(v):
    return f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    d = json.load(open(TASAS))
    c = json.load(open(CASU))
    h = open(HTML, encoding="utf-8").read()

    # --- 1. aritmetica recalculada desde el casuistico (no leida del json)
    for linea, hh, k in (("EDAG", 536.5, "edag"), ("PMU", 324.0, "pmu")):
        costo = hh * c["uf_por_hh_por_linea"][linea]["costo"]
        m = c["margenes_por_linea"][linea]["mediana"]
        chk(f"costo_{k}", abs(d["implementacion"][k]["costo_uf"] - costo) < 0.15,
            f"({d['implementacion'][k]['costo_uf']} vs {costo:.1f})")
        chk(f"venta_{k}", abs(d["implementacion"][k]["venta_uf"] - costo / (1 - m / 100)) < 0.15)
        chk(f"margen_{k}", d["implementacion"][k]["margen_pct"] == m)

    i = d["implementacion"]
    suma_costo = i["edag"]["costo_uf"] + i["pmu"]["costo_uf"] + i["equipos"]["costo_uf"]
    suma_venta = i["edag"]["venta_uf"] + i["pmu"]["venta_uf"] + i["equipos"]["venta_uf"]
    chk("total_costo_suma", abs(i["total"]["costo_uf"] - suma_costo) < 0.2)
    chk("total_venta_suma", abs(i["total"]["venta_uf"] - suma_venta) < 0.2)
    chk("margen_total_cuadra",
        abs(i["total"]["margen_pct"] - 100 * (1 - suma_costo / suma_venta)) < 0.2)

    # --- 2. el SLA: la HH total es la suma de sus tres componentes
    ma = d["mantenimiento_anual"]
    hh = ma["hh"]
    chk("sla_suma", abs(hh["total"] - (hh["remoto"] + hh["terreno"] + hh["retainer"])) < 0.2,
        f"({hh['total']} vs {hh['remoto'] + hh['terreno'] + hh['retainer']:.1f})")

    # --- 3. el SLA alcanza para el 24x7 que se promete
    # un servicio con guardia permanente y 2 visitas con prueba integral no baja de 200 h/anio
    chk("sla_suficiente_para_24x7", hh["total"] >= 200, f"({hh['total']} h)")

    # --- 4. mantenimiento y puertas cuadran
    chk("mant_venta = bloque", ma["total_anual_venta_uf"] == ma["bloque"]["venta_uf"])
    chk("mant_5a", abs(ma["cinco_anios_venta_uf"] - ma["total_anual_venta_uf"] * 5) < 0.5)
    tp = sum(p["venta_uf"] for p in d["puertas"])
    chk("puertas_suma", abs(d["puertas_total_uf"] - tp) < 0.2)
    chk("puertas_son_3", len(d["puertas"]) == 3)

    # --- 5. CADA cifra publicada existe en el HTML
    cifras = {uf(i["total"]["venta_uf"]), uf(ma["total_anual_venta_uf"]),
              uf(ma["cinco_anios_venta_uf"]), uf(d["puertas_total_uf"])}
    for v in cifras:
        chk(f"cifra {v} en HTML", v in h, "(no aparece)")

    # --- 6. no huerfanos: toda cifra del HTML se explica con el json o es una suma derivada
    valores = set()

    def recolectar(o):
        if isinstance(o, dict):
            for v in o.values():
                recolectar(v)
        elif isinstance(o, list):
            for v in o:
                recolectar(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            valores.add(round(float(o), 1))
    recolectar(d)
    valores |= {
        round(d["puertas_total_uf"] + ma["total_anual_venta_uf"], 1),
        round(i["total"]["venta_uf"] + ma["total_anual_venta_uf"] + d["puertas_total_uf"], 1),
        round(i["total"]["venta_uf"] + ma["cinco_anios_venta_uf"], 1),
    }
    huerfanos = []
    for mch in re.finditer(r"(\d{1,3}(?:\.\d{3})*,\d)", h):
        txt = mch.group(1)
        val = float(txt.replace(".", "").replace(",", "."))
        if not any(abs(val - v) < 0.15 for v in valores):
            huerfanos.append(txt)
    chk("sin cifras huerfanas", not huerfanos, f"({sorted(set(huerfanos))[:6]})")

    # --- 7. el documento NO delata la fuente interna
    filtrados = [p for p in PROHIBIDOS if p in h.lower()]
    chk("no delata la fuente interna", not filtrados, f"(aparece: {filtrados})")

    # --- 8. pero si dice lo que el cliente necesita
    for n in ("TSGF", "Santa Isabel", "24×7", "P1", "Supuestos declarados", "PDCE-ZN",
              "120 días", "sin IVA"):
        chk(f"incluye '{n}'", n.lower() in h.lower(), "(falta)")

    # --- 9. integridad del HTML
    chk("cierra html", h.rstrip().endswith("</html>"))
    chk("tablas balanceadas", h.count("<table>") == h.count("</table>"))
    chk("divs balanceados", h.count("<div") == h.count("</div>"))
    chk("sin placeholder", "{{" not in h and "None" not in h)
    chk("sin NaN", "NaN" not in h)
    chk("sin montos CLP", "CLP" not in h)

    if FALLOS:
        print(f"FALLA: {len(FALLOS)} chequeo(s) de {CHECKS[0]}")
        for f in FALLOS:
            print("  -", f)
        return 1
    print(f"OK: {CHECKS[0]} chequeos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
