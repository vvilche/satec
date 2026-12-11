#!/usr/bin/env python3
"""Genera dos PDF paginados desde los datos ya verificados:

  1. Entregable_CSES_Hector_Carlos.pdf  — completo: laboratorio, cursos, perfil del alumno y modelo.
  2. Entregable_SATEC_Edgar.pdf         — extracto: qué se pide, qué se da, y el mercado que abre.

Lee dato_laboratorio.json (propuesta de laboratorio) y dato_roadmap.json (cursos), los cruza,
y escribe HTML de hoja carta + PDF con Chrome headless. No inventa: todo sale de esos dos JSON.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(AQUI, "..", "laboratorio_satec_usach", "dato_laboratorio.json")
ROAD = os.path.join(AQUI, "..", "roadmap_satec_usach", "dato_roadmap.json")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FECHA = "diciembre de 2026"


def e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


CSS = """
@page { size: letter; margin: 20mm 18mm 18mm 18mm; }
@page :first { margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family: Georgia, 'Times New Roman', serif; font-size:10.5pt;
  line-height:1.55; color:#1b2430; }
h1,h2,h3,h4,.kicker,.meta { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.portada { height:279mm; padding:34mm 22mm; page-break-after:always;
  background:#0f1216; color:#e8eef5; position:relative; }
.portada .kicker { font-size:9.5pt; letter-spacing:2.4px; text-transform:uppercase;
  color:#4aa8e0; margin-bottom:10mm; }
.portada h1 { font-size:27pt; font-weight:600; letter-spacing:-.6px; margin:0 0 6mm; line-height:1.18; }
.portada .sub { font-size:12.5pt; color:#9fb0c2; max-width:130mm; line-height:1.5; }
.portada .para { margin-top:14mm; padding:6mm 8mm; border-left:3px solid #38c98a;
  background:rgba(255,255,255,.04); font-size:11pt; }
.portada .para .l { font-size:9pt; letter-spacing:1.4px; text-transform:uppercase;
  color:#7f8fa3; margin-bottom:3mm; }
.portada .para strong { color:#fff; font-weight:600; }
.portada .pie { position:absolute; bottom:26mm; left:22mm; right:22mm;
  border-top:1px solid #2a333f; padding-top:5mm; font-size:9pt; color:#7f8fa3;
  display:flex; justify-content:space-between; }
h2 { font-size:15pt; font-weight:600; margin:0 0 4mm; padding-bottom:2.5mm;
  border-bottom:1.5px solid #d8dee6; color:#0f1216; page-break-after:avoid; }
h2 .n { color:#4aa8e0; font-size:10pt; margin-right:3mm; letter-spacing:1px; }
h3 { font-size:11pt; font-weight:600; margin:7mm 0 3mm; color:#1b2430; page-break-after:avoid; }
h4 { font-size:9.5pt; font-weight:600; text-transform:uppercase; letter-spacing:.8px;
  color:#5a6b7d; margin:5mm 0 2mm; page-break-after:avoid; }
p { margin:0 0 3.5mm; text-align:justify; }
ul { margin:0 0 3.5mm; padding-left:6mm; }
li { margin-bottom:1.8mm; }
table { width:100%; border-collapse:collapse; font-size:8.6pt; margin:3mm 0 5mm;
  font-family:-apple-system,'Helvetica Neue',Arial,sans-serif; page-break-inside:avoid; }
th { text-align:left; background:#eef2f7; font-weight:600; font-size:8pt;
  text-transform:uppercase; letter-spacing:.5px; color:#42536b; padding:2.2mm 2.5mm;
  border-bottom:1.2px solid #c9d3df; }
td { padding:2.2mm 2.5mm; border-bottom:.6px solid #dde4ec; vertical-align:top; }
.sec { page-break-before:always; }
.sec > h2 + p.lead { page-break-after:avoid; }
.junta { page-break-inside:avoid; }
.sec-flujo { page-break-before:always; }
.sec-flujo .junta { page-break-inside:auto; }
thead { display:table-header-group; }
tr { page-break-inside:avoid; }
.caja, .firma, .kpi { page-break-inside:avoid; }
.firma { page-break-before:avoid; }
h3, h4 { break-after:avoid; }
.lead { font-size:11pt; color:#33414f; }
.kpi { display:flex; gap:4mm; margin:4mm 0 5mm; }
.kpi div { flex:1; border:1px solid #d8dee6; border-radius:2mm; padding:3mm 3.5mm; }
.kpi .l { font-size:7.5pt; text-transform:uppercase; letter-spacing:.7px; color:#6b7c90; }
.kpi .v { font-size:17pt; font-weight:600; color:#0f1216; font-family:-apple-system,sans-serif; }
.kpi .p { font-size:8pt; color:#6b7c90; }
.caja { border-left:3px solid #4aa8e0; background:#f4f8fc; padding:3.5mm 4.5mm; margin:3mm 0 5mm; }
.caja.verde { border-color:#2ba874; background:#f2faf6; }
.caja.ambar { border-color:#d19a2e; background:#fdf9ef; }
.caja.roja { border-color:#c9534a; background:#fdf3f2; }
.caja .t { font-size:8pt; text-transform:uppercase; letter-spacing:.8px; color:#5a6b7d;
  margin-bottom:2mm; font-family:-apple-system,sans-serif; font-weight:600; }
.fuente { font-size:8pt; color:#7c8b9c; border-top:.6px solid #e2e8ef; padding-top:2mm; margin-top:3mm; }
.chip { display:inline-block; font-family:-apple-system,sans-serif; font-size:7.5pt;
  background:#e8f1f9; color:#2b6d99; padding:.6mm 2mm; border-radius:1mm; margin-right:1.5mm; }
.num { font-variant-numeric:tabular-nums; }
.firma { margin-top:12mm; font-size:9.5pt; }
.firma .nom { font-weight:600; margin-top:8mm; }
.toc { font-size:10pt; }
.toc div { padding:1.8mm 0; border-bottom:.6px dotted #ccd5e0; display:flex; justify-content:space-between; }
.toc .t { color:#33414f; }
.toc .pg { color:#8b9aab; font-variant-numeric:tabular-nums; }
"""


def cargar():
    lab = json.load(open(LAB, encoding="utf-8"))
    road = json.load(open(ROAD, encoding="utf-8"))
    return lab, road


def portada(kicker, titulo, sub, para_l, para_v, pie_izq, pie_der):
    return f"""
<div class="portada">
  <div class="kicker">{e(kicker)}</div>
  <h1>{e(titulo)}</h1>
  <div class="sub">{e(sub)}</div>
  <div class="para">
    <div class="l">{e(para_l)}</div>
    {para_v}
  </div>
  <div class="pie"><span>{e(pie_izq)}</span><span>{e(pie_der)}</span></div>
</div>"""



def tabla(cabs, filas):
    th = "".join(f"<th>{e(c)}</th>" for c in cabs)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"


def tabla_equipos(lab):
    es = lab["equipos_solicitados"]
    filas = []
    for f in es["filas"]:
        marca = "" if f["imprescindible"] else '<span class="chip">opcional</span>'
        filas.append([
            f'<span class="num">{f["cant"]}</span>',
            f'<strong>{e(f["equipo"])}</strong> {marca}',
            e(f["detalle"]),
            e(f["banco"]),
            "".join(f'<span class="chip">{e(c)}</span>' for c in f["cursos"]),
        ])
    tot = sum(f["cant"] for f in es["filas"])
    imp = sum(f["cant"] for f in es["filas"] if f["imprescindible"])
    bloque = tabla(["Cant.", "Equipo", "Especificación", "Banco", "Cursos"], filas)
    bloque += "<h4>Software</h4>"
    bloque += tabla(["Cant.", "Item", "Para qué"],
                    [[f'<span class="num">{s["cant"]}</span>', f'<strong>{e(s["item"])}</strong>', e(s["detalle"])]
                     for s in es["software"]])
    bloque += "<h4>Servicios</h4>"
    bloque += tabla(["Item", "Alcance"],
                    [[f'<strong>{e(s["item"])}</strong>', e(s["detalle"])] for s in es["servicios"]])
    bloque += f'<p>{e(es["criterio_cantidad"])} Total: <strong>{tot} unidades</strong>, de las cuales <strong>{imp} son imprescindibles</strong> y el resto, opcionales.</p>'
    bloque += "<h4>Lo que no se pide</h4>"
    bloque += "<ul>" + "".join(f"<li>{e(x)}</li>" for x in es["no_se_pide"]) + "</ul>"
    bloque += f'<div class="fuente">{e(es["fuente"])}</div>'
    return bloque


def kpis(items):
    return '<div class="kpi">' + "".join(
        f'<div><div class="l">{e(l)}</div><div class="v">{e(v)}</div><div class="p">{e(p)}</div></div>'
        for l, v, p in items) + "</div>"


# ---------------------------------------------------------------- entregable CSES
def doc_cses(lab, road):
    firma_rol = "Universidad de Santiago de Chile · laboratorio de instrumentación"
    cursos = road["cursos"]
    bancos = lab["laboratorio"]["bancos"]

    filas_bancos = [[
        e(b["id"]), f'<strong>{e(b["nombre"])}</strong>',
        e("; ".join(b["equipos"])), e(b["habilita"]), e(b["reusa"]),
    ] for b in bancos]

    # Compacto para el PDF: el "qué enseña" completo vive en el HTML; aquí va en una línea.
    filas_cursos = [[
        e(c["id"]), f'<strong>{e(c["nombre"])}</strong>', e(c["que_ensena"].split(".")[0] + "."),
        e(c["forma"]), e(c["equipo_que_habilita"]),
    ] for c in cursos]

    filas_perf = [[f'<strong>{e(x["rol"])}</strong>', e(x["dedicacion"]),
                   e(x["perfil"]), e(x["por_que"])] for x in lab["perfiles"]]

    prods = lab["oferta_academica"]["productos"]
    filas_prod = [[f'<strong>{e(q["nombre"])}</strong>', e(q["formato"]), e(q["publico"]),
                   f'<span class="num">{e(q["precio"]["valor"])}</span><br><span style="font-size:7.5pt;color:#7c8b9c">{e(q["precio"]["tipo"])}</span>',
                   e(q["riesgo"].split(".")[0] + ".")] for q in prods]

    a1 = road["roadmap"]["anio_1"]
    filas_rm = [[e(m["mes"]), e(m["hito"]), f'<span class="num">{m["alumnos"]}</span>', e(m["estado"])]
                for m in a1]

    filas_ley = [[f'<strong>{e(l["n"])}</strong>', e(l["que_exige"]),
                  "".join(f'<span class="chip">{e(c)}</span>' for c in l["cursos"])]
                 for l in road["cobertura_normativa"]["leyes"]]

    caso = [c for c in cursos if c.get("caso")]
    bloque_caso = ""
    if caso:
        cs = caso[0]["caso"]
        bloque_caso = f"""
<div class="caja verde">
  <div class="t">Caso real anonimizado · {e(caso[0]['nombre'])}</div>
  <p>{e(cs['que_es'])}</p>
  <p style="margin-bottom:0;font-size:9pt;color:#5a6b7d">{e(cs['anonimizacion'])}</p>
</div>"""

    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{portada(
  "Laboratorio de la Universidad de Santiago",
  "Laboratorio de instrumentación SATEC: propuesta, cursos y modelo",
  "Qué equipos, qué se enseña con ellos, a quién, y cómo se sostiene el laboratorio sin depender de una sola fuente de ingreso.",
  "Para",
  f"<strong>Héctor Cheza y Carlos Fuentes</strong><br>Equipo del laboratorio<br><br>Documento de trabajo para la conversación con la USACH y con SATEC. Los cursos se plantean a la Universidad.",
  "CONECTA Ingeniería no participa del modelo: el documento no incluye su rol.",
  FECHA)}

<div class="sec">
<h2><span class="n">01</span>Resumen</h2>
<p class="lead">El laboratorio de la USACH ya tiene los bancos de ensayo y la capacidad técnica. Lo que le falta es la capa de medición: no hay analizadores de clase A declarados, la instrumentación de PMU está incompleta y el inventario reconoce que el SCADA "requiere actualización a IEC 61850".</p>
<p>La propuesta es que SATEC done los equipos de esa capa, y que el laboratorio dicte con ellos ocho cursos anclados en leyes y normas chilenas. La donación construye el canal y los cursos lo califican.</p>
{kpis([("Cursos", str(len(cursos)), "cada uno atado a un equipo"),
       ("Bancos", str(len(bancos)), "sobre lo que ya existe"),
       ("Equipos SATEC", str(len(road["equipos_y_su_curso"])), "todos con curso asignado"),
       ("Alumnos a 3 años", "400–480", "estimado de dimensionamiento")])}
<div class="caja">
  <div class="t">La tesis</div>
  <p style="margin-bottom:0">{e(road['tesis']['en_una_frase'])}</p>
</div>
<h4>Contenido</h4>
<div class="toc">
  <div><span class="t">El laboratorio: cinco bancos, uno por currículo</span><span class="pg">3</span></div>
  <div><span class="t">Los ocho cursos y el equipo que cada uno justifica</span><span class="pg">5</span></div>
  <div><span class="t">Cobertura normativa: cada curso, su ley</span><span class="pg">7</span></div>
  <div><span class="t">Oferta académica y precio de mercado</span><span class="pg">8</span></div>
  <div><span class="t">Perfiles asociados</span><span class="pg">10</span></div>
  <div><span class="t">Roadmap de tres años</span><span class="pg">11</span></div>
  <div><span class="t">Modelo, riesgos y qué se decide con la USACH</span><span class="pg">12</span></div>
  <div><span class="t">Anexo: equipos solicitados</span><span class="pg">14</span></div>
</div>
</div>

<div class="sec">
<h2><span class="n">02</span>El laboratorio: cinco bancos, uno por currículo</h2>
<p class="lead">{e(lab['laboratorio']['principio'])}</p>
{tabla(["", "Banco", "Equipos", "Qué habilita", "Qué reutiliza"], filas_bancos)}
<h4>Dotación mínima para arrancar</h4>
<p>{e(lab['laboratorio']['dotacion_minima_para_arrancar']['nota'])}</p>
<ul>{''.join(f'<li>{e(x)}</li>' for x in lab['laboratorio']['dotacion_minima_para_arrancar']['equipos'])}</ul>
<div class="caja ambar">
  <div class="t">Brechas que esta propuesta cierra</div>
  <ul style="margin-bottom:0">{''.join(f'<li>{e(x)}</li>' for x in lab['laboratorio']['brechas_del_laboratorio_que_esta_propuesta_cierra'])}</ul>
</div>
<div class="fuente">Fuente: inventario de capacidades del laboratorio (CSESLAB/informe/contenido/03_inventario.md) y ficha de producto SATEC.</div>
</div>

<div class="sec-flujo">
<div class="junta">
<h2><span class="n">03</span>Los ocho cursos</h2>
<p class="lead">Cada curso existe porque hay un equipo que lo hace posible. Si un curso necesita otro instrumento, no está en este catálogo; si un equipo no tiene curso, no se pide.</p>
{tabla(["", "Curso", "Qué enseña", "Forma", "Equipo SATEC"], filas_cursos)}
</div>
{bloque_caso}
</div>

<div class="sec">
<h2><span class="n">04</span>Cobertura normativa</h2>
<p class="lead">Cada curso se ancla en una ley o norma concreta. El catálogo no vende cursos de instrumento: vende cumplimiento con instrumento.</p>
{tabla(["Ley o norma", "Qué exige", "Cursos"], filas_ley)}
<div class="caja roja">
  <div class="t">Lo que no se usa como gancho</div>
  <ul style="margin-bottom:0">{''.join(f'<li>{e(x)}</li>' for x in road['cobertura_normativa']['lo_que_no_se_usa_como_gancho'])}</ul>
</div>
</div>

<div class="sec">
<h2><span class="n">05</span>Oferta académica</h2>
<p class="lead">{e(lab['oferta_academica']['principio_de_diseno'])}</p>
<h4 style="margin-top:4mm">Ancla de precio de mercado</h4>
<p style="margin-bottom:1.5mm">{e(lab['oferta_academica']['ancla_de_precio_de_mercado']['descrito'])}</p>
{tabla(["Referencia", "Precio verificado", "Nivel"], [
  [e(lab['oferta_academica']['ancla_de_precio_de_mercado']['diplomado']['producto']),
   f"<strong>{e(lab['oferta_academica']['ancla_de_precio_de_mercado']['diplomado']['precio'])}</strong>",
   e(lab['oferta_academica']['ancla_de_precio_de_mercado']['diplomado']['nivel'])],
  [e(lab['oferta_academica']['ancla_de_precio_de_mercado']['curso_corto']['producto']),
   f"<strong>{e(lab['oferta_academica']['ancla_de_precio_de_mercado']['curso_corto']['precio'])}</strong>",
   e(lab['oferta_academica']['ancla_de_precio_de_mercado']['curso_corto']['nivel'])],
])}
<div class="caja" style="margin-top:0;page-break-inside:avoid">
  <div class="t">Implicancia</div>
  <p style="margin-bottom:0">{e(lab['oferta_academica']['ancla_de_precio_de_mercado']['implicancia'])}</p>
  <div class="fuente" style="margin-top:2mm;border:0;padding:0">Fuente: {e(lab['oferta_academica']['ancla_de_precio_de_mercado']['fuente'])}. Los precios de los cuatro productos son ESTIMADO de dimensionamiento.</div>
</div>
<h4>Los cuatro productos</h4>
{tabla(["Producto", "Formato", "Público", "Precio", "Riesgo"], filas_prod)}
</div>

<div class="sec">
<h2><span class="n">06</span>Perfiles asociados</h2>
<p class="lead">Sin coordinador académico dedicado, la oferta no se sostiene: los investigadores dictan, no coordinan. Es la primera contratación.</p>
{tabla(["Rol", "Dedicación", "Perfil", "Por qué"], filas_perf)}
</div>

<div class="sec">
<h2><span class="n">07</span>Roadmap de tres años</h2>
<p class="lead">Año 1 mes a mes. {e(road['roadmap']['nota_cohortes'])}</p>
{tabla(["Mes", "Hito", "Alumnos", "Estado"], filas_rm)}
<div class="caja">
  <div class="t">Años 2 y 3</div>
  <ul style="margin-bottom:0">
    <li><strong>Año 2:</strong> {e(road['roadmap']['anio_2']['cohortes'])}.</li>
    <li><strong>Año 3:</strong> {e(road['roadmap']['anio_3']['cohortes'])}.</li>
    <li><strong>Acumulado:</strong> {e(road['roadmap']['acumulado_3_anios'])}</li>
  </ul>
</div>
</div>

<div class="sec">
<h2><span class="n">08</span>Modelo, riesgos y lo que se decide con la USACH</h2>
<h4>Las tres fuentes de ingreso</h4>
{tabla(["Fuente", "Qué es", "Riesgo"], [[e(f["fuente"]), e(f["que_es"]), e(f["riesgo"])]
  for f in lab["modelo_de_negocio"]["tres_fuentes_de_ingreso"]])}
<p>{e(lab['modelo_de_negocio']['por_que_el_tercero_importa'])}</p>
<h4>Lo que esta propuesta no promete</h4>
<ul>{''.join(f'<li>{e(x)}</li>' for x in lab['modelo_de_negocio']['lo_que_no_se_promete'])}</ul>
<h4>Riesgos</h4>
{tabla(["Riesgo", "Cómo se detecta", "Mitigación"],
  [[e(r["riesgo"]), e(r["senal"]), e(r["mitigacion"])] for r in lab["riesgos"]])}
<h4>Lo que se decide con la USACH</h4>
<ul>{''.join(f'<li>{e(x)}</li>' for x in lab['preguntas_abiertas'])}</ul>
<div class="caja ambar">
  <div class="t">Pendiente de la conversación con la Universidad</div>
  <p style="margin-bottom:0">Las horas de cada curso están definidas. Lo que no se puede decidir sin ellos es la estructura del semestre, la carga del instructor y en qué semestre cae cada cohorte, porque depende de la malla y del calendario académico. Además hay que aclarar quién paga la carga docente: si los cursos son de la USACH, el instructor no lo elige el equipo que arma el laboratorio.</p>
</div>
</div>

<div class="sec">
<h2><span class="n">09</span>Anexo: equipos solicitados</h2>
<p class="lead">Esta es la lista que se le presenta a SATEC. No lleva precios: la valorización la hace el fabricante. Cada renglón tiene un banco detrás y, sin ese renglón, al menos un curso no se puede dictar.</p>
{tabla_equipos(lab)}
<div class="firma">
  <p>Quedamos atentos a sus comentarios.</p>
  <div class="nom">Carlos Fuentes</div>
  <div style="font-size:9pt;color:#5a6b7d">{e(firma_rol)}</div>
</div>
</div>
</body></html>"""


# ---------------------------------------------------------------- entregable SATEC
def doc_satec(lab, road):
    firma_rol = "Laboratorio de la Universidad de Santiago de Chile"
    cursos = road["cursos"]
    pd = road["lo_que_pide_la_usach_y_lo_que_da"]

    filas_eq = [[f'<strong>{e(x["equipo"])}</strong>', e(x["para_que"]),
                 "".join(f'<span class="chip">{e(c)}</span>' for c in x["cursos"]), e(x["bancos"])]
                for x in road["equipos_y_su_curso"]]

    filas_cursos = [[e(c["id"]), f'<strong>{e(c["nombre"])}</strong>', e(c["forma"]),
                     e(c["cohortes_anio"]), e(c["alumnos"]), e(c["publico"])] for c in cursos]

    a1 = road["roadmap"]["anio_1"]
    filas_rm = [[e(m["mes"]), e(m["hito"]), f'<span class="num">{m["alumnos"]}</span>', e(m["equipo"])]
                for m in a1]

    filas_ley = [[f'<strong>{e(l["n"])}</strong>', e(l["que_exige"]),
                  "".join(f'<span class="chip">{e(c)}</span>' for c in l["cursos"])]
                 for l in road["cobertura_normativa"]["leyes"]]

    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{portada(
  "Laboratorio de la Universidad de Santiago · para SATEC",
  "Roadmap de cursos: el mercado que abren los equipos donados",
  "Cuántos ingenieros van a trabajar con equipos SATEC en tres años, en qué empresas, y qué van a pedir cuando vuelvan a su planta.",
  "Para",
  f"<strong>Edgar</strong><br>SATEC<br><br>Los cursos son del laboratorio de la USACH.",
  "Documento para conversación. No incluye precios de equipos ni compromisos de volumen, y no es una oferta vinculante.",
  FECHA)}

<div class="sec">
<h2><span class="n">01</span>Qué se propone</h2>
<p class="lead">Una donación de equipos al laboratorio de la USACH, a cambio de visibilidad y casos de referencia. Este documento muestra qué mercado abre esa donación, medido en ingenieros formados y en empresas alcanzadas.</p>
{kpis([("Cursos", str(len(cursos)), "en el catálogo del año 1"),
       ("Equipos", str(len(road["equipos_y_su_curso"])), "cada uno con curso asignado"),
       ("Alumnos a 3 años", "400–480", "estimado"),
       ("Leyes y normas", str(len(road["cobertura_normativa"]["leyes"])), "una por curso, mínimo")])}
<div class="caja">
  <div class="t">La tesis</div>
  <p style="margin-bottom:0">{e(road['tesis']['en_una_frase'])}</p>
</div>
<h4>Contenido</h4>
<div class="toc">
  <div><span class="t">Qué se pide y qué se da</span><span class="pg">3</span></div>
  <div><span class="t">Los equipos y el curso que los justifica</span><span class="pg">4</span></div>
  <div><span class="t">Los cursos: alumnos, público y formato</span><span class="pg">5</span></div>
  <div><span class="t">Por qué cada curso obliga a comprar un equipo</span><span class="pg">6</span></div>
  <div><span class="t">El roadmap: cuánta gente y cuándo</span><span class="pg">7</span></div>
  <div><span class="t">Qué no se pide ni se acepta</span><span class="pg">8</span></div>
  <div><span class="t">Anexo: equipos solicitados</span><span class="pg">9</span></div>
</div>
</div>

<div class="sec">
<h2><span class="n">02</span>Qué se pide y qué se da</h2>
<p class="lead">{e(pd['descrito'])}</p>
<h4>Lo que se pide</h4>
<ul>{''.join(f'<li>{e(x)}</li>' for x in pd['pide'])}</ul>
<h4>Lo que se da</h4>
<ul>{''.join(f'<li>{e(x)}</li>' for x in pd['da'])}</ul>
<div class="caja verde">
  <div class="t">El ciclo comercial</div>
  <p style="margin-bottom:0">La donación construye el canal. Los cursos califican el canal: cada alumno que sale del laboratorio tocó el equipo y no necesita que le vendan la marca. El alumno que sale del laboratorio vuelve a su empresa y pide el instrumento. La donación se sostiene en que ese ciclo exista.</p>
</div>
</div>

<div class="sec">
<h2><span class="n">03</span>Los equipos y el curso que los justifica</h2>
<p class="lead">Ningún equipo entra al laboratorio sin un curso que lo use. Eso hace que la donación sea verificable: si el curso se dicta, el equipo trabaja.</p>
{tabla(["Equipo", "Para qué sirve", "Cursos", "Banco"], filas_eq)}
</div>

<div class="sec">
<h2><span class="n">04</span>Los cursos</h2>
<p class="lead">Ocho cursos, cuatro públicos distintos, todos sobre equipo SATEC. Cada curso tiene una norma chilena detrás que obliga a medir.</p>
{tabla(["", "Curso", "Forma", "Cohortes/año", "Alumnos", "Público"], filas_cursos)}
</div>

<div class="sec">
<h2><span class="n">05</span>Por qué cada curso obliga a comprar un equipo</h2>
<p class="lead">Cada curso se ancla en una ley o norma que exige medición. El alumno no sale sabiendo citar el artículo: sale sabiendo qué tiene que medir y con qué.</p>
{tabla(["Ley o norma", "Qué exige", "Cursos"], filas_ley)}
<div class="caja">
  <div class="t">El caso más directo</div>
  <p style="margin-bottom:0">La norma técnica de servicios complementarios reconoce como costo de inversión eficiente los equipos de medición que permitan verificar la disponibilidad del servicio y el cumplimiento efectivo. Es decir: el instrumento que mide el servicio es parte del costo que el coordinado puede justificar ante el Coordinador. El curso asociado enseña a usarlo.</p>
</div>
</div>

<div class="sec">
<h2><span class="n">06</span>El roadmap: cuánta gente y cuándo</h2>
<p class="lead">Año 1 mes a mes. {e(road['roadmap']['nota_cohortes'])}</p>
{tabla(["Mes", "Hito", "Alumnos", "Equipo en uso"], filas_rm)}
<div class="caja verde">
  <div class="t">Acumulado</div>
  <p style="margin-bottom:0">{e(road['roadmap']['acumulado_3_anios'])}</p>
</div>
</div>

<div class="sec">
<h2><span class="n">07</span>Qué no se pide ni se acepta en la primera ronda</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in pd['lo_que_no_se_pide_ni_se_acepta_en_la_primera_ronda'])}</ul>
<h4>Advertencias</h4>
<ul>{''.join(f'<li>{e(x)}</li>' for x in road['advertencias'])}</ul>
<div class="caja ambar">
  <div class="t">Una precisión sobre la donación</div>
  <p style="margin-bottom:0">El tratamiento tributario de una donación a una universidad sin fines de lucro tiene reglas propias. No corresponde afirmar aquí que la operación no tiene costo tributario: eso lo confirma el área jurídica de la Universidad por escrito, y conviene tenerlo antes de firmar.</p>
</div>
</div>

<div class="sec">
<h2><span class="n">08</span>Anexo: equipos solicitados</h2>
<p class="lead">Lo que se pide, con cantidad y destino. Cada equipo tiene un curso asignado: si el curso se dicta, el equipo trabaja. La valorización queda de su lado.</p>
{tabla_equipos(lab)}
<div class="firma">
  <p>Quedamos atentos a sus comentarios.</p>
  <div class="nom">Víctor Vilche Díaz</div>
  <div style="font-size:9pt;color:#5a6b7d">{e(firma_rol)}</div>
</div>
</div>
</body></html>"""


def html_a_pdf(html, ruta_pdf):
    with tempfile.TemporaryDirectory() as tmp:
        ruta_html = os.path.join(tmp, "doc.html")
        with open(ruta_html, "w", encoding="utf-8") as f:
            f.write(html)
        r = subprocess.run([
            CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
            f"--print-to-pdf={ruta_pdf}", f"file://{ruta_html}",
        ], capture_output=True, text=True, timeout=180)
        return r


def main():
    lab, road = cargar()
    salidas = [
        (doc_cses(lab, road), os.path.join(AQUI, "Entregable_CSES_Hector_Carlos.pdf")),
        (doc_satec(lab, road), os.path.join(AQUI, "Entregable_SATEC_Edgar.pdf")),
    ]
    for html, pdf in salidas:
        if os.path.exists(pdf):
            os.remove(pdf)
        r = html_a_pdf(html, pdf)
        if r.returncode != 0 or not os.path.exists(pdf):
            print(f"FALLÓ {os.path.basename(pdf)}: {r.stderr.strip()[-300:]}", file=sys.stderr)
            sys.exit(1)
        import pymupdf
        doc = pymupdf.open(pdf)
        print(f"{os.path.basename(pdf)}: {doc.page_count} páginas · {os.path.getsize(pdf)} bytes")
        doc.close()


if __name__ == "__main__":
    main()
