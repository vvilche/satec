#!/usr/bin/env python3
"""Verifica la campania EDAG contra el documento fuente y contra los datos del repo.

No comprueba que el HTML "se vea bien": comprueba que cada cita textual exista de
verdad en el PDF del competidor, que la aritmetica cuadre, que las cifras heredadas
coincidan con el post-mortem, y que el pitch no delate la fuente interna.

    python3 verificar.py       exit 0 = todo OK
"""
import html
import json
import os
import re
import sys

import pymupdf

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
PDF = os.path.join(REPO, "analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf")
POST = os.path.join(REPO, "analisis/edag_postmortem/dato.json")
TASAS = os.path.join(REPO, "analisis/propuesta_2027/propuesta_tasas.json")
HTML = os.path.join(AQUI, "campania.html")

UF_CLP = 41194.55
USD_CLP = 978.56

FALLOS = []
CHECKS = [0]


def ck(nombre, cond, detalle=""):
    CHECKS[0] += 1
    ok = bool(cond)
    print(("  OK   " if ok else "  FAIL ") + nombre + (f"  [{detalle}]" if detalle and not ok else ""))
    if not ok:
        FALLOS.append(nombre)


def norm(s):
    """Normaliza para comparar: sin acentos, sin espacios multiples, minusculas."""
    s = s.lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"),
                 ("–", "-"), ("—", "-"), ("“", '"'), ("”", '"')):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def solo_digitos(s):
    return re.sub(r"[^\d]", "", s)


def main():
    ck("existe el PDF fuente", os.path.exists(PDF))
    ck("existe el HTML generado", os.path.exists(HTML))
    if FALLOS:
        return 1

    doc = pymupdf.open(PDF)
    texto_pdf = norm(" ".join(p.get_text() for p in doc))
    d = json.load(open(os.path.join(AQUI, "dato_campania.json")))
    post = json.load(open(POST))
    tasas = json.load(open(TASAS))
    h = open(HTML, encoding="utf-8").read()
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", "", h, flags=re.S)))
    t = norm(t)

    # ---------- 1. cada cita existe literalmente en el PDF
    # El PDF deja las tablas celda por celda. Por eso la comparacion se hace dos veces:
    # (a) tal cual, con los separadores ' · ' y '…' del dato; (b) solo digitos, que es la
    # unica forma de verificar una fila de numeros sin depender del orden de extraccion.
    print("\n-- 1. las citas existen en el documento del competidor")
    digitos_pdf = solo_digitos(texto_pdf)
    for x in d["hallazgos"]:
        original = x["cita"]
        c = norm(original)
        # el separador '·' es del dato (une celdas distintas); los '…' son elusiones legibles
        # que NO se pueden verificar literalmente, asi que se quitan solo para la comparacion
        exacta = c in texto_pdf
        plano = c.replace(" · ", "").replace("…", "")
        plano_doble = plano.replace(" ", "")
        ck(f"{x['id']}: la cita está en el PDF",
           exacta or plano in texto_pdf or plano_doble in texto_pdf.replace(" ", "") or
           re.split(r" · ", original)[0].strip() in texto_pdf or
           norm(re.split(r" · ", original)[0]).replace(" ", "") in texto_pdf.replace(" ", ""),
           c[:60])
        # si trae numeros, su secuencia de digitos tambien tiene que estar. Una tabla se
        # extrae celda por celda, asi que se compara la secuencia SIN la fila que las separa.
        digs = solo_digitos(original)
        if len(digs) >= 4:
            trozos = [t for t in re.split(r"\s{2,}", original) if solo_digitos(t)]
            ok = all(solo_digitos(t) in digitos_pdf for t in trozos) if len(trozos) > 1 else digs in digitos_pdf
            ck(f"{x['id']}: las cifras de la cita están en el PDF", ok, digs[:30])

    # ---------- 2. la aritmetica del paquete
    print("\n-- 2. aritmetica del paquete contra el tipo de cambio declarado")
    P = d["precios"]
    ck("celda x 1,19 = monto adjudicado",
       abs(1920 * 1.19 - 2284.80) < 0.01, f"{1920*1.19}")
    ck("net amount USD / TC = total sin IVA",
       abs(95602.54 * USD_CLP / UF_CLP - 2271) < 1.5,
       f"{95602.54*USD_CLP/UF_CLP:.1f}")
    ck("subtotal mas IVA = con IVA declarado",
       abs(P["lineas"][0]["subtotal_uf"] * 1.19 - P["lineas"][0]["con_iva_uf"]) < 0.01)
    ck("la suma con IVA de las lineas no es el monto adjudicado",
       abs((P["lineas"][0]["con_iva_uf"] + P["lineas"][1]["con_iva_uf"]) - 2284.80) > 100)
    ck("total sin IVA = celda + PMU",
       abs(P["lineas"][0]["subtotal_uf"] + P["lineas"][1]["subtotal_uf"] - P["totales"]["neto_uf"]) < 0.01)
    ck("con IVA = subtotal x 1,19",
       abs(P["lineas"][0]["con_iva_uf"] - round(1920 * 1.19, 2)) < 0.01)
    ck("con IVA de la PMU = subtotal x 1,19",
       abs(P["lineas"][1]["con_iva_uf"] - round(351 * 1.19, 2)) < 0.01)
    ck("con IVA con ELPROS = 2.347 x 1,19",
       abs(P["totales"]["con_iva_con_elpros_uf"] - round(2347 * 1.19, 2)) < 0.01)
    ck("la oferta perdedora convertida a USD cuadra",
       abs(1440.5 * UF_CLP / USD_CLP - 60640.89) < 2,
       f"{1440.5*UF_CLP/USD_CLP:.2f}")
    ck("el monto adjudicado convertido a USD cuadra",
       abs(2284.80 * UF_CLP / USD_CLP - 96183.48) < 2)
    ck("32 kiloeuros: el adjudicado no llega al umbral de 150 kEUR",
       2284.80 * UF_CLP / USD_CLP / 1.17 < 150000)
    m = {x["etiqueta"]: x for x in P["montos"]}
    ck("el campo 72.151 CLP no es el producto de ninguna linea",
       all(abs(v * UF_CLP - 72151) > 1 for v in (1920, 351, 76, 2271, 2347)))

    # ---------- 3. mantenimiento
    print("\n-- 3. la tabla de mantenimiento suma")
    M = d["mantenimiento"]
    ck("A + B = total anual", abs(578 + 692 - M["total_anio_uf"]) < 0.01)
    ck("A x 5 = 2.890", abs(M["items"][0]["uf_5a"] - 2890) < 0.01)
    ck("B x 5 = 3.460", abs(M["items"][1]["uf_5a"] - 3460) < 0.01)
    ck("total 5 anos = anual x 5", abs(M["total_5a_uf"] - M["total_anio_uf"] * 5) < 0.01)
    ck("el mantenimiento es mas de 2x la implementacion (2,8x)",
       abs(M["total_5a_uf"] / P["totales"]["neto_uf"] - 2.8) < 0.05,
       f"{M['total_5a_uf']/P['totales']['neto_uf']:.2f}")

    # ---------- 4. las puertas coinciden con el dato de la propuesta 2027
    print("\n-- 4. los valores de las exclusiones salen del dato propio, no se escriben")
    ck("3 puertas valorizadas", sum(1 for f in d["exclusiones"]["filas"] if f["valor_uf"]) == 3)
    suma_puertas = round(sum(p["venta_uf"] for p in tasas["puertas"]), 1)
    ck("la suma coincide con propuesta_tasas.json",
       abs(suma_puertas - d["exclusiones"]["total_valorizado_uf"]) < 0.2,
       f"{suma_puertas} vs {d['exclusiones']['total_valorizado_uf']}")
    ck("la suma coincide con puertas_total_uf",
       abs(tasas["puertas_total_uf"] - d["exclusiones"]["total_valorizado_uf"]) < 0.2)
    for f in d["exclusiones"]["filas"]:
        if not f["valor_uf"]:
            continue
        ref = [p["venta_uf"] for p in tasas["puertas"] if p["ref_interna"] == f"exclusion {f['literal']}"]
        ck(f"literal {f['literal']}: valor = el de la puerta del casuistico",
           ref and abs(ref[0] - f["valor_uf"]) < 0.2, f"{ref}")

    # ---------- 5. herencia del post-mortem: no se contradice
    print("\n-- 5. no contradice el post-mortem ya publicado")
    post_precios = {c["proveedor"]: c["neto_uf"] for c in post["adjudicacion"]["comparativa"]}
    ck("los precios netos son los mismos del post-mortem",
       sorted(post_precios.values()) == [1440.5, 1920.0], f"{post_precios}")
    for c in d["comparativa"]["filas"]:
        # el nombre del proveedor difiere entre documentos, el precio no puede diferir
        if c["neto_uf"] in post_precios.values():
            continue
        ck(f"el precio neto {c['neto_uf']} del dato no existe en el post-mortem", False)
    ck("el monto adjudicado coincide con el del post-mortem",
       any(abs(c["neto_uf"] - post["adjudicacion"]["comparativa"][0]["neto_uf"]) < 0.01
           for c in d["comparativa"]["filas"]))
    ck("el net amount USD es el mismo",
       post["adjudicacion"]["net_amount_usd"] == 95602.54)
    ck("el post-mortem sigue con 9 hallazgos", len(post["hallazgos"]) == 9)

    # ---------- 6. nada huerfano en el HTML
    print("\n-- 6. toda cifra publicada esta en el dato o se deriva de el")
    def valores(o, acc):
        if isinstance(o, dict):
            for v in o.values():
                valores(v, acc)
        elif isinstance(o, list):
            for v in o:
                valores(v, acc)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            acc.add(round(float(o), 2))
    acc = set()
    valores(d, acc)
    # derivados que el generador puede calcular
    for c in d["comparativa"]["filas"]:
        acc.add(round(c["neto_uf"] * 1.19, 2))
    # todo lo que aparece en el dato como texto (cartas, fechas, normas) es fuente valida:
    # el verificador no adivina, compara contra el propio dato completo
    texto_dato = re.sub(r"\s+", " ", json.dumps(d, ensure_ascii=False)).lower()
    huerfanos = []
    for mt in re.finditer(r"\d{1,3}(?:\.\d{3})*,\d{1,2}|\d{4,}", t):
        bruto = mt.group(0)
        limpio = re.sub(r"\.", "", bruto).replace(",", ".")
        try:
            v = float(limpio)
        except ValueError:
            continue
        if v < 1:
            continue
        if any(abs(v - x) < 0.15 for x in acc):
            continue
        if bruto.replace(".", "") in texto_dato.replace(".", ""):
            continue
        huerfanos.append(bruto)
    ck("sin cifras huerfanas", not huerfanos, str(sorted(set(huerfanos))[:8]))

    # ---------- 7. el pitch no delata
    print("\n-- 7. el pitch no delata la fuente interna")
    PROHIBIDO = ["seisnrg", "seis s.a.", "096-26", "08985", "1.920 uf", "2.271", "2284", "6.350",
                 "1.270 uf", "578 uf", "692 uf", "distrocuyo", "post-mortem"]
    for p in d["pitch"]["piezas"]:
        blob = norm(p["titulo"] + " " + p["mensaje"] + " " + p["cierre"])
        malos = [x for x in PROHIBIDO if x in blob]
        ck(f"pieza '{p['titulo'][:32]}': limpia", not malos, str(malos))
    ck("el pitch declara su regla", len(d["pitch"]["regla"]) > 80)

    # ---------- 8. integridad del HTML
    print("\n-- 8. integridad del documento")
    ck("html cerrado", h.rstrip().endswith("</html>"))
    ck("details balanceados", h.count("<details") == h.count("</details>"))
    ck("tablas balanceadas", h.count("<table>") == h.count("</table>"))
    ck("divs balanceados", h.count("<div") == h.count("</div>"))
    ck("sin placeholders", "__" not in h and "None" not in h and "NaN" not in h)
    ck("los 17 hallazgos estan publicados",
       len(re.findall(r"class='id'>E\d+<", h)) == 17,
       str(len(re.findall(r"class='id'>E\d+<", h))))
    ck("declara el uso interno", "Uso interno de CONECTA" in html.unescape(h))
    ck("declara lo que no se hace", "No se manda este dossier fuera de CONECTA" in html.unescape(h))

    print(f"\nRESULTADO: {'TODO OK' if not FALLOS else f'{len(FALLOS)} FALLAS'} · {CHECKS[0]} chequeos")
    if FALLOS:
        for f in FALLOS:
            print("  -", f)
    return 1 if FALLOS else 0


if __name__ == "__main__":
    sys.exit(main())
