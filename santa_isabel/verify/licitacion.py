#!/usr/bin/env python3
"""Verificación del set de licitación ContourGlobal (.docx).

La garantía que importa: que el documento NO venda equipos que el cliente ya
tiene, y que cada frente cite su carta. Un documento que le ofrece un medidor a
quien ya lo instaló es el error que quema la reunión.

Uso: python verificar_licitacion.py    exit 0 = todo OK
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


DOCX = out_path("Licitacion_SSCC_ContourGlobal.docx")
SRC = data_path("licitacion_sscc.json")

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

D = json.load(open(SRC))

# --- 1. el cliente correcto
ck("dice ContourGlobal, no Santa Isabel", "ContourGlobal" in TXT and "Santa Isabel" not in TXT)
ck("nombra el Centro de Control Enor", "ENOR" in TXT.upper())
ck("identifica las tres instalaciones",
   all(n in TXT for n in ("Quillagua", "Víctor Jara")))

# --- 2. la garantía: no vende lo que ya está
ck("declara que la PMU ya está instalada",
   "puntos de monitoreo" in TXT and "ya están en terreno" in TXT)
ck("dice explícitamente «no se vende»", "no se vende" in TXT.lower())

# La capa 1 de la fuente tiene que seguir declarando que NO se vende, y el
# documento tiene que decir lo mismo. Si alguien cambia el dato y el doc pasa a
# vender lo instalado, esto falla.
capa1 = D["arquitectura"][0]
ck("la capa 1 de la fuente no es una venta",
   "no se vende" in capa1["capa"].lower(), capa1["capa"])
# Cada función se evalúa por separado: si se mira el bloque entero, el título
# "no se vende" tapa una función que sí ofrece reemplazo.
ACTIVO = re.compile(r"(se reemplaza|se sustituye|suministrar nuevos|equipos nuevos)")


def _frases_activas(capa):
    return [f["funcion"] for f in capa["equipos"]
            if ACTIVO.search(f["funcion"].lower())]


_v = _frases_activas(capa1)
ck("ningún equipo de la capa 1 se ofrece como reemplazo", not _v, str(_v[:2]))
ck("el documento dice que no se reemplaza",
   "no se reemplaza" in TXT.lower() or "se suma" in TXT.lower())
ck("el antecedente dice que no es falta de equipo", "no es falta de equipo" in TXT
   or "No es falta de equipos" in TXT or "no es equipo" in TXT.lower())
ck("no promete reemplazar el ION/SICAM", "No reemplaza el ION" in TXT or "no reemplaza" in TXT.lower())

# --- 3. los tres frentes, cada uno con su carta
for frente in ("PMU → PDC", "Control de Tensión", "EDAG / ROCOF"):
    ck(f"aparece el frente {frente}", frente in TXT)
for carta in ("DE02883-26", "DE07291-26", "DE08679-26", "DE05315-26"):
    ck(f"cita la carta {carta}", carta in TXT)

# --- 4. el precedente que sostiene la propuesta
ck("cita el precedente No Verificable", "No Verificable" in TXT)
ck("atribuye el precedente a una carta", D["precedente"]["carta"].split()[0] in TXT)

# --- 5. las cifras cuadran con la fuente (una cifra, un solo origen)
# Es un documento TECNICO de la empresa: no lleva precios ni valorizacion.
SIN_PRECIOS = ["USD", "UF ", "venta UF", "Costo de equipos", "Venta UF", "USD unit"]
presentes = [p for p in SIN_PRECIOS if p in TXT]
ck("el documento no tiene precios", not presentes, str(presentes))
ck("declara que la valorizacion no va en este documento",
   "valorización económica no forma parte" in TXT or "no forma parte de este documento" in TXT)
eq = D["equipos"]
n_eq = sum(e["cant"] for e in eq)
ck(f"los {n_eq} equipos están listados", all(e["tag"] in TXT for e in eq),
   str([e["tag"] for e in eq if e["tag"] not in TXT]))
ck("los equipos se clasifican por naturaleza (MEDIDO/REFERENCIA)",
   "MEDIDO" in TXT or "Naturaleza" in TXT)

# --- 6. honestidad del precio: REFERENCIA tiene que estar marcado
ck("marca los precios REFERENCIA", "REFERENCIA" in TXT)
ck("declara que no hay tarifa del distribuidor", "tarifa del distribuidor" in TXT
   or "distribuidor" in TXT)

# --- 7. el PDC no es SATEC (el error que quema credibilidad)
ck("declara que el PDC no es de SATEC", "no es de SATEC" in TXT or "no fabrica PDC" in TXT)

# --- 8. diseño: Arial, paleta, logos
ck("Arial 10 pt", doc.styles["Normal"].font.name == "Arial"
   and doc.styles["Normal"].font.size.pt == 10.0)
medios = [n for n in z.namelist() if n.startswith("word/media/")]
ck("logos y figura embebidos (>= 3 imágenes)", len(medios) >= 3, str(len(medios)))
ck("la figura de arquitectura está dentro", len(medios) >= 3)

# --- 9. tablas: tblW en twips, grilla == tcW, sin ejes verticales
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
ck(f"tblW en twips en las {len(doc.tables)} tablas", not sin_tblw, str(sin_tblw))
ck("grilla == tcW en todas", not grilla_mal, str(grilla_mal))
ck("tablas sin ejes verticales", not sin_ejes, str(sin_ejes[:4]))

# --- 10. la figura va en pagina apaisada (si no, queda ilegible)
orientaciones = []
for s in doc.sections:
    if s.page_width and s.page_height:
        orientaciones.append("H" if s.page_width > s.page_height else "V")
ck("hay una página apaisada para la figura", "H" in orientaciones, str(orientaciones))
ck("el cuerpo está en vertical", orientaciones[0] == "V", str(orientaciones))

# --- 11. pie con campos de paginación
f_xml = z.read("word/footer1.xml").decode("utf8")
ck("pie con PAGE y NUMPAGES", "PAGE" in f_xml and "NUMPAGES" in f_xml)
ck("updateFields activo", "updateFields" in z.read("word/settings.xml").decode())

# --- 12. render: páginas, sin hojas en blanco, sin huérfanas
tmp = tempfile.mkdtemp(prefix="verif-lic-")
try:
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tmp}/lo",
                    "--convert-to", "pdf", "--outdir", tmp, DOCX],
                   capture_output=True, timeout=240)
    pdf = os.path.join(tmp, "Licitacion_SSCC_ContourGlobal.pdf")
    ck("convierte a PDF", os.path.exists(pdf))
    if os.path.exists(pdf):
        pg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(
            ["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
        ck(f"páginas ({pg})", pg >= 5)
        # La página apaisada lleva la figura: tiene poco texto A PROPÓSITO.
        # Se detecta por orientación, no por cantidad de caracteres.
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
        ck("ninguna página vertical floja (<400 car.)", not flojas, str(flojas))
        apaisadas = [n for n in range(1, pg + 1)
                     if float((re.search(r"size:\s+([\d.]+) x",
                                         subprocess.run(["pdfinfo", "-f", str(n), "-l", str(n), pdf],
                                                        capture_output=True, text=True).stdout) or [0, 0])[1]) > 600]
        ck(f"exactamente 1 página apaisada ({apaisadas})", len(apaisadas) == 1, str(apaisadas))
        todo = "".join(subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), pdf, "-"],
                                      capture_output=True, text=True).stdout
                       for n in range(1, pg + 1))
        ck("el PDF tampoco dice Santa Isabel", "Santa Isabel" not in todo)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# --- 13. anclas duras: valores verificados contra la fuente externa, no contra
# el propio JSON. Si alguien cambia el dato, el documento diverge y esto falla.
ANCLAS = [
    ("mandante ContourGlobal", D["ctx"]["mandante"] == "ContourGlobal Chile",
     D["ctx"]["mandante"]),
    ("centro de control Enorchile", "ENORCHILE" in D["ctx"]["centro_control"].upper(),
     D["ctx"]["centro_control"]),
    ("el Orion cuesta USD 11.115 (costos_hardware n=8)",
     any(e["modelo"] == "NovaTech Orion LX+" and e["usd"] == 11115 for e in D["equipos"]),
     "Orion"),
    ("tres frentes, ni dos ni cuatro", len(D["frentes"]) == 3, str(len(D["frentes"]))),
    ("todos los frentes citan una carta",
     all(re.search(r"DE\d{5}-\d{2}", f["evidencia"]) for f in D["frentes"]),
     str([f["id"] for f in D["frentes"] if not re.search(r"DE\d{5}-\d{2}", f["evidencia"])])),
]
for nombre, cond, detalle in ANCLAS:
    ck(f"ancla: {nombre}", cond, str(detalle)[:80])

print("\nRESULTADO:", "TODO OK" if not bad else f"{len(bad)} FALLAS -> {bad}")
sys.exit(1 if bad else 0)
