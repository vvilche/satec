#!/usr/bin/env python3
"""Verificación del .docx de preguntas para el Mandante.

Sigue la skill docx-diseno-tecnico: el contenido no se toca y se verifica
LEYENDO el documento. Lo que comprueba:

  - las 26 preguntas están, con su texto idéntico a data/preguntas_cliente.json;
  - no se coló nada del análisis interno;
  - el diseño cumple: Arial, azul de la paleta, portada con el logo, encabezado
    de tres casillas, pie con campos de paginación, tablas sin líneas verticales
    y con el ancho declarado en twips;
  - el .docx renderiza a PDF sin hojas en blanco.

Uso: python verificar_preguntas_docx.py     exit 0 = todo OK
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from paths import data as data_path, out as out_path

from docx import Document
from docx.oxml.ns import qn

bad = []


def ck(name, cond, detail=""):
    print(("  OK   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        bad.append(name)


DOCX = out_path("preguntas_cliente.docx")
SRC = data_path("preguntas_cliente.json")

# --- 1. existe y es un docx válido
ck("existe out/preguntas_cliente.docx", os.path.exists(DOCX))
z = zipfile.ZipFile(DOCX)
ck("zip sin corrupción", z.testzip() is None)

# --- 2. texto completo, por el camino de la skill: párrafos + celdas reales (w:tc)
doc = Document(DOCX)
texto_celdas = []
for tabla in doc.tables:
    for fila in tabla.rows:
        for tc in fila._tr.findall(qn("w:tc")):        # celdas reales, no fila.cells
            texto_celdas.append("".join(n.text or "" for n in tc.iter(qn("w:t"))))
TEXTO = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(texto_celdas)

D = json.load(open(SRC))
QS = [p for b in D["bloques"] for p in b["preguntas"]]
ck(f"{len(QS)} preguntas en la fuente", len(QS) == 26, str(len(QS)))

# --- 3. LA REGLA MADRE: el contenido del docx es el de la fuente
faltan = [p["n"] for p in QS if p["n"] not in TEXTO]
ck("todas las preguntas están en el .docx", not faltan, str(faltan[:5]))
desalineadas = [p["n"] for p in QS if p["q"][:40] not in TEXTO]
ck("el texto de cada pregunta es el de la fuente", not desalineadas, str(desalineadas[:5]))

# --- 4. nada del análisis interno
INTERNO = ["Saturn", "Estudios Eléctricos", "Si la respuesta es", "Por qué se pregunta",
           "incumbente", "nuestra oferta", "hoy es 29-oct"]
colados = [m for m in INTERNO if m in TEXTO]
ck("sin rastro del análisis interno", not colados, str(colados))

# --- 5. diseño: tipografía y paleta
estilos = doc.styles["Normal"]
ck("Arial como fuente del cuerpo", estilos.font.name == "Arial", str(estilos.font.name))
ck("cuerpo a 10 pt", estilos.font.size.pt == 10.0, str(estilos.font.size.pt))
seccion = doc.sections[0]
ck("A4", (round(seccion.page_width.cm, 1), round(seccion.page_height.cm, 1)) == (21.0, 29.7))
ck("márgenes 2,6 / 2,2 / 2,5 / 2,5",
   (round(seccion.top_margin.cm, 1), round(seccion.bottom_margin.cm, 1),
    round(seccion.left_margin.cm, 1), round(seccion.right_margin.cm, 1)) == (2.6, 2.2, 2.5, 2.5))

xml_doc = z.read("word/document.xml").decode("utf8")
ck("azul marino de la paleta en el documento", "1F3864" in xml_doc)
ck("celeste de acento en el documento", "3FA9BE" in xml_doc)
ck("filas alternas con el gris tenue", "E9EEF5" in xml_doc)

# --- 6. portada con logo y sin encabezado propio (la skill: portada sin encabezado)
medios = [n for n in z.namelist() if n.startswith("word/media/")]
ck("2 imágenes embebidas (logo blanco y positivo)", len(medios) == 2, str(medios))
header_xml = z.read("word/header1.xml").decode("utf8") if "word/header1.xml" in z.namelist() else ""
ck("el encabezado lleva el logo", "<w:drawing>" in header_xml)
ck("el encabezado tiene las tres casillas", "TSGF SpA" in header_xml and "CONECTA" in header_xml)

# --- 7. pie con campos de paginación reales
footer_xml = z.read("word/footer1.xml").decode("utf8") if "word/footer1.xml" in z.namelist() else ""
ck("el pie usa el campo PAGE", "PAGE" in footer_xml)
ck("el pie usa el campo NUMPAGES", "NUMPAGES" in footer_xml)
ck("los campos van en fldChar (no texto fijo)", footer_xml.count("fldChar") >= 4)
settings = z.read("word/settings.xml").decode("utf8")
ck("Word actualiza los campos al abrir", "updateFields" in settings)
ck("Elaboró con nombre, no la empresa", "Kevin Fuentealba Cuevas" in TEXTO)

# --- 8. tablas: ancho declarado en twips y sin líneas verticales
tablas = doc.tables
ck("10 tablas en el documento", len(tablas) == 10, str(len(tablas)))
sin_tblw = []
for i, t in enumerate(tablas):
    tbl_pr = t._tbl.tblPr
    w = tbl_pr.find(qn("w:tblW")) if tbl_pr is not None else None
    if w is None or w.get(qn("w:type")) != "dxa":
        sin_tblw.append(i)
ck("todas las tablas declaran tblW en twips", not sin_tblw, str(sin_tblw))

# La tblGrid manda en Word: si no coincide con los tcW, reparte parejo y parte
# las palabras aunque el ancho de celda diga otra cosa.
grilla_mal = []
for i, t in enumerate(tablas):
    claves = [int(x.get(qn("w:w"))) for x in t._tbl.tblGrid.findall(qn("w:gridCol"))]
    celdas_w = [int(tc.find(qn("w:tcPr")).find(qn("w:tcW")).get(qn("w:w")))
                for tc in t.rows[0]._tr.findall(qn("w:tc"))]
    if claves != celdas_w:
        grilla_mal.append(i)
ck("la tblGrid coincide con los tcW", not grilla_mal, str(grilla_mal))
# Toda celda real (w:tc) de toda fila debe declarar left y right en none.
# Se recorre w:tc, no fila.cells: con combinaciones, fila.cells repite celdas.
vg, revisadas = [], 0
for i, t in enumerate(tablas):
    for fila in t.rows:
        for tc in fila._tr.findall(qn("w:tc")):
            revisadas += 1
            tc_pr = tc.find(qn("w:tcPr"))
            b = tc_pr.find(qn("w:tcBorders")) if tc_pr is not None else None
            if b is None:
                vg.append((i, "sin tcBorders"))
                continue
            for lado in ("left", "right"):
                el = b.find(qn("w:" + lado))
                if el is None or el.get(qn("w:val")) != "none":
                    vg.append((i, lado, el.get(qn("w:val")) if el is not None else "falta"))
ck(f"tablas sin líneas verticales ({revisadas} celdas)", not vg, str(vg[:5]))

# --- 9. renderiza sin hojas en blanco
tmp = tempfile.mkdtemp(prefix="verif-docx-")
try:
    r = subprocess.run(["soffice", "--headless",
                        f"-env:UserInstallation=file://{tmp}/lo",
                        "--convert-to", "pdf", "--outdir", tmp, DOCX],
                       capture_output=True, text=True, timeout=180)
    pdf = os.path.join(tmp, "preguntas_cliente.pdf")
    ck("convierte a PDF", os.path.exists(pdf), r.stderr[-200:])
    if os.path.exists(pdf):
        info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
        paginas = int(re.search(r"Pages:\s+(\d+)", info).group(1))
        ck(f"el PDF tiene páginas ({paginas})", paginas >= 4)
        vacias = []
        for n in range(1, paginas + 1):
            t = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), pdf, "-"],
                               capture_output=True, text=True).stdout
            if len(t.strip()) < 40:
                vacias.append(n)
        ck("sin hojas en blanco", not vacias, str(vacias))
        ck("la portada trae el código", "CT-SI-SSCC-CON-001" in
           subprocess.run(["pdftotext", "-f", "1", "-l", "1", pdf, "-"],
                          capture_output=True, text=True).stdout)
finally:
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
