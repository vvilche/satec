#!/usr/bin/env python3
"""Verificación de la RFI genérica de Servicios Complementarios (.docx).

La garantía que importa: que NO quede nada de Santa Isabel ni del expediente de
esa planta. Una plantilla con datos de un cliente no se puede enviar a otro.

Uso: python verificar_rfi.py     exit 0 = todo OK
"""
import json
import os
import re
import shutil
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


DOCX = out_path("RFI_SSCC_CONECTA.docx")
SRC = data_path("rfi_sscc.json")

# --- 1. existe y es válido
ck("existe out/RFI_SSCC_CONECTA.docx", os.path.exists(DOCX))
z = zipfile.ZipFile(DOCX)
ck("zip sin corrupción", z.testzip() is None)

doc = Document(DOCX)
celdas = ["".join(n.text or "" for n in tc.iter(qn("w:t")))
          for t in doc.tables for fila in t.rows for tc in fila._tr.findall(qn("w:tc"))]
TXT = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(celdas)
# incluye encabezado y pie
for parte in ("word/header1.xml", "word/footer1.xml"):
    if parte in z.namelist():
        TXT += "\n" + re.sub(r"<[^>]+>", "", z.read(parte).decode("utf8"))

# --- 2. LA GARANTÍA: nada de Santa Isabel ni de su expediente
PROHIBIDO = {
    "Santa Isabel": "Santa Isabel", "TSGF": "TSGF",
    "incumbente Saturn": "Saturn", "Estudios Eléctricos": "Estudios Eléctricos",
    "158,75 MW": "158,75", "26 inversores": "26 inversores",
    "trafo T27": "T27", "banco de 13 Mvar": "13 Mvar",
    "Gap 8": "Gap 8", "Gap 9": "Gap 9", "Gap 10": "Gap 10",
    "Gap 13": "Gap 13", "Gap 14": "Gap 14",
    "plano ACSLD-201": "ACSLD", "doc 262443": "262443", "doc 344920": "344920",
    "S/E Ana María": "Ana María", "María Elena": "María Elena",
    "cartas DE05186": "DE05186", "cartas DE06777": "DE06777",
}
colados = {k: v for k, v in PROHIBIDO.items() if v in TXT}
ck("sin rastro de Santa Isabel ni de su expediente", not colados, str(list(colados)))

# --- 3. es genérica: el mandante queda como campo a completar
ck("el encabezado dice MANDANTE, no un cliente", "MANDANTE" in TXT)
ck("la portada deja línea para el mandante", "Dirigido a" in TXT)
ck("la portada deja línea para la instalación", "Instalación" in TXT)
ck("no hay un nombre de cliente cableado",
   all(n not in TXT for n in ("TSGF SpA", "CONECTA es el oferente")))

# --- 4. cubre los servicios del corpus, no solo los de una planta solar
D = json.load(open(SRC))
R = D["resumen"]
for servicio, patron in (("CPF", "CPF"), ("CSF-AGC", "CSF"), ("tensión", "tensión"),
                         ("reactiva", "reactiva"), ("modelos", "modelos"),
                         ("almacenamiento", "almacenamiento")):
    ck(f"cubre {servicio}", patron.lower() in TXT.lower())

# --- 5. las 31 preguntas están, idénticas a la fuente
QS = [p for b in D["bloques"] for p in b["preguntas"]]
ck(f"{len(QS)} preguntas en la fuente", len(QS) == 31, str(len(QS)))
ck("todas en el .docx", all(p["n"] in TXT for p in QS),
   str([p["n"] for p in QS if p["n"] not in TXT][:5]))
ck("texto de cada pregunta es el de la fuente",
   all(p["q"][:40] in TXT for p in QS),
   str([p["n"] for p in QS if p["q"][:40] not in TXT][:5]))
ck("prioritarias marcadas", TXT.count("(prioritaria)") == R["prioritarias"],
   f"{TXT.count('(prioritaria)')} vs {R['prioritarias']}")

# --- 6. diseño: Arial, paleta, logos
ck("Arial 10 pt", doc.styles["Normal"].font.name == "Arial"
   and doc.styles["Normal"].font.size.pt == 10.0)
doc_xml = z.read("word/document.xml").decode("utf8")
ck("paleta 1F3864 y 3FA9BE", "1F3864" in doc_xml and "3FA9BE" in doc_xml)
medios = [n for n in z.namelist() if n.startswith("word/media/")]
ck("2 logos embebidos (banda + encabezado)", len(medios) == 2, str(medios))

# --- 7. tablas: tblW en twips y grilla == tcW
sin_tblw, grilla_mal, sin_ejes = [], [], []
for i, t in enumerate(doc.tables):
    pr = t._tbl.tblPr
    w = pr.find(qn("w:tblW")) if pr is not None else None
    if w is None or w.get(qn("w:type")) != "dxa":
        sin_tblw.append(i)
    g = [int(x.get(qn("w:w"))) for x in t._tbl.tblGrid.findall(qn("w:gridCol"))]
    c = [int(tc.find(qn("w:tcPr")).find(qn("w:tcW")).get(qn("w:w")))
         for tc in t.rows[0]._tr.findall(qn("w:tc"))]
    if g != c:
        grilla_mal.append(i)
    for fila in t.rows:
        for tc in fila._tr.findall(qn("w:tc")):
            tcp = tc.find(qn("w:tcPr"))
            bd = tcp.find(qn("w:tcBorders")) if tcp is not None else None
            for lado in ("left", "right"):
                el = bd.find(qn("w:" + lado)) if bd is not None else None
                if el is None or el.get(qn("w:val")) != "none":
                    sin_ejes.append((i, lado))
ck("todas las tablas con tblW en twips", not sin_tblw, str(sin_tblw))
ck("grilla == tcW en todas", not grilla_mal, str(grilla_mal))
ck("tablas sin ejes verticales", not sin_ejes, str(sin_ejes[:4]))

# --- 8. pie con campos de paginación
f_xml = z.read("word/footer1.xml").decode("utf8")
ck("pie con PAGE y NUMPAGES", "PAGE" in f_xml and "NUMPAGES" in f_xml)
ck("updateFields activo", "updateFields" in z.read("word/settings.xml").decode())

# --- 9. render: páginas y sin hojas en blanco
tmp = tempfile.mkdtemp(prefix="verif-rfi-")
try:
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tmp}/lo",
                    "--convert-to", "pdf", "--outdir", tmp, DOCX],
                   capture_output=True, timeout=180)
    pdf = os.path.join(tmp, "RFI_SSCC_CONECTA.pdf")
    ck("convierte a PDF", os.path.exists(pdf))
    if os.path.exists(pdf):
        pg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(
            ["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
        ck(f"páginas ({pg})", pg >= 3)
        vacias = [n for n in range(1, pg + 1) if len(subprocess.run(
            ["pdftotext", "-f", str(n), "-l", str(n), pdf, "-"],
            capture_output=True, text=True).stdout.strip()) < 40]
        ck("sin hojas en blanco", not vacias, str(vacias))
        # el render tampoco debe traer el nombre del cliente anterior
        todo = "".join(subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), pdf, "-"],
                                      capture_output=True, text=True).stdout
                       for n in range(1, pg + 1))
        ck("el PDF no trae Santa Isabel", "Santa Isabel" not in todo)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
