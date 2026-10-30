#!/usr/bin/env python3
"""Set de licitación SSCC para ContourGlobal — en Word, con los logos CONECTA.

Reutiliza la maquinaria de estilo de `preguntas_docx.py` (bandas, logos, tablas
con filete, encabezado de tres casillas, pie con campos): la importa, no la copia.

Lee data/licitacion_sscc.json. Salida: out/Licitacion_SSCC_ContourGlobal.docx
Uso: python licitacion_docx.py
"""
import json
import os
import pathlib
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path, out as out_path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import preguntas_docx as B
from preguntas_docx import (AZUL, AZUL_TEXTO, GRIS, H_AZUL_OSCURO, H_CELESTE,
                            ORIGEN_ESTILO, alto_de_imagen, banda, configurar,
                            logo_en_banda, pie_de_tabla, sin_bordes,
                            tabla_datos, texto, titulo)

D = json.load(open(data_path("licitacion_sscc.json")))
CTX, UF = D["ctx"], D["uf"]
LOGO = pathlib.Path(os.path.expanduser("~/Downloads/LOGOS CONECTA 2026"))
CENTRAR = WD_ALIGN_PARAGRAPH.CENTER


# --------------------------------------------------------------------------- #
def encabezado(seccion):
    enc = seccion.header
    enc.is_linked_to_previous = False
    for p in list(enc.paragraphs):
        p._element.getparent().remove(p._element)
    t = enc.add_table(rows=1, cols=3, width=Cm(B.ANCHO_UTIL))
    anchos = [4.6, 8.0, 3.4]
    sin_bordes(t, anchos_cm=anchos)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, a in enumerate(anchos):
        c = t.rows[0].cells[i]
        c.width = Cm(a)
        B.borde_celda(c, top={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      left={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      right={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})
    c0, c1, c2 = t.rows[0].cells
    texto(c0.paragraphs[0], "MANDANTE", 7.5, False, GRIS, alineacion=CENTRAR, espacio_tras=1)
    texto(c0.add_paragraph(), "ContourGlobal Chile", 8.5, True, AZUL, alineacion=CENTRAR, espacio_tras=0)
    texto(c1.paragraphs[0], CTX["subtitulo"], 8, False, GRIS, mayusculas=True,
          alineacion=CENTRAR, espacio_tras=0)
    texto(c1.add_paragraph(), CTX["documento"], 8.5, True, AZUL, alineacion=CENTRAR, espacio_tras=0)
    texto(c1.add_paragraph(), f"{CTX['codigo']} · Rev. {CTX['revision']}", 7.5, False, GRIS,
          alineacion=CENTRAR, espacio_tras=0)
    texto(c2.paragraphs[0], "CONECTA", 8.5, True, AZUL, alineacion=CENTRAR, espacio_tras=0)
    texto(c2.add_paragraph(), "Ingeniería S.A.", 7.5, False, GRIS, alineacion=CENTRAR, espacio_tras=0)
    logo = LOGO / "Logo Principal.png"
    if logo.exists():
        par = c2.paragraphs[0]
        par.paragraph_format.space_after = Pt(2)
        par.add_run().add_picture(str(logo), width=Cm(2.6))


def pie(seccion):
    from preguntas_docx import borde_parrafo, campo, FUENTE
    f = seccion.footer
    f.is_linked_to_previous = False
    for p in list(f.paragraphs):
        p._element.getparent().remove(p._element)
    p = f.add_paragraph()
    p.alignment = CENTRAR
    p.paragraph_format.space_before = Pt(4)
    borde_parrafo(p, H_CELESTE, sz=12, espacio=4)
    texto(p, f"{CTX['codigo']} · Rev. {CTX['revision']}        Página ", 8, False, GRIS,
          alineacion=CENTRAR, espacio_tras=0)
    for instr in ("PAGE", "NUMPAGES"):
        r = campo(p, instr)
        r.font.size, r.font.name = Pt(8), FUENTE
        r.font.color.rgb = GRIS
        if instr == "PAGE":
            texto(p, " de ", 8, False, GRIS, alineacion=CENTRAR, espacio_tras=0)
    texto(p, f"        {CTX['fecha']}", 8, False, GRIS, alineacion=CENTRAR, espacio_tras=0)


def portada(doc):
    ancho = 3.4
    alto = max(alto_de_imagen(str(LOGO / "Logo Blanco.png"), ancho) + 0.5, 1.2)
    logo_en_banda(doc, H_AZUL_OSCURO, alto, ancho, "Blanco")
    banda(doc, H_CELESTE, 0.12)
    for _ in range(3):
        texto(doc.add_paragraph(), "", 10, espacio_tras=0)

    texto(doc.add_paragraph(), "LICITACIÓN", 11, True, GRIS, alineacion=CENTRAR, espacio_tras=2)
    texto(doc.add_paragraph(), "SERVICIOS COMPLEMENTARIOS", 11, False, GRIS,
          alineacion=CENTRAR, espacio_tras=24)
    texto(doc.add_paragraph(), "Cierre de los tres frentes abiertos", 24, True, AZUL,
          alineacion=CENTRAR, espacio_tras=10)
    texto(doc.add_paragraph(), "PMU → PDC  ·  Control de Tensión  ·  EDAG / ROCOF",
          13, True, AZUL_TEXTO, alineacion=CENTRAR, espacio_tras=8)
    texto(doc.add_paragraph(),
          "Lo que falta no es equipo: es la última milla", 11, False, GRIS,
          alineacion=CENTRAR, espacio_tras=22)
    texto(doc.add_paragraph(), f"{CTX['codigo']} · Rev. {CTX['revision']}",
          10.5, True, AZUL, alineacion=CENTRAR, espacio_tras=24)

    filas = [
        ("Mandante", "ContourGlobal Chile"),
        ("Activos", CTX["activos"]),
        ("Centro de Control", CTX["centro_control"]),
        ("Documento", CTX["documento"]),
        ("Código", CTX["codigo"]),
        ("Revisión", CTX["revision"]),
        ("Fecha de emisión", CTX["fecha"]),
        ("Oferente", CTX["oferente"]),
    ]
    t = doc.add_table(rows=len(filas), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    sin_bordes(t, anchos_cm=[4.6, 10.4])
    for i, (k, v) in enumerate(filas):
        c0, c1 = t.rows[i].cells
        c0.width, c1.width = Cm(4.6), Cm(10.4)
        texto(c0.paragraphs[0], k, 9, False, GRIS, espacio_tras=3)
        texto(c1.paragraphs[0], v, 9, True, AZUL_TEXTO, espacio_tras=3)
        B.borde_celda(c0, bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})
        B.borde_celda(c1, bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})

    texto(doc.add_paragraph(), "", 8, espacio_tras=2)
    texto(doc.add_paragraph(), "Control de revisiones", 10.5, True, AZUL, espacio_tras=4)
    tabla_datos(doc, ["Rev.", "Fecha", "Descripción", "Elaboró", "Revisó", "Aprobó"],
                [[CTX["revision"], "30-10-2026", "Emisión para licitación", "—", "—", "—"]],
                [1.3, 2.2, 5.9, 3.2, 1.5, 1.5], centro_cols=(0, 1, 4, 5))
    texto(doc.add_paragraph(), "", 8, espacio_tras=0)
    banda(doc, H_CELESTE, 0.12)
    banda(doc, H_AZUL_OSCURO, 0.45)
    doc.add_page_break()


# --------------------------------------------------------------------------- #
def main():
    doc = Document()
    configurar(doc)
    encabezado(doc.sections[0])
    pie(doc.sections[0])
    portada(doc)

    # 1. Objeto
    titulo(doc, "1", "Objeto de la licitación")
    texto(doc.add_paragraph(),
          "Contratar el cierre técnico de los tres frentes de Servicios Complementarios que "
          "permanecen abiertos en las instalaciones de ContourGlobal Chile ante el Coordinador "
          "Eléctrico Nacional: la puesta en servicio del canal PMU hacia el PDC, la reposición de "
          "las pruebas de Control de Tensión observadas y la consolidación del expediente EDAG/ROCOF.",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(),
          "La adjudicación comprende las actividades de integración, ensayo, gestión con terceros y "
          "documentación necesarias para que cada frente quede cerrado y aceptado, no reprogramado. "
          "El oferente debe declarar en su oferta toda dependencia de terceros, acceso, ventana de "
          "intervención o decisión del Mandante que pueda afectar el plazo.", 10,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    # 2. El punto de partida — el precedente
    titulo(doc, "2", "El punto de partida")
    P = D["precedente"]
    texto(doc.add_paragraph(),
          "Las instalaciones cuentan con la inversión de medición y control ya realizada. Lo que no "
          "se ha logrado cerrar es la integración. La consecuencia está descrita por el propio "
          "Coordinador en la carta " + P["carta"] + ":", 10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    tabla_datos(doc, ["Cita del Coordinador"], [[P["cita"]]], [16.0])
    texto(doc.add_paragraph(), P["lectura"], 10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(), P["conclusion"], 10, True, AZUL,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    # 3. Inventario
    titulo(doc, "3", "Inventario de medición existente")
    texto(doc.add_paragraph(),
          "Leído de los unilineales del expediente, no supuesto. El diagnóstico lo verifica contra "
          "terreno; si algo difiere, se informa antes de intervenir.", 9.5, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    pie_de_tabla(doc, 1, "Equipamiento declarado por instalación.")
    tabla_datos(doc, ["Instalación", "Plano", "Equipos declarados", "Observación"],
                [[i["instalacion"], i["plano"], i["equipos"], i["observacion"]]
                 for i in D["inventario"]], [3.4, 3.8, 4.6, 4.2])

    # 4. Los tres frentes
    titulo(doc, "4", "Los tres frentes abiertos")
    texto(doc.add_paragraph(),
          "Ninguno de los tres se origina en falta de equipamiento. Los tres se originan en "
          "integración, ventanas y terceros que no responden.", 10, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    n = 1
    for f in D["frentes"]:
        titulo(doc, f"4.{n}", f["nombre"], nivel=2)
        pie_de_tabla(doc, n + 1, f"{f['id']} — estado y alcance del cierre.")
        tabla_datos(doc, ["Aspecto", "Situación"], [
            ["Estado actual", f["estado"]],
            ["Evidencia", f["evidencia"]],
            ["Causa", f["causa"]],
            ["Lo que NO es", f["no_es"]],
            ["Lo que CONECTA aporta", f["conecta_aporta"]],
            ["Hito de cierre", f["hito"]],
            ["Plazo propuesto", f["plazo"]],
            ["Riesgo declarado", f["riesgo"]],
        ], [4.2, 11.8], entera_en_una_pagina=True)
        n += 1

    # 5. Arquitectura
    titulo(doc, "5", "Arquitectura de la solución")
    texto(doc.add_paragraph(),
          "La arquitectura distingue tres cosas que hasta ahora se han tratado como una: lo que ya "
          "está instalado y no se cotiza, lo que falta implementar, y el trabajo de integración que "
          "es el servicio en sí. La figura siguiente lo muestra en ese orden.", 10,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    svg_png = out_path("licitacion_arquitectura.png")
    if os.path.exists(svg_png):
        # La figura tiene 14 cajas con texto tecnico: a 16 cm queda ilegible.
        # Va en una seccion APAISADA a pagina completa y el cuerpo sigue en vertical.
        from docx.enum.section import WD_ORIENT, WD_SECTION
        ap = doc.add_section(WD_SECTION.NEW_PAGE)
        ap.orientation = WD_ORIENT.LANDSCAPE
        ap.page_width, ap.page_height = Cm(29.7), Cm(21.0)
        ap.left_margin = ap.right_margin = Cm(1.6)
        ap.top_margin, ap.bottom_margin = Cm(1.8), Cm(1.6)
        doc.add_picture(svg_png, width=Cm(29.7 - 3.2))
        texto(doc.add_paragraph(),
              "Figura 1 — Los tres frentes sobre la arquitectura: arriba lo instalado (gris, no se "
              "cotiza), al centro la última milla (azul, se implementa), abajo el resultado.",
              9, False, GRIS, alineacion=CENTRAR, espacio_tras=0)
        # volver a vertical para el resto del documento
        v = doc.add_section(WD_SECTION.NEW_PAGE)
        v.orientation = WD_ORIENT.PORTRAIT
        v.page_width, v.page_height = Cm(21.0), Cm(29.7)
        v.left_margin = v.right_margin = Cm(B.MARGENES["izq"])
        v.top_margin, v.bottom_margin = Cm(B.MARGENES["sup"]), Cm(B.MARGENES["inf"])
        encabezado(v)
        pie(ap)
        pie(v)

    titulo(doc, "5.1", "Detalle por capa", nivel=2)
    m = 1
    for capa in D["arquitectura"]:
        texto(doc.add_paragraph(), capa["capa"], 10.5, True, AZUL, espacio_tras=1)
        texto(doc.add_paragraph(), capa["funcion"], 9.5, False, GRIS, espacio_tras=3)
        pie_de_tabla(doc, 4 + m, f"{capa['capa']} — {len(capa['equipos'])} componentes.")
        tabla_datos(doc, ["Tag", "Componente", "Función"], [
            [e["tag"], f"{e['modelo']}", e["funcion"]] for e in capa["equipos"]],
            [3.0, 4.6, 8.4])
        m += 1

    # 6. Equipos y costos
    titulo(doc, "6", "Equipos y origen de los costos")
    texto(doc.add_paragraph(),
          "Cada precio declara su calidad de dato. Los marcados MEDIDO vienen de BOMs reales con su "
          "cantidad de muestras; los marcados REFERENCIA no tienen tarifa del distribuidor y deben "
          "confirmarse antes de ofertar.", 9.5, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    pie_de_tabla(doc, 8, "Equipos a suministrar, con calidad de dato del precio.")
    tabla_datos(doc, ["Tag", "Equipo", "Cant.", "USD unit.", "Calidad", "Origen"],
                [[e["tag"], e["modelo"], str(e["cant"]), f"{e['usd']:,.0f}".replace(",", "."),
                  f"{e['fuente']} (n={e['n']})" if e["n"] else e["fuente"], e["nota"]]
                 for e in D["equipos"]], [2.4, 3.6, 1.1, 1.8, 2.4, 4.7], centro_cols=(2, 3))
    costo = sum(e["cant"] * e["usd"] for e in D["equipos"])

    def cl(numero, dec=0):
        """Formato es-CL: miles con punto, decimales con coma."""
        return (f"{numero:,.{dec}f}".replace(",", "\x00")
                .replace(".", ",").replace("\x00", "."))

    texto(doc.add_paragraph(),
          f"Costo de equipos: USD {cl(costo)} ≈ UF {cl(costo / UF['uf_usd'], 1)} "
          f"(UF/USD = {UF['uf_usd']:.0f}). Es costo de partida, no precio de venta.",
          9.5, True, AZUL, alineacion=WD_ALIGN_PARAGRAPH.RIGHT)

    # 7. Servicios de ingeniería
    titulo(doc, "7", "Servicios de ingeniería")
    S = D["servicios"]
    hh = sum(s["hh"] for s in S)
    texto(doc.add_paragraph(),
          f"{hh:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
          + " HH de ingeniería, valorizadas sobre la casuística de CONECTA. La fila de "
          "ensayos en terreno tiene muestra baja y así se declara.",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    pie_de_tabla(doc, 9, "Servicios de ingeniería y su fiabilidad.")
    tabla_datos(doc, ["Servicio", "Base", "HH", "Venta UF", "Fiabilidad"],
                [[s["nombre"], s["base"], f"{s['hh']:.1f}".replace(".", ","),
                  f"{s['venta_uf']:.1f}".replace(".", ","), s["fiable"]] for s in S],
                [4.4, 6.0, 1.5, 2.0, 2.1], centro_cols=(2, 3, 4))

    # 8. Entregables
    titulo(doc, "8", "Entregables y criterios de aceptación")
    pie_de_tabla(doc, 10, "Entregables del servicio, con su criterio de aceptación.")
    tabla_datos(doc, ["N°", "Entregable", "Criterio de aceptación", "Contenido mínimo", "Frente"],
                [[e["n"], e["entregable"], e["aceptacion"], e["contenido"], e["frente"]]
                 for e in D["entregables"]], [1.0, 3.4, 3.4, 6.2, 2.0], centro_cols=(0,))

    # 9. Riesgos
    titulo(doc, "9", "Registro de riesgos")
    pie_de_tabla(doc, 11, "Riesgos declarados y su mitigación.")
    tabla_datos(doc, ["Riesgo", "Impacto", "Efecto", "Mitigación"],
                [[r["riesgo"], r["impacto"], r["efecto"], r["mitigacion"]] for r in D["riesgos"]],
                [4.4, 1.7, 3.7, 6.2], centro_cols=(1,))

    # 10. Fuentes
    titulo(doc, "10", "Fuentes")
    for f in D["fuentes"]:
        texto(doc.add_paragraph(), f"· {f}", 9, False, GRIS, espacio_tras=2)

    texto(doc.add_paragraph(), "", 8, espacio_tras=0)
    texto(doc.add_paragraph(), "CONECTA Ingeniería S.A.", 10, True, AZUL)

    dest = out_path("Licitacion_SSCC_ContourGlobal.docx")
    doc.save(dest)
    print("OK ->", dest, "|", os.path.getsize(dest), "bytes")
    print("estilo:", ORIGEN_ESTILO)


if __name__ == "__main__":
    main()
