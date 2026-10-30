#!/usr/bin/env python3
"""Documento Word de preguntas PARA ENVIAR AL MANDANTE — Santa Isabel.

Versión .docx del mismo documento que out/preguntas_cliente.html, con los estilos
de la memoria de cálculo CONECTA (portada con bandas, encabezado de tres casillas,
pie con filete celeste y paginación de Word, tablas sin líneas verticales).

Lee data/preguntas_cliente.json. Salida: out/preguntas_cliente.docx
Uso: python preguntas_docx.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path, out as out_path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# La capa de estilo de las memorias de cálculo de SE Automática es la fuente de
# verdad (skill docx-diseno-tecnico: "se importa desde otro repo con sys.path").
# Si el repo no está en disco, se cae al espejo local estilo.py y se avisa.
_FELIPE = os.path.expanduser("~/orca/projects/FelipeSaesa/herramienta/equipos_patio")
if os.path.isdir(_FELIPE):
    sys.path.insert(0, os.path.dirname(_FELIPE))
    from equipos_patio.estilo import paleta as E
    from equipos_patio.estilo import tablas as T
    ORIGEN_ESTILO = "FelipeSaesa/equipos_patio/estilo (importado)"
else:
    import estilo as E
    T = None
    ORIGEN_ESTILO = "estilo.py (espejo local: el repo de Felipe no está en disco)"

# ---------------------------------------------------------------- constantes
FUENTE = "Arial"
MARGENES = {"sup": 2.6, "inf": 2.2, "izq": 2.5, "der": 2.5}
ANCHO_UTIL = 21.0 - MARGENES["izq"] - MARGENES["der"]      # 16,0 cm

# Grosores de filete y ancho útil salen de la capa de estilo, no se inventan.
SZ_FINO = getattr(T, "SZ_FINO", 4)
SZ_MEDIO = getattr(T, "SZ_MEDIO", 8)
SZ_GRUESO = getattr(T, "SZ_GRUESO", 12)
ANCHO_UTIL = E.ANCHO_UTIL


def hex_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


AZUL = hex_rgb(E.AZUL)
AZUL_OSCURO = hex_rgb(E.AZUL_OSCURO)
AZUL_TEXTO = hex_rgb(E.AZUL_TEXTO)
CELESTE = hex_rgb(E.CELESTE)
GRIS = hex_rgb(E.GRIS)
GRIS_LINEA = hex_rgb(E.GRIS_LINEA)

H_AZUL, H_AZUL_OSCURO, H_CELESTE = E.AZUL.lstrip("#"), E.AZUL_OSCURO.lstrip("#"), E.CELESTE.lstrip("#")
H_BLANCO, H_TENUE, H_GRIS_LINEA, H_GRIS = "FFFFFF", E.GRIS_TENUE.lstrip("#"), E.GRIS_LINEA.lstrip("#"), E.GRIS.lstrip("#")
H_ROJO = E.ROJO.lstrip("#")

CTX = {
    "mandante": "TSGF SpA — Central Santa Isabel",
    "proyecto": "Verificación de Servicios Complementarios — Licitación SSCC",
    "tipo": "CONSULTA TÉCNICA",
    "titulo": "Preguntas para el levantamiento de información",
    "codigo": "CT-SI-SSCC-CON-001",
    "revision": "A",
    "fecha": "30 de octubre de 2026",
}


# ---------------------------------------------------------------- XML helpers
def sombrear(elemento, color: str):
    """Sombrea una celda o un párrafo con un color sólido."""
    contenedor = (elemento._tc.get_or_add_tcPr() if hasattr(elemento, "_tc")
                  else elemento._p.get_or_add_pPr())
    previo = contenedor.find(qn("w:shd"))
    if previo is not None:
        contenedor.remove(previo)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    contenedor.append(shd)


def borde_celda(celda, **lados):
    tc_pr = celda._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for lado in ("top", "left", "bottom", "right"):
        if lado not in lados:
            continue
        cfg = lados[lado]
        previo = borders.find(qn("w:" + lado))
        if previo is not None:
            borders.remove(previo)
        el = OxmlElement("w:" + lado)
        el.set(qn("w:val"), cfg.get("val", "single"))
        el.set(qn("w:sz"), str(cfg.get("sz", SZ_FINO)))
        el.set(qn("w:color"), cfg.get("color", H_GRIS_LINEA))
        borders.append(el)


def sin_bordes(tabla, anchos_cm=None):
    """Sin bordes visibles y con left/right declarados en none.

    El estilo 'Table Grid' de Word trae las líneas verticales; si no se declaran
    explícitamente en none, la tabla sale con reja. Y toda tabla necesita su
    tblW en twips: con 'auto' Word ignora la grilla (defecto 1 de la skill).
    """
    # Se recorre w:tc y NO fila.cells: con combinaciones, fila.cells repite la
    # celda por columna y deja celdas reales sin tocar (defecto 5 de la skill).
    from docx.table import _Cell
    for fila in tabla.rows:
        for tc in fila._tr.findall(qn("w:tc")):
            borde_celda(_Cell(tc, tabla), top={"val": "none"}, left={"val": "none"},
                        bottom={"val": "none"}, right={"val": "none"})
    if anchos_cm:
        ancho_tabla_twips(tabla, anchos_cm)


def repetir_encabezado(fila):
    tr_pr = fila._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def no_partir(fila):
    tr_pr = fila._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def ancho_tabla_twips(tabla, anchos_cm):
    """Fija tblW en twips (dxa) con la suma de los anchos.

    Defecto 1 de la skill: con tblW en 'auto' y tblLayout=fixed, Word ignora la
    grilla y reparte las columnas a su gusto. Hay que escribir el ancho real.
    """
    tbl = tabla._tbl
    tbl_pr = tbl.tblPr
    previo = tbl_pr.find(qn("w:tblW"))
    if previo is not None:
        tbl_pr.remove(previo)
    w = OxmlElement("w:tblW")
    total = int(round(sum(anchos_cm) / 2.54 * 1440))       # cm -> twips
    w.set(qn("w:w"), str(total))
    w.set(qn("w:type"), "dxa")
    tbl_pr.append(w)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    # La tblGrid tiene que llevar los MISMOS anchos que las celdas. Sin esto
    # Word reparte parejo (medido: 1512 twips por columna) y el nombre se parte
    # en tres renglones aunque el tcW diga otra cosa.
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        tbl.remove(grid)
    grid = OxmlElement("w:tblGrid")
    for ancho in anchos_cm:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(int(round(ancho / 2.54 * 1440))))
        grid.append(col)
    tbl_pr.addnext(grid)


def borde_parrafo(p, color: str, sz: int, espacio: int = 1):
    p_pr = p._p.get_or_add_pPr()
    pbdr = p_pr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        p_pr.append(pbdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(espacio))
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)


def campo(p, instruccion: str):
    """Inserta un campo de Word (PAGE, NUMPAGES) para que se actualice solo."""
    run = p.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instruccion
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1)
    run._r.append(it)
    run._r.append(f2)
    return run


# ---------------------------------------------------------------- texto
def texto(p, contenido, pt=10, negrita=False, color=AZUL_TEXTO,
          mayusculas=False, cursiva=False, alineacion=None, espacio_tras=6):
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(espacio_tras)
    p.paragraph_format.line_spacing = 1.15
    if alineacion is not None:
        p.alignment = alineacion
    r = p.add_run(contenido.upper() if mayusculas else contenido)
    r.bold = negrita
    r.italic = cursiva
    r.font.size = Pt(pt)
    r.font.name = FUENTE
    r.font.color.rgb = color
    return p


def titulo(doc, numero, glosa, nivel=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16 if nivel == 1 else 12)
    p.paragraph_format.space_after = Pt(8 if nivel == 1 else 5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{numero}  {glosa}")
    r.bold = True
    r.font.name = FUENTE
    r.font.size = Pt(13 if nivel == 1 else 11.5)
    r.font.color.rgb = AZUL
    borde_parrafo(p, H_CELESTE if nivel == 1 else H_GRIS_LINEA,
                  sz=12 if nivel == 1 else SZ_FINO, espacio=3)
    return p


# ---------------------------------------------------------------- página y estilos
def configurar(doc):
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(MARGENES["sup"]), Cm(MARGENES["inf"])
    s.left_margin, s.right_margin = Cm(MARGENES["izq"]), Cm(MARGENES["der"])
    s.header_distance, s.footer_distance = Cm(1.0), Cm(1.0)
    normal = doc.styles["Normal"]
    normal.font.name = FUENTE
    normal.font.size = Pt(10)
    normal.font.color.rgb = AZUL_TEXTO
    normal.paragraph_format.space_after = Pt(6)
    # Que Word actualice los campos (PAGE, NUMPAGES) al abrir; si no, el pie
    # se ve como "Página  de" hasta que alguien lo refresca a mano.
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def encabezado(seccion):
    enc = seccion.header
    enc.is_linked_to_previous = False
    for p in list(enc.paragraphs):
        p._element.getparent().remove(p._element)
    tabla = enc.add_table(rows=1, cols=3, width=Cm(ANCHO_UTIL))
    sin_bordes(tabla)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    anchos = (4.4, 8.0, 3.6)
    fila = tabla.rows[0]
    for i, ancho in enumerate(anchos):
        fila.cells[i].width = Cm(ancho)
        borde_celda(fila.cells[i], top={"sz": SZ_FINO, "color": H_GRIS_LINEA},
                    bottom={"sz": SZ_FINO, "color": H_GRIS_LINEA},
                    left={"sz": SZ_FINO, "color": H_GRIS_LINEA},
                    right={"sz": SZ_FINO, "color": H_GRIS_LINEA})

    texto(fila.cells[0].paragraphs[0], "TSGF SpA", 8.5, True, AZUL, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    texto(fila.cells[0].add_paragraph(), "Central Santa Isabel", 7.5, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)

    texto(fila.cells[1].paragraphs[0], CTX["tipo"], 8, False, GRIS, mayusculas=True, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    texto(fila.cells[1].add_paragraph(), CTX["titulo"], 8.5, True, AZUL, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    texto(fila.cells[1].add_paragraph(), f"{CTX['codigo']} · Rev. {CTX['revision']}", 7.5, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)

    texto(fila.cells[2].paragraphs[0], "CONECTA", 8.5, True, AZUL, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    texto(fila.cells[2].add_paragraph(), "Ingeniería S.A.", 7.5, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    # Logo positivo sobre el blanco del encabezado (no el blanco, que desaparecería).
    import pathlib
    logo_pos = pathlib.Path(os.path.expanduser("~/Downloads/LOGOS CONECTA 2026/Logo Principal.png"))
    if logo_pos.exists():
        p_logo = fila.cells[2].paragraphs[0]
        p_logo.paragraph_format.space_after = Pt(2)
        p_logo.add_run().add_picture(str(logo_pos), width=Cm(2.6))


def pie(seccion):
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
    r = campo(p, "PAGE")
    r.font.size = Pt(8)
    r.font.name = FUENTE
    r.font.color.rgb = GRIS
    texto(p, " de ", 8, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)
    r2 = campo(p, "NUMPAGES")
    r2.font.size = Pt(8)
    r2.font.name = FUENTE
    r2.font.color.rgb = GRIS
    texto(p, f"        {CTX['fecha']}", 8, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.CENTER, espacio_tras=0)


# ---------------------------------------------------------------- portada
def alto_de_imagen(ruta, ancho_cm):
    """Alto real de la imagen, no estimado por el ancho (pitfall de la skill)."""
    try:
        from PIL import Image
        with Image.open(ruta) as im:
            w, h = im.size
        return ancho_cm * h / w
    except Exception:
        return ancho_cm * 0.366          # 1710x626 ≈ 0.366


def logo_en_banda(doc, color_banda_hex: str, alto_banda_cm: float,
                  ancho_logo_cm: float = 3.4, variante: str = "Blanco"):
    """El logo va DENTRO de la banda, centrado con el relleno calculado.

    centrar_vertical no sirve: Word pega la imagen arriba y deja el aire abajo.
    """
    import pathlib
    ruta = pathlib.Path(os.path.expanduser(
        f"~/Downloads/LOGOS CONECTA 2026/Logo {variante}.png"))
    if not ruta.exists():
        raise FileNotFoundError(f"no está el logo oficial: {ruta}")
    alto_logo = alto_de_imagen(str(ruta), ancho_logo_cm)
    relleno_pt = max((alto_banda_cm - alto_logo) / 2, 0) * 28.35

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(relleno_pt)
    p.paragraph_format.space_after = Pt(0)
    sombrear(p, color_banda_hex)
    p.add_run().add_picture(str(ruta), width=Cm(ancho_logo_cm))
    return ruta


def banda(doc, color_hex: str, alto_cm: float):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run()
    r.font.size = Pt(alto_cm * 28.35)     # ≈ cm en puntos
    sombrear(p, color_hex)


def portada(doc, total, bloqueantes):
    # Banda superior con el logo CONECTA en blanco, dentro de la banda.
    # Su alto se calcula DESPUÉS de saber el alto del logo (pitfall de la skill).
    ancho_logo = 3.4
    alto_banda = max(alto_de_imagen(
        os.path.expanduser("~/Downloads/LOGOS CONECTA 2026/Logo Blanco.png"),
        ancho_logo) + 0.5, 1.2)
    logo_en_banda(doc, H_AZUL_OSCURO, alto_banda, ancho_logo, "Blanco")
    banda(doc, H_CELESTE, 0.12)
    for _ in range(3):
        texto(doc.add_paragraph(), "", 10, espacio_tras=0)

    centrar = WD_ALIGN_PARAGRAPH.CENTER
    texto(doc.add_paragraph(), CTX["mandante"], 12, True, GRIS, alineacion=centrar, espacio_tras=2)
    texto(doc.add_paragraph(), CTX["proyecto"], 11, False, GRIS, alineacion=centrar, espacio_tras=26)
    texto(doc.add_paragraph(), CTX["titulo"], 24, True, AZUL, alineacion=centrar, espacio_tras=10)
    texto(doc.add_paragraph(),
          f"Set de {total} preguntas técnicas para el cierre del alcance",
          13, True, AZUL_TEXTO, alineacion=centrar, espacio_tras=6)
    texto(doc.add_paragraph(),
          "Solicitud de información al Mandante · referencias al proceso de licitación",
          11, False, GRIS, alineacion=centrar, espacio_tras=26)
    texto(doc.add_paragraph(), f"{CTX['codigo']} · Rev. {CTX['revision']}",
          10.5, True, AZUL, alineacion=centrar, espacio_tras=30)

    filas = [
        ("Dirigido a", "TSGF SpA — Central Santa Isabel"),
        ("Preparado por", "CONECTA Ingeniería S.A."),
        ("Documento", CTX["tipo"].title()),
        ("Código", CTX["codigo"]),
        ("Revisión", CTX["revision"]),
        ("Preguntas", f"{total}  ({bloqueantes} prioritarias)"),
        ("Fecha", CTX["fecha"]),
    ]
    tabla = doc.add_table(rows=len(filas), cols=2)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    sin_bordes(tabla, anchos_cm=[5.0, 10.0])
    for i, (k, v) in enumerate(filas):
        c0, c1 = tabla.rows[i].cells
        c0.width, c1.width = Cm(5.0), Cm(10.0)
        texto(c0.paragraphs[0], k, 9, False, GRIS, espacio_tras=3)
        texto(c1.paragraphs[0], v, 9, True, AZUL_TEXTO, espacio_tras=3)
        borde_celda(c0, bottom={"sz": SZ_FINO, "color": H_GRIS_LINEA})
        borde_celda(c1, bottom={"sz": SZ_FINO, "color": H_GRIS_LINEA})

    # Control de revisiones: obligatorio en la portada del método.
    texto(doc.add_paragraph(), "", 8, espacio_tras=2)
    texto(doc.add_paragraph(), "Control de revisiones", 10.5, True, AZUL, espacio_tras=4)
    tabla_datos(doc, ["Rev.", "Fecha", "Descripción", "Elaboró", "Revisó", "Aprobó"],
                [[CTX["revision"], "30-10-2026", "Emisión para consulta al Mandante",
                  "Kevin Fuentealba Cuevas", "—", "—"]],
                [1.0, 2.2, 5.0, 4.4, 1.5, 1.5], centro_cols=(0, 1, 4, 5))

    texto(doc.add_paragraph(), "", 10, espacio_tras=0)
    banda(doc, H_CELESTE, 0.12)
    banda(doc, H_AZUL_OSCURO, 0.45)

    doc.add_page_break()


# ---------------------------------------------------------------- tablas
def pie_de_tabla(doc, numero, texto):
    """Pie de tabla en cursiva gris, escrito SOBRE la tabla (spec del método)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"Tabla {numero}. {texto}")
    r.italic = True
    r.font.size = Pt(8.5)
    r.font.name = FUENTE
    r.font.color.rgb = GRIS
    return p


def tabla_datos(doc, encabezados, filas, anchos, mono_cols=(), centro_cols=(),
                entera_en_una_pagina=False):
    tabla = doc.add_table(rows=len(filas) + 1, cols=len(encabezados))
    tabla.style = "Table Grid"
    sin_bordes(tabla)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    ancho_tabla_twips(tabla, anchos)

    enc = tabla.rows[0]
    repetir_encabezado(enc)
    no_partir(enc)
    for i, h in enumerate(encabezados):
        c = enc.cells[i]
        c.width = Cm(anchos[i])
        texto(c.paragraphs[0], h, 8.5, True, hex_rgb(E.BLANCO), espacio_tras=2)
        sombrear(c, H_AZUL)
        borde_celda(c, top={"sz": SZ_GRUESO, "color": H_AZUL},
                    bottom={"sz": SZ_MEDIO, "color": H_AZUL},
                    left={"val": "none"}, right={"val": "none"})

    ultima = len(filas)
    for j, fila in enumerate(filas):
        r = tabla.rows[j + 1]
        no_partir(r)
        for i, valor in enumerate(fila):
            c = r.cells[i]
            c.width = Cm(anchos[i])
            negrita = i in mono_cols
            color = AZUL if negrita else AZUL_TEXTO
            alineacion = WD_ALIGN_PARAGRAPH.CENTER if i in centro_cols else None
            texto(c.paragraphs[0], valor, 8.5, negrita, color, alineacion=alineacion, espacio_tras=2)
            if j % 2 == 1:
                sombrear(c, H_TENUE)
            lados = {"left": {"val": "none"}, "right": {"val": "none"}, "top": {"val": "none"}}
            lados["bottom"] = ({"sz": SZ_GRUESO, "color": H_AZUL} if j == ultima - 1
                               else {"val": "none"})
            borde_celda(c, **lados)

    # Una tabla de 8 filas que se parte deja 2 huérfanas en la página siguiente,
    # que es peor que moverla entera. keepNext en todas las filas menos la última
    # mantiene el bloque unido.
    if entera_en_una_pagina:
        for r in tabla.rows[:-1]:
            for c in r.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    return tabla


# ---------------------------------------------------------------- armado
def main():
    D = json.load(open(data_path("preguntas_cliente.json")))
    R = D["resumen"]

    doc = Document()
    configurar(doc)
    encabezado(doc.sections[0])
    pie(doc.sections[0])

    portada(doc, R["total"], R["bloqueantes"])

    # --- 1. presentación
    titulo(doc, "1", "Presentación")

    dest = doc.add_table(rows=1, cols=2)
    sin_bordes(dest, anchos_cm=[8.0, 8.0])
    dest.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = dest.rows[0].cells
    c0.width, c1.width = Cm(8.0), Cm(8.0)
    texto(c0.paragraphs[0], "Señores", 9.5, True, AZUL, espacio_tras=1)
    texto(c0.add_paragraph(), "TSGF SpA — Central Santa Isabel", 9.5, False, AZUL_TEXTO, espacio_tras=1)
    texto(c0.add_paragraph(), "Atn.: Interlocutor técnico del proyecto", 9.5, False, AZUL_TEXTO, espacio_tras=6)
    texto(c1.paragraphs[0], "Ref.: Verificación de Servicios Complementarios — solicitud de "
                            "información técnica previa a la propuesta.", 9.5, False, AZUL_TEXTO, espacio_tras=6)
    for c in (c0, c1):
        borde_celda(c, bottom={"sz": SZ_FINO, "color": H_GRIS_LINEA})
    texto(doc.add_paragraph(), "", 6, espacio_tras=0)

    texto(doc.add_paragraph(),
          f"De nuestra consideración: en el marco del proceso de verificación de Servicios "
          f"Complementarios de Central Santa Isabel, ponemos a su disposición el siguiente set de "
          f"{R['total']} preguntas, cuyo objetivo es levantar la información necesaria para el "
          f"correcto dimensionamiento del servicio.", 10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(),
          f"Las preguntas se agrupan por tema y cada una indica la referencia al proceso que la "
          f"origina. Las marcadas como prioritarias ({R['bloqueantes']}) condicionan el alcance, "
          f"el plazo o la valorización de la propuesta; las demás pueden responderse durante el "
          f"levantamiento en terreno.", 10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(),
          "Agradecemos su respuesta a la brevedad posible. Si alguna información no está "
          "disponible, indicarlo: es igual de útil saber que el dato no existe.",
          10, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    titulo(doc, "1.1", "Temas del cuestionario", nivel=2)
    n_tabla = 1
    pie_de_tabla(doc, n_tabla, "Temas del cuestionario y cantidad de preguntas por bloque.")
    tabla_datos(doc, ["Tema", "Preguntas", "Bloque"],
                [[b["nombre"], str(len(b["preguntas"])), b["id"]] for b in D["bloques"]],
                [11.0, 3.0, 2.0], centro_cols=(1, 2))

    # --- 2. preguntas
    titulo(doc, "2", "Preguntas")
    texto(doc.add_paragraph(),
          "Las preguntas marcadas como prioritarias se solicitan con especial atención por "
          "condicionar el alcance y la valorización de la propuesta.",
          9.5, False, GRIS, alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)

    n = 1
    for b in D["bloques"]:
        titulo(doc, f"2.{n}", b["nombre"], nivel=2)
        texto(doc.add_paragraph(), b["lead"], 9.5, False, GRIS,
              alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
        filas = []
        prioridad = {}
        for k, p in enumerate(b["preguntas"]):
            marca = " (prioritaria)" if p["bloqueante"] else ""
            filas.append([p["n"], p["q"] + marca, p["gap"]])
            if p["bloqueante"]:
                prioridad[k] = True
        n_tabla += 1
        prioridades = sum(1 for p in b["preguntas"] if p["bloqueante"])
        # concordancia: 1 prioritaria / N prioritarias
        etiqueta = "prioritaria" if prioridades == 1 else "prioritarias"
        pie_de_tabla(doc, n_tabla,
                     f"{b['nombre']} — {len(b['preguntas'])} preguntas, "
                     f"{prioridades} {etiqueta}.")
        tabla_datos(doc, ["N°", "Pregunta", "Referencia"], filas, [1.6, 11.4, 3.0],
                    mono_cols=(0,))
        n += 1

    # --- 3. cierre
    titulo(doc, "3", "Cierre")
    texto(doc.add_paragraph(),
          "Quedamos atentos a sus comentarios y a la información que puedan entregarnos. "
          "Sin otro particular, les saluda atentamente,", 10,
          alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY)
    texto(doc.add_paragraph(), "", 6, espacio_tras=0)
    texto(doc.add_paragraph(), "CONECTA Ingeniería S.A.", 10, True, AZUL)

    dest_path = out_path("preguntas_cliente.docx")
    doc.save(dest_path)
    print("OK ->", dest_path, "|", os.path.getsize(dest_path), "bytes")


if __name__ == "__main__":
    main()
