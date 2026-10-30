#!/usr/bin/env python3
"""Documento de la Academia SSCC y el catálogo LEGO — Word CONECTA.

Dos productos separados, en un solo documento de consulta interna y de venta:
   Parte I   la academia (7 cursos, contenido educativo por pieza)
   Parte II  el catálogo LEGO (16 piezas, 7 sets)
   Parte III la arquitectura del servicio

Reutiliza la maquinaria de estilo de `preguntas_docx.py`: la importa, no la copia.

Uso: python academia_docx.py → out/Academia_y_Catalogo_SSCC.docx
"""
import json
import os
import pathlib
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path, out as out_path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import preguntas_docx as B
from preguntas_docx import (AZUL, AZUL_TEXTO, GRIS, H_AZUL_OSCURO, H_CELESTE,
                            ORIGEN_ESTILO, alto_de_imagen, banda, configurar,
                            logo_en_banda, pie_de_tabla, sin_bordes,
                            tabla_datos, texto, titulo)

ACA = json.load(open(data_path("academia_sscc.json")))
LEGO = json.load(open(data_path("lego_sscc.json")))
CONC = json.load(open(data_path("sscc_conceptos.json")))
LOGO = pathlib.Path(os.path.expanduser("~/Downloads/LOGOS CONECTA 2026"))
CENTRAR = WD_ALIGN_PARAGRAPH.CENTER
JUST = WD_ALIGN_PARAGRAPH.JUSTIFY

def cl(n):
    """Formato es-CL: miles con punto."""
    return f"{n:,}".replace(",", ".")


CTX = {
    "codigo": "CT-SSCC-ACA-001",
    "revision": "A",
    "fecha": "30 de octubre de 2026",
    "titulo": "Academia SSCC y catálogo de servicio",
    "subtitulo": "Cómo nos volvemos expertos y cómo se vende",
}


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
    texto(c0.paragraphs[0], "PRODUCTO", 7.5, False, GRIS, alineacion=CENTRAR, espacio_tras=1)
    texto(c0.add_paragraph(), "SSCC", 8.5, True, AZUL, alineacion=CENTRAR, espacio_tras=0)
    texto(c1.paragraphs[0], CTX["titulo"], 8, False, GRIS, mayusculas=True,
          alineacion=CENTRAR, espacio_tras=0)
    texto(c1.add_paragraph(), CTX["subtitulo"], 8.5, True, AZUL,
          alineacion=CENTRAR, espacio_tras=0)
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

    texto(doc.add_paragraph(), "SERVICIOS COMPLEMENTARIOS", 11, True, GRIS,
          alineacion=CENTRAR, espacio_tras=2)
    texto(doc.add_paragraph(), "Academia y catálogo de servicio", 11, False, GRIS,
          alineacion=CENTRAR, espacio_tras=22)
    texto(doc.add_paragraph(), "De saber a cobrar", 26, True, AZUL,
          alineacion=CENTRAR, espacio_tras=10)
    texto(doc.add_paragraph(),
          f"{len(ACA['cursos'])} cursos · {sum(len(c['modulos']) for c in ACA['cursos'])} módulos · "
          f"{len(LEGO['piezas'])} piezas · {len(LEGO['sets'])} sets",
          13, True, AZUL_TEXTO, alineacion=CENTRAR, espacio_tras=8)
    texto(doc.add_paragraph(),
          "La academia enseña. El catálogo resuelve. Se venden por separado.",
          11, False, GRIS, alineacion=CENTRAR, espacio_tras=22)

    filas = [
        ("Producto I", "Academia SSCC — contenido educativo"),
        ("Producto II", "Catálogo LEGO — piezas y sets contratables"),
        ("Base", f"{CONC['universo_sscc']} cartas SSCC del Coordinador, "
                 f"{CONC['empresas']} empresas"),
        ("Documento", CTX["titulo"]),
        ("Código", CTX["codigo"]),
        ("Revisión", CTX["revision"]),
        ("Fecha", CTX["fecha"]),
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

    texto(doc.add_paragraph(), "", 8, espacio_tras=0)
    banda(doc, H_CELESTE, 0.12)
    banda(doc, H_AZUL_OSCURO, 0.45)
    doc.add_page_break()


def main():
    doc = Document()
    configurar(doc)
    encabezado(doc.sections[0])
    pie(doc.sections[0])
    portada(doc)

    # ---------------------------------------------------------------- apertura
    titulo(doc, "0", "Para qué sirve este documento")
    texto(doc.add_paragraph(),
          "Hay dos preguntas distintas detrás de este trabajo. La primera es cómo "
          "CONECTA se vuelve experta en Servicios Complementarios y cómo demuestra "
          "esa experticia. La segunda es cómo esa experticia se convierte en algo "
          "que el cliente pueda comprar. Este documento resuelve las dos, y las "
          "mantiene separadas a propósito.", 10, alineacion=JUST)
    texto(doc.add_paragraph(),
          f"El producto I es la academia: {len(ACA['cursos'])} cursos que enseñan, pieza "
          f"por pieza, qué exige el Coordinador, qué evidencia cierra el requisito y "
          f"qué falla siempre. Se vende sola y no obliga a contratar nada más.", 10,
          alineacion=JUST)
    texto(doc.add_paragraph(),
          f"El producto II es el catálogo: {len(LEGO['piezas'])} piezas contratables y "
          f"{len(LEGO['sets'])} sets. Cada pieza se puede tomar sola, pero no se cotiza "
          f"sin diagnóstico: vender una pieza que el cliente no necesita es la forma "
          f"más rápida de perder la segunda reunión.", 10, alineacion=JUST)

    titulo(doc, "0.1", "La regla que hace que esto funcione", nivel=2)
    texto(doc.add_paragraph(),
          "Todo lo que se afirma en este documento lleva su fuente. No porque sea un "
          "ejercicio de estilo, sino porque el cliente técnico desarma la primera "
          "afirmación sin respaldo y con eso pierde credibilidad todo lo demás. Cada "
          "pieza y cada módulo declaran su sello:", 10, alineacion=JUST)
    pie_de_tabla(doc, 1, "Sellos de evidencia usados en todo el documento.")
    tabla_datos(doc, ["Sello", "Qué significa", "Cómo se reconoce"], [
        ["MEDIDO", "Hay carta del Coordinador, balance u otro registro oficial que lo respalda",
         "Se cita el correlativo (DE·····-··) o el archivo"],
        ["DEL CLIENTE", "Hay expediente del mandante que lo respalda",
         "Se cita el documento de bases o el informe"],
        ["SUPUESTO", "Es criterio de CONECTA, no dato verificable",
         "Se dice explícitamente que es criterio propio"],
    ], [2.6, 8.2, 5.2])

    texto(doc.add_paragraph(), "", 4, espacio_tras=0)
    texto(doc.add_paragraph(),
          f"La base medida son {CONC['universo_sscc']} cartas de Servicios Complementarios "
          f"del Coordinador, de {CONC['empresas']} empresas, en el universo de "
          f"{cl(CONC['universo_total'])} cartas de los últimos dos años. Y, para economía, el "
          f"balance definitivo de septiembre 2026 con el desempeño hora por hora.", 10,
          alineacion=JUST)

    # ---------------------------------------------------------- PARTE I
    doc.add_page_break()
    texto(doc.add_paragraph(), "PARTE I", 11, True, GRIS, alineacion=CENTRAR, espacio_tras=2)
    texto(doc.add_paragraph(), "La academia", 24, True, AZUL, alineacion=CENTRAR, espacio_tras=4)
    texto(doc.add_paragraph(),
          "Contenido educativo. Se vende solo, sin obligación de contratar el servicio.",
          10, False, GRIS, alineacion=CENTRAR, espacio_tras=16)

    texto(doc.add_paragraph(),
          "Cada curso está construido sobre la misma estructura: qué exige, qué "
          "evidencia lo cierra y qué falla siempre. El tercer punto es el que "
          "diferencia este material de cualquier curso de normativa: sale del modo "
          "de falla real, con el caso documentado.", 10, alineacion=JUST)

    n_tabla = 2
    for curso in ACA["cursos"]:
        titulo(doc, curso["id"], curso["nombre"], nivel=2)
        pie_de_tabla(doc, n_tabla, f"Ficha del curso {curso['id']}.")
        n_tabla += 1
        tabla_datos(doc, ["Aspecto", "Detalle"], [
            ["Público", curso["publico"]],
            ["Duración", curso["duracion"]],
            ["Objetivo", curso["objetivo"]],
            ["Cierre", curso["cierre"]],
        ], [3.6, 12.4])
        texto(doc.add_paragraph(), "", 4, espacio_tras=0)

        texto(doc.add_paragraph(), "Módulos", 10, True, AZUL, espacio_tras=2)
        for i, m in enumerate(curso["modulos"], 1):
            texto(doc.add_paragraph(), f"{i}. {m['titulo']}", 10, True, AZUL_TEXTO,
                  espacio_tras=1)
            texto(doc.add_paragraph(), m["idea"], 9.5, alineacion=JUST, espacio_tras=2)
            texto(doc.add_paragraph(), f"Evidencia: {m['evidencia']}", 8.5, False, GRIS,
                  alineacion=JUST, espacio_tras=2)
            texto(doc.add_paragraph(), f"Señal de que el cliente lo necesita: {m['senal']}",
                  8.5, False, GRIS, alineacion=JUST, espacio_tras=6)

    titulo(doc, "I.1", "Cómo se entrega", nivel=2)
    pie_de_tabla(doc, n_tabla, "Formatos de entrega de la academia.")
    n_tabla += 1
    tabla_datos(doc, ["Formato", "Para quién", "Qué se entrega"],
                [[f["nombre"], f["para"], f["entrega"]] for f in ACA["formatos"]],
                [4.4, 5.2, 6.4])

    # ---------------------------------------------------------- PARTE II
    doc.add_page_break()
    texto(doc.add_paragraph(), "PARTE II", 11, True, GRIS, alineacion=CENTRAR, espacio_tras=2)
    texto(doc.add_paragraph(), "El catálogo LEGO", 24, True, AZUL, alineacion=CENTRAR, espacio_tras=4)
    texto(doc.add_paragraph(),
          f"{len(LEGO['piezas'])} piezas contratables · {len(LEGO['sets'])} sets",
          10, False, GRIS, alineacion=CENTRAR, espacio_tras=16)

    texto(doc.add_paragraph(),
          "Una pieza es una unidad de trabajo que se puede contratar sola. Un set es "
          "una combinación que se vende junta porque comparte diagnóstico, campaña "
          "de medición o ventana de ensayo: separarlas obligaría a pagar dos veces "
          "lo mismo.", 10, alineacion=JUST)

    familias = []
    for p in LEGO["piezas"]:
        if p["familia"] not in familias:
            familias.append(p["familia"])

    m_n = 1
    for fam in familias:
        titulo(doc, f"II.{m_n}", fam, nivel=2)
        m_n += 1
        for p in [x for x in LEGO["piezas"] if x["familia"] == fam]:
            texto(doc.add_paragraph(), f"{p['id']} · {p['nombre']}", 10.5, True, AZUL,
                  espacio_tras=2)
            pie_de_tabla(doc, n_tabla, f"Pieza {p['id']} — {p['nombre']}.")
            n_tabla += 1
            tabla_datos(doc, ["Aspecto", "Detalle"], [
                ["Servicio", p["servicio"]],
                ["Qué exige", p["exige"]],
                ["Qué la cierra", p["evidencia"]],
                ["Qué se necesita", p["equipo"]],
                ["Cómo falla en la práctica", p["falla"]],
                ["Si no existe, bloquea", p["bloquea"]],
                ["Base de la evidencia", p["base"]],
            ], [4.0, 12.0])

    # sets
    titulo(doc, "II.S", "Sets: las combinaciones que se venden juntas", nivel=2)
    texto(doc.add_paragraph(),
          "Cada set comparte algo que abarata la ejecución. El cliente puede armar "
          "el suyo combinando piezas, y el set es la propuesta por defecto.", 10,
          alineacion=JUST)
    for s in LEGO["sets"]:
        nombres = ", ".join(
            f"{x} {next((p['nombre'] for p in LEGO['piezas'] if p['id'] == x), '')}"
            for x in s["piezas"])
        texto(doc.add_paragraph(), f"{s['id']} · {s['nombre']}", 10.5, True, AZUL,
              espacio_tras=1)
        texto(doc.add_paragraph(), f"Para: {s['para']}", 9.5, alineacion=JUST, espacio_tras=1)
        texto(doc.add_paragraph(), f"Piezas: {nombres}", 9, False, GRIS,
              alineacion=JUST, espacio_tras=1)
        texto(doc.add_paragraph(), f"Por qué van juntas: {s['comparte']}", 9,
              alineacion=JUST, espacio_tras=1)
        texto(doc.add_paragraph(), f"Salida: {s['salida']}", 9, alineacion=JUST,
              espacio_tras=6)

    titulo(doc, "II.T", "Cómo se forma el precio de una pieza", nivel=2)
    texto(doc.add_paragraph(),
          "Cada pieza combina hasta cuatro componentes. No todas llevan las cuatro: "
          "una pieza de ingeniería no lleva equipos, y una de equipos casi no lleva "
          "horas propias.", 10, alineacion=JUST)
    pie_de_tabla(doc, n_tabla, "Componentes del precio por pieza.")
    tabla_datos(doc, ["Componente", "Qué incluye", "Cuándo aplica"], [
        ["Ingeniería", "Diagnóstico, protocolo, informe y expediente",
         "En todas las piezas"],
        ["Equipos", "Medición, RTU, GPS, gabinete, importación",
         "Solo donde falta hardware"],
        ["Ensayos", "Ejecución en terreno, ventana y repetición",
         "En las piezas que se prueban"],
        ["Soporte", "Ciclos de observación del Coordinador", "Donde hay expediente"],
    ], [3.2, 8.0, 4.8])

    # ---------------------------------------------------------- PARTE III
    # Sin salto de pagina: el titulo + la introduccion + la tabla de capas
    # llenan la pagina siguiente por si solos, y un salto dejaba una hoja muda.
    texto(doc.add_paragraph(), "", 4, espacio_tras=0)
    texto(doc.add_paragraph(), "PARTE III", 11, True, GRIS, alineacion=CENTRAR, espacio_tras=2)
    texto(doc.add_paragraph(), "Arquitectura del servicio", 24, True, AZUL,
          alineacion=CENTRAR, espacio_tras=14)

    texto(doc.add_paragraph(),
          "La arquitectura del servicio son cinco capas. No describen una organización "
          "ideal: describen el recorrido que ya se hizo al construir esto, y que ahora "
          "se repite con cada cliente.", 10, alineacion=JUST)

    svg_png = out_path("servicio_sscc.png")
    if os.path.exists(svg_png):
        from docx.enum.section import WD_ORIENT, WD_SECTION
        ap = doc.add_section(WD_SECTION.NEW_PAGE)
        ap.orientation = WD_ORIENT.LANDSCAPE
        ap.page_width, ap.page_height = Cm(29.7), Cm(21.0)
        ap.left_margin = ap.right_margin = Cm(1.6)
        ap.top_margin, ap.bottom_margin = Cm(1.6), Cm(1.4)
        pic = doc.add_paragraph()
        pic.alignment = CENTRAR
        pic.paragraph_format.space_after = Pt(2)
        pic.add_run().add_picture(svg_png, height=Cm(14.2))
        cap = texto(doc.add_paragraph(),
                    "Figura 1 — Conocimiento, diagnóstico, catálogo, ejecución y resultado. "
                    "El lazo dorado es la retroalimentación: cada cliente y cada pieza "
                    "vuelven al corpus.", 9, False, GRIS, alineacion=CENTRAR, espacio_tras=0)
        cap.paragraph_format.keep_with_next = False
        v = doc.add_section(WD_SECTION.NEW_PAGE)
        v.orientation = WD_ORIENT.PORTRAIT
        v.page_width, v.page_height = Cm(21.0), Cm(29.7)
        v.left_margin = v.right_margin = Cm(B.MARGENES["izq"])
        v.top_margin, v.bottom_margin = Cm(B.MARGENES["sup"]), Cm(B.MARGENES["inf"])
        encabezado(v)
        pie(ap)
        pie(v)

    pie_de_tabla(doc, n_tabla, "Las cinco capas del servicio y qué contiene cada una.")
    n_tabla += 1
    tabla_datos(doc, ["Capa", "Qué contiene", "Por qué existe"], [
        ["1 · Conocimiento",
         f"Corpus de {cl(CONC['universo_total'])} cartas, padrón de 238 empresas, balance "
         f"de desempeño y la academia",
         "Sin esto, cada propuesta se arma de cero y se olvida lo aprendido"],
        ["2 · Diagnóstico",
         "El dolor del cliente cruzado con la pieza que lo cierra, y sus dependencias",
         "Se entra por el problema, no por el catálogo"],
        ["3 · Catálogo", "16 piezas y 7 sets", "Permite cotizar sin reinventar el alcance"],
        ["4 · Ejecución", "Ingeniería, equipos, ensayos y expediente",
         "Cada pieza tiene un responsable y un entregable"],
        ["5 · Resultado", "Servicio habilitado, evaluable y trazable",
         "El cliente cobra. Y la pieza queda para el próximo"],
    ], [3.4, 7.4, 5.2])

    titulo(doc, "III.1", "Qué gana CONECTA con esto", nivel=2)
    for linea in [
        "Se deja de empezar de cero: el corpus y el padrón ya están levantados, y la "
        "academia los convierte en material que se reutiliza.",
        "El diagnóstico se vuelve el filtro comercial: solo se cotiza lo que el dolor "
        "del cliente justifica, y se puede decir qué pieza NO necesita.",
        "La academia se vende sola y calienta la venta del servicio sin presionar.",
        "Cada cliente nuevo alimenta el corpus, así que la ventaja crece con el uso.",
    ]:
        texto(doc.add_paragraph(), f"· {linea}", 10, alineacion=JUST, espacio_tras=3)

    titulo(doc, "III.2", "Lo que este documento todavía no tiene", nivel=2)
    texto(doc.add_paragraph(),
          "Se declara para no venderlo como terminado:", 10, alineacion=JUST)
    for linea in [
        "Precios por pieza. Deliberadamente fuera: el catálogo define alcance, no tarifa.",
        "Contenido audiovisual de la academia. Está el guion por módulo, no el video.",
        "La norma vigente leída de fuente. El sustento técnico viene de las cartas y "
        "del expediente, no del texto normativo completo.",
        "El art. 3-8 y el estudio SCR/X_R no aparecen en las cartas del corpus: su "
        "respaldo es el expediente del mandante, y así está declarado en su pieza.",
    ]:
        texto(doc.add_paragraph(), f"· {linea}", 9.5, False, GRIS, alineacion=JUST, espacio_tras=2)

    texto(doc.add_paragraph(), "", 6, espacio_tras=0)
    texto(doc.add_paragraph(), "CONECTA Ingeniería S.A.", 10, True, AZUL)

    dest = out_path("Academia_y_Catalogo_SSCC.docx")
    doc.save(dest)
    print("OK ->", dest, "|", os.path.getsize(dest), "bytes")
    print("estilo:", ORIGEN_ESTILO)


if __name__ == "__main__":
    main()
