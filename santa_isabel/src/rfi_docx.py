#!/usr/bin/env python3
"""RFI genérica de Servicios Complementarios — en Word, con los logos CONECTA.

Reutiliza la maquinaria de estilo de `preguntas_docx.py` (bandas, logos, tablas
con filete y sin ejes verticales, encabezado de tres casillas, pie con campos),
y solo cambia la composición: no nombra a Santa Isabel ni a ningún cliente.

Lee data/rfi_sscc.json. Salida: out/RFI_SSCC_CONECTA.docx
Uso: python rfi_docx.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path, out as out_path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

# La maquinaria de estilo ya está escrita y verificada: se importa, no se copia.
import preguntas_docx as B
from preguntas_docx import (AZUL, AZUL_TEXTO, GRIS, H_AZUL_OSCURO, H_CELESTE,
                            banda, logo_en_banda, alto_de_imagen, configurar,
                            texto, titulo, tabla_datos, pie_de_tabla,
                            sin_bordes, ORIGEN_ESTILO)

D = json.load(open(data_path("rfi_sscc.json")))
CTX = D["ctx"]
R = D["resumen"]


# --------------------------------------------------------------------------- #
# Encabezado y pie genéricos: sin "TSGF SpA", el mandante queda como campo.
# --------------------------------------------------------------------------- #
def encabezado_generico(seccion):
    from docx.oxml.ns import qn
    from docx.table import _Cell
    from docx.oxml import OxmlElement

    enc = seccion.header
    enc.is_linked_to_previous = False
    for p in list(enc.paragraphs):
        p._element.getparent().remove(p._element)
    tabla = enc.add_table(rows=1, cols=3, width=Cm(B.ANCHO_UTIL))
    sin_bordes(tabla, anchos_cm=[4.4, 8.0, 3.6])
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    fila = tabla.rows[0]
    centrar = WD_ALIGN_PARAGRAPH.CENTER
    for i, ancho in enumerate((4.4, 8.0, 3.6)):
        fila.cells[i].width = Cm(ancho)
        B.borde_celda(fila.cells[i],
                      top={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      left={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA},
                      right={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})

    texto(fila.cells[0].paragraphs[0], "MANDANTE", 7.5, False, GRIS,
          alineacion=centrar, espacio_tras=1)
    texto(fila.cells[0].add_paragraph(), "Instalación", 8.5, True, AZUL,
          alineacion=centrar, espacio_tras=0)

    texto(fila.cells[1].paragraphs[0], CTX["tipo"], 8, False, GRIS, mayusculas=True,
          alineacion=centrar, espacio_tras=0)
    texto(fila.cells[1].add_paragraph(), CTX["documento"], 8.5, True, AZUL,
          alineacion=centrar, espacio_tras=0)
    texto(fila.cells[1].add_paragraph(),
          f"{CTX['codigo']} · Rev. {CTX['revision']}", 7.5, False, GRIS,
          alineacion=centrar, espacio_tras=0)

    texto(fila.cells[2].paragraphs[0], "CONECTA", 8.5, True, AZUL,
          alineacion=centrar, espacio_tras=0)
    texto(fila.cells[2].add_paragraph(), "Ingeniería S.A.", 7.5, False, GRIS,
          alineacion=centrar, espacio_tras=0)
    import pathlib
    logo = pathlib.Path(os.path.expanduser("~/Downloads/LOGOS CONECTA 2026/Logo Principal.png"))
    if logo.exists():
        p = fila.cells[2].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(logo), width=Cm(2.6))


def pie_generico(seccion):
    from preguntas_docx import campo, borde_parrafo, H_CELESTE, FUENTE
    from docx.shared import RGBColor
    f = seccion.footer
    f.is_linked_to_previous = False
    for p in list(f.paragraphs):
        p._element.getparent().remove(p._element)
    p = f.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    borde_parrafo(p, H_CELESTE, sz=12, espacio=4)
    texto(p, f"{CTX['codigo']} · Rev. {CTX['revision']}        Página ", 8, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    for instr in ("PAGE", "NUMPAGES"):
        r = campo(p, instr)
        r.font.size = Pt(8)
        r.font.name = FUENTE
        r.font.color.rgb = GRIS
        if instr == "PAGE":
            texto(p, " de ", 8, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    texto(p, f"        {CTX['fecha']}", 8, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)


def portada(doc):
    ancho_logo = 3.4
    alto_banda = max(alto_de_imagen(
        os.path.expanduser("~/Downloads/LOGOS CONECTA 2026/Logo Blanco.png"),
        ancho_logo) + 0.5, 1.2)
    logo_en_banda(doc, H_AZUL_OSCURO, alto_banda, ancho_logo, "Blanco")
    banda(doc, H_CELESTE, 0.12)
    for _ in range(3):
        texto(doc.add_paragraph(), "", 10, espacio_tras=0)

    centrar = WD_ALIGN_PARAGRAPH.CENTER
    texto(doc.add_paragraph(), "SOLICITUD DE INFORMACIÓN TÉCNICA", 11, True, GRIS,
          alineacion=centrar, espacio_tras=2)
    texto(doc.add_paragraph(), "SERVICIOS COMPLEMENTARIOS", 11, False, GRIS,
          alineacion=centrar, espacio_tras=26)
    texto(doc.add_paragraph(), D["ctx"]["documento"], 24, True, AZUL,
          alineacion=centrar, espacio_tras=10)
    texto(doc.add_paragraph(),
          f"Set de {R['total']} preguntas para el levantamiento de información previo a la oferta",
          13, True, AZUL_TEXTO, alineacion=centrar, espacio_tras=6)
    texto(doc.add_paragraph(),
          "Aplicable a instalaciones de generación y almacenamiento sujetas a verificación "
          "de Servicios Complementarios", 11, False, GRIS, alineacion=centrar, espacio_tras=26)
    texto(doc.add_paragraph(), f"{CTX['codigo']} · Rev. {CTX['revision']}",
          10.5, True, AZUL, alineacion=centrar, espacio_tras=30)

    filas = [
        ("Dirigido a", "________________________________________"),
        ("Instalación", "________________________________________"),
        ("Preparado por", "CONECTA Ingeniería S.A."),
        ("Documento", CTX["documento"]),
        ("Código", CTX["codigo"]),
        ("Revisión", CTX["revision"]),
        ("Preguntas", f"{R['total']}  ({R['prioritarias']} prioritarias)"),
        ("Fecha de emisión", CTX["fecha"]),
    ]
    tabla = doc.add_table(rows=len(filas), cols=2)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    sin_bordes(tabla, anchos_cm=[5.0, 10.0])
    for i, (k, v) in enumerate(filas):
        c0, c1 = tabla.rows[i].cells
        c0.width, c1.width = Cm(5.0), Cm(10.0)
        texto(c0.paragraphs[0], k, 9, False, GRIS, espacio_tras=3)
        texto(c1.paragraphs[0], v, 9, True, AZUL_TEXTO, espacio_tras=3)
        B.borde_celda(c0, bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})
        B.borde_celda(c1, bottom={"sz": B.SZ_FINO, "color": B.H_GRIS_LINEA})

    texto(doc.add_paragraph(), "", 8, espacio_tras=2)
    texto(doc.add_paragraph(), "Control de revisiones", 10.5, True, AZUL, espacio_tras=4)
    tabla_datos(doc, ["Rev.", "Fecha", "Descripción", "Elaboró", "Revisó", "Aprobó"],
                [[CTX["revision"], "30-10-2026", "Emisión de la plantilla", "—", "—", "—"]],
                [1.3, 2.2, 5.9, 3.2, 1.5, 1.5], centro_cols=(0, 1, 4, 5))
    texto(doc.add_paragraph(), "", 8, espacio_tras=0)
    banda(doc, H_CELESTE, 0.12)
    banda(doc, H_AZUL_OSCURO, 0.45)
    doc.add_page_break()


def main():
    doc = Document()
    configurar(doc)
    encabezado_generico(doc.sections[0])
    pie_generico(doc.sections[0])
    portada(doc)

    # --- 1. presentación
    titulo(doc, "1", "Presentación")
    texto(doc.add_paragraph(),
          f"De nuestra consideración: en el marco de la verificación de Servicios "
          f"Complementarios que el Coordinador exige a las instalaciones de generación y "
          f"almacenamiento, ponemos a su disposición el siguiente set de {R['total']} preguntas.",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(),
          "Su objetivo es levantar la información necesaria para dimensionar el servicio: qué "
          "debe verificarse, con qué se cuenta, qué depende de terceros y qué ventanas de "
          "operación existen. Es el insumo previo a cualquier propuesta de alcance y plazo.",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(),
          f"Las preguntas se agrupan por servicio y por etapa del proceso. Las marcadas como "
          f"prioritarias ({R['prioritarias']}) condicionan el alcance, el plazo o la "
          f"valorización; las demás pueden responderse durante el levantamiento en terreno. "
          f"Si alguna información no está disponible, indicarlo: es igual de útil saber que el "
          f"dato no existe.", 10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    titulo(doc, "1.1", "Cobertura del cuestionario", nivel=2)
    pie_de_tabla(doc, 1, "Bloques del cuestionario y cantidad de preguntas.")
    tabla_datos(doc, ["Bloque", "Tema", "Preguntas"],
                [[b["id"], b["nombre"], str(len(b["preguntas"]))] for b in D["bloques"]],
                [1.6, 11.8, 2.6], centro_cols=(0, 2))

    # --- 2. preguntas
    titulo(doc, "2", "Preguntas")
    texto(doc.add_paragraph(),
          "Cada pregunta indica el tema al que responde. Aplican a cualquier tecnología: "
          "cuando una pregunta dependa de si la instalación tiene almacenamiento, inversores "
          "u otro equipamiento, se indica en el enunciado.", 9.5, False, GRIS,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    n = 1
    n_tabla = 1
    for b in D["bloques"]:
        titulo(doc, f"2.{n}", b["nombre"], nivel=2)
        texto(doc.add_paragraph(), b["lead"], 9.5, False, GRIS,
              alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
        filas = []
        for p in b["preguntas"]:
            marca = " (prioritaria)" if p["prioritaria"] else ""
            filas.append([p["n"], p["q"] + marca, p["ref"]])
        prior = sum(1 for p in b["preguntas"] if p["prioritaria"])
        etiqueta = "prioritaria" if prior == 1 else "prioritarias"
        n_tabla += 1
        pie_de_tabla(doc, n_tabla,
                     f"{b['nombre']} — {len(b['preguntas'])} preguntas, {prior} {etiqueta}.")
        tabla_datos(doc, ["N°", "Pregunta", "Tema"], filas, [1.4, 11.8, 2.8],
                    mono_cols=(0,))
        n += 1

    # --- 3. cómo usar la plantilla
    titulo(doc, "3", "Cómo usar esta plantilla")
    pie_de_tabla(doc, n_tabla + 1, "Uso previsto de la solicitud.")
    tabla_datos(doc, ["Paso", "Qué hacer", "Resultado"], [
        ["1", "Completar en la portada el mandante y la instalación",
         "El documento queda dirigido al cliente"],
        ["2", "Enviar las preguntas prioritarias antes de ofertar",
         "Alcance, plazo y valorización sin supuestos"],
        ["3", "Dejar el resto para el levantamiento en terreno",
         "Datos de sitio y criterios de aceptación"],
        ["4", "Adjuntar el set respondido a la propuesta",
         "Supuestos y dependencias declarados"],
    ], [1.4, 8.0, 6.6], centro_cols=(0,))

    texto(doc.add_paragraph(), "", 6, espacio_tras=0)
    texto(doc.add_paragraph(), "Quedamos atentos a sus comentarios. Sin otro particular,",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(), "", 6, espacio_tras=0)
    texto(doc.add_paragraph(), "CONECTA Ingeniería S.A.", 10, True, AZUL)

    dest = out_path("RFI_SSCC_CONECTA.docx")
    doc.save(dest)
    print("OK ->", dest, "|", os.path.getsize(dest), "bytes")
    print("estilo:", ORIGEN_ESTILO)


if __name__ == "__main__":
    main()
