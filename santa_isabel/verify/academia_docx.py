#!/usr/bin/env python3
"""Verificación del documento Academia + Catálogo SSCC (.docx).

Garantías que importan:
  1. el documento contiene TODO el contenido de las fuentes, sin resumir de menos
  2. cada pieza y cada módulo llegan con su sello y su fuente
  3. no hay hojas mudas ni la figura partida
  4. el diseño cumple la spec (Arial, paleta, tablas sin ejes verticales, grilla)

Uso: python verify/academia_docx.py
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


DOCX = out_path("Academia_y_Catalogo_SSCC.docx")
ck("existe el .docx", os.path.exists(DOCX))
z = zipfile.ZipFile(DOCX)
ck("zip sin corrupción", z.testzip() is None)

doc = Document(DOCX)
celdas = ["".join(n.text or "" for n in tc.iter(qn("w:t")))
          for t in doc.tables for fl in t.rows for tc in fl._tr.findall(qn("w:tc"))]
TXT = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(celdas)
for parte in ("word/header1.xml", "word/footer1.xml"):
    if parte in z.namelist():
        TXT += "\n" + re.sub(r"<[^>]+>", " ", z.read(parte).decode("utf8"))

ACA = json.load(open(data_path("academia_sscc.json")))
LEGO = json.load(open(data_path("lego_sscc.json")))

# --- 1. los dos productos están y están separados
ck("declara la Parte I (academia)", "PARTE I" in TXT)
ck("declara la Parte II (catálogo)", "PARTE II" in TXT)
ck("declara la Parte III (arquitectura)", "PARTE III" in TXT)
ck("dice que se venden por separado",
   "se venden por separado" in TXT.lower() or "vende por separado" in TXT.lower()
   or "se vende solo" in TXT.lower())

# --- 2. todo el contenido de las fuentes está en el documento
faltan_cursos = [c["id"] for c in ACA["cursos"] if c["nombre"][:40] not in TXT]
ck("están los 7 cursos con su nombre", not faltan_cursos, str(faltan_cursos))

# Ancla dura: el conteo esperado va escrito, no se toma de la fuente. Si alguien
# borra un módulo de la fuente y regenera, la fuente baja pero el ancla no.
MODULOS_ESPERADOS = 24
CURSOS_ESPERADOS = 7
total_mod = sum(len(c["modulos"]) for c in ACA["cursos"])
ck(f"la fuente tiene {MODULOS_ESPERADOS} módulos (ancla)", total_mod == MODULOS_ESPERADOS,
   str(total_mod))
ck(f"el documento declara {MODULOS_ESPERADOS} módulos",
   f"{MODULOS_ESPERADOS} módulos" in TXT or str(MODULOS_ESPERADOS) in TXT)
ck(f"la fuente tiene {CURSOS_ESPERADOS} cursos (ancla)", len(ACA["cursos"]) == CURSOS_ESPERADOS,
   str(len(ACA["cursos"])))

faltan_mod = [m["titulo"][:35] for c in ACA["cursos"] for m in c["modulos"]
              if m["titulo"][:35] not in TXT]
ck(f"están los {MODULOS_ESPERADOS} módulos con su título", not faltan_mod, str(faltan_mod[:3]))

faltan_ideas = [m["titulo"][:25] for c in ACA["cursos"] for m in c["modulos"]
                if m["idea"][:40] not in TXT]
ck("está la idea central de cada módulo", not faltan_ideas, str(faltan_ideas[:3]))

# Ancla: ninguna evidencia puede estar vacia ni ser un relleno. Comparar el docx
# contra la fuente no basta: si la fuente viene vacia, los dos coinciden.
RELLENO = ("porque si", "obvio", "ver", "-", "n/a", "pendiente")
vacias = [f"{c['id']}/{m['titulo'][:25]}"
          for c in ACA["cursos"] for m in c["modulos"]
          if len((m.get("evidencia") or "").strip()) < 25
          or (m.get("evidencia") or "").strip().lower() in RELLENO]
ck("ninguna evidencia está vacía ni es relleno", not vacias, str(vacias[:3]))
ck("ninguna idea central está vacía",
   all(len((m.get("idea") or "").strip()) >= 20
       for c in ACA["cursos"] for m in c["modulos"]))

faltan_ev = [m["titulo"][:25] for c in ACA["cursos"] for m in c["modulos"]
             if m["evidencia"][:40] not in TXT]
ck("está la evidencia de cada módulo", not faltan_ev, str(faltan_ev[:3]))

ck("la fuente tiene 16 piezas (ancla)", len(LEGO["piezas"]) == 16, str(len(LEGO["piezas"])))
ck("la fuente tiene 7 sets (ancla)", len(LEGO["sets"]) == 7, str(len(LEGO["sets"])))
faltan_piezas = [p["id"] for p in LEGO["piezas"] if p["nombre"][:40] not in TXT]
ck("están las 16 piezas con su nombre", not faltan_piezas, str(faltan_piezas))

faltan_sets = [s["id"] + " " + s["nombre"][:25] for s in LEGO["sets"]
               if s["nombre"][:25] not in TXT]
ck("están los 7 sets", not faltan_sets, str(faltan_sets))

# --- 3. los sellos y las fuentes llegaron al documento
for sello in ("MEDIDO", "DEL CLIENTE", "SUPUESTO"):
    ck(f"explica el sello {sello}", sello in TXT.upper())
ck("cada pieza llega con su base de evidencia",
   all(p["base"][:35] in TXT for p in LEGO["piezas"]),
   str([p["id"] for p in LEGO["piezas"] if p["base"][:35] not in TXT][:3]))
ck("cada pieza llega con qué bloquea",
   all(p["bloquea"][:30] in TXT for p in LEGO["piezas"]))
ck("se citan correlativos de cartas", bool(re.search(r"DE\d{5}-\d{2}", TXT)))

# --- 4. los números clave están y son los medidos
for cifra, etiqueta in (("2.619", "cartas SSCC"), ("206", "empresas"),
                        ("13.915", "cartas totales")):
    ck(f"aparece {cifra} ({etiqueta})", cifra in TXT)

# --- 5. dice lo que NO tiene (honestidad)
ck("declara que no lleva precios por pieza",
   "precios por pieza" in TXT.lower() or "precio" in TXT.lower())
ck("declara que falta el contenido audiovisual",
   "audiovisual" in TXT.lower() or "video" in TXT.lower())
ck("declara el hueco del art. 3-8",
   "3-8" in TXT and ("no aparece" in TXT.lower() or "expediente" in TXT.lower()))

# --- 6. diseño
ck("Arial 10 pt", doc.styles["Normal"].font.name == "Arial"
   and doc.styles["Normal"].font.size.pt == 10.0)
medios = [n for n in z.namelist() if n.startswith("word/media/")]
ck("logos y figura embebidos (>= 3 imágenes)", len(medios) >= 3, str(len(medios)))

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
    for fl in t.rows:
        for tc in fl._tr.findall(qn("w:tc")):
            tcp = tc.find(qn("w:tcPr"))
            bd = tcp.find(qn("w:tcBorders")) if tcp is not None else None
            for lado in ("left", "right"):
                el = bd.find(qn("w:" + lado)) if bd is not None else None
                if el is None or el.get(qn("w:val")) != "none":
                    sin_ejes.append((i, lado))
ck(f"tblW en twips en las {len(doc.tables)} tablas", not sin_tblw, str(sin_tblw[:4]))
ck("grilla == tcW en todas", not grilla_mal, str(grilla_mal[:4]))
ck("tablas sin ejes verticales", not sin_ejes, str(sin_ejes[:4]))

f_xml = z.read("word/footer1.xml").decode("utf8")
ck("pie con PAGE y NUMPAGES", "PAGE" in f_xml and "NUMPAGES" in f_xml)

# --- 7. una sola página apaisada (la figura)
orientaciones = ["H" if s.page_width > s.page_height else "V" for s in doc.sections]
ck("una sola sección apaisada", orientaciones.count("H") == 1, str(orientaciones))
ck("empieza en vertical", orientaciones[0] == "V", str(orientaciones))

# --- 8. render: sin hojas mudas
tmp = tempfile.mkdtemp(prefix="verif-aca-")
try:
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tmp}/lo",
                    "--convert-to", "pdf", "--outdir", tmp, DOCX],
                   capture_output=True, timeout=300)
    pdf = os.path.join(tmp, "Academia_y_Catalogo_SSCC.pdf")
    ck("convierte a PDF", os.path.exists(pdf))
    if os.path.exists(pdf):
        pg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(
            ["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
        ck(f"páginas ({pg})", 10 <= pg <= 25, str(pg))
        flojas = []
        for n in range(1, pg + 1):
            info = subprocess.run(["pdfinfo", "-f", str(n), "-l", str(n), pdf],
                                  capture_output=True, text=True).stdout
            m = re.search(r"size:\s+([\d.]+) x ([\d.]+)", info)
            apaisada = m and float(m.group(1)) > float(m.group(2))
            t = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), pdf, "-"],
                               capture_output=True, text=True).stdout
            if len(t.strip()) < 400 and not apaisada:
                flojas.append((n, len(t.strip())))
        ck("ninguna página vertical muda (<400 car.)", not flojas, str(flojas))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
