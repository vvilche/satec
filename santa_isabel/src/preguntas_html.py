#!/usr/bin/env python3
"""Propuesta: set de preguntas y cierre de gaps — Santa Isabel.

Documento con el lenguaje visual de las memorias de cálculo CONECTA: portada con
bandas, encabezado de tres casillas, títulos numerados, tablas sin líneas
verticales y filetes de acento. La hoja de estilo vive en src/estilo.py.

Salida: out/preguntas.html   Uso: python preguntas_html.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import hoja_de_estilo
from paths import data as data_path, out as out_path

D = json.load(open(data_path("preguntas.json")))
R = D["resumen"]

# --- identificación del documento (portada y encabezado)
CTX = {
    "mandante": "TSGF SpA — Central Santa Isabel",
    "proyectista": "CONECTA Ingeniería S.A.",
    "proyecto": "Verificación de Servicios Complementarios — Licitación SSCC",
    "tipo": "CONSULTA AL MANDANTE",
    "titulo": "Preguntas para el cierre de gaps técnicos",
    "codigo": "CT-SI-SSCC-CON-001",
    "revision": "A",
    "fecha": "29 de octubre de 2026",
}


def filas_cobertura(D):
    out = []
    for b in D["bloques"]:
        n = len(b["preguntas"])
        bloq = sum(1 for p in b["preguntas"] if p["bloqueante"])
        out.append(
            f"<tr><td><b>{b['nombre']}</b></td>"
            f"<td class='num'>{n} <span style='color:var(--rojo);font-weight:700'>({bloq})</span></td>"
            f"<td class='bloque'>{b['id']}</td></tr>")
    return "\n".join(out)


def body_secciones(D):
    out = []
    n = 1
    for b in D["bloques"]:
        out.append(f"<h2><span class='num'>2.{n}</span>{b['nombre']}</h2>")
        out.append(f"<p class='lead'>{b['lead']}</p>")
        for p in b["preguntas"]:
            cls = " bloq" if p["bloqueante"] else ""
            tags = ""
            if p["bloqueante"]:
                tags += '<span class="tag t-bloq">Bloqueante</span>'
            tags += f'<span class="tag t-gap">{p["gap"]}</span>'
            out.append(f"""<div class="q{cls}">
  <div class="qh"><div class="qn">{p['n']}</div><div>
    <div class="qt">{p['q']}</div>
    <div style="margin-top:3pt">{tags}</div>
  </div></div>
  <div class="qb">
    <div><div class="lbl">Por qué se pregunta</div>
      <div class="txt">{p['por_que']}</div>
      <div class="src">Fuente: {p['fuente']}</div></div>
    <div class="riesgo"><div class="lbl">Si la respuesta es «no» o «no sabemos»</div>
      <div class="txt">{p['si_no']}</div></div>
  </div>
</div>""")
        n += 1
    return "\n".join(out)


HTML = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{CTX['titulo']} — {CTX['proyecto']}</title>
<style>
{hoja_de_estilo()}
</style></head>
<body>

<!-- =========================== PORTADA =========================== -->
<div class="hoja portada">
  <div class="banda-top"></div>
  <div class="banda-filete"></div>
  <div class="portada-cuerpo">
    <div class="mandante">{CTX['mandante']}</div>
    <div class="proyecto">{CTX['proyecto']}</div>
    <div class="tipo">{CTX['titulo']}</div>
    <div class="titulo">Set de {R['total']} preguntas para cerrar los gaps observados
    por el Coordinador y definir el alcance real antes de ofertar</div>
    <div class="sub">Los cinco gaps del expediente, más las decisiones que hoy
    condicionan el precio y el plazo</div>
    <div class="codigo">{CTX['codigo']} · Rev. {CTX['revision']}</div>
    <table class="meta">
      <tbody>
        <tr><td style="width:38%">Mandante</td><td>TSGF SpA</td></tr>
        <tr><td>Proyectista</td><td>CONECTA Ingeniería S.A.</td></tr>
        <tr><td>Documento</td><td>{CTX['tipo'].title()}</td></tr>
        <tr><td>Código</td><td>{CTX['codigo']}</td></tr>
        <tr><td>Revisión</td><td>{CTX['revision']}</td></tr>
        <tr><td>Fecha</td><td>{CTX['fecha']}</td></tr>
        <tr><td>Contraparte</td><td>Interlocutor técnico del Mandante</td></tr>
      </tbody>
    </table>
  </div>
  <div class="banda-filete"></div>
  <div class="banda-top" style="height:.45cm"></div>
</div>

<!-- =========================== CUERPO ============================ -->
<div class="hoja">
  <div class="encabezado">
    <div><div class="e-mandante">TSGF SpA</div><div class="e-codigo">Central Santa Isabel</div></div>
    <div>
      <div class="e-tipo">{CTX['tipo']}</div>
      <div class="e-titulo">{CTX['titulo']}</div>
      <div class="e-codigo">{CTX['codigo']} · Rev. {CTX['revision']}</div>
    </div>
    <div><div class="e-proyectista">CONECTA</div><div class="e-codigo">Ingeniería S.A.</div></div>
  </div>

  <h1><span class="num">1</span>Objeto</h1>
  <p>Este documento reúne las <b>{R['total']} preguntas</b> que el Mandante debe responder para
  que CONECTA pueda cerrar una oferta sin condicionamientos. Surgen del cruce entre las Bases de
  Licitación Rev 0, el expediente del Coordinador de la central y la arquitectura de señales del
  proyecto.</p>
  <p>De las {R['total']}, <b>{R['bloqueantes']} son bloqueantes</b>: sin respuesta no se puede fijar
  alcance, precio ni plazo, y ofertar con un supuesto en su lugar es lo que las Bases declaran
  inadmisible. Las otras {R['no_bloqueantes']} se resuelven en el levantamiento.</p>

  <div class="caja">
    <b>Cada pregunta declara qué pasa si la respuesta es «no».</b> Una pregunta sin
    consecuencia declarada se responde tarde o no se responde. Cada ficha muestra el gap que
    cierra, la fuente que la respalda y el efecto de una respuesta negativa sobre el alcance,
    el precio o el plazo.
  </div>

  <h2><span class="num">1.1</span>Cobertura de los gaps</h2>
  <table>
    <thead><tr><th>Tema</th><th class="num">Preguntas (bloqueantes)</th><th class="bloque">Bloque</th></tr></thead>
    <tbody>
{filas_cobertura(D)}
    </tbody>
  </table>
  <p class="pie-tabla">Los cinco gaps son los que las Bases identifican como antecedente del
  proceso: Gap 8, 9, 10, 13 y 14. Ninguno queda sin pregunta.</p>

  <h1><span class="num">2</span>Preguntas</h1>
  <p class="lead">Ordenadas por tema y por momento del proceso. Las bloqueantes van marcadas;
  conviene enviarlas en un solo correo, numeradas, con la fecha en que se necesitan las
  respuestas.</p>
{body_secciones(D)}

  <h1><span class="num">3</span>Uso del documento</h1>
  <table>
    <thead><tr><th>Momento</th><th>Qué se envía</th><th>Qué se obtiene</th></tr></thead>
    <tbody>
      <tr><td><b>Antes de ofertar</b></td>
          <td>Las {R['bloqueantes']} bloqueantes, numeradas y con fecha de respuesta</td>
          <td>Alcance, precio y plazo sin supuestos</td></tr>
      <tr><td><b>En el levantamiento</b></td>
          <td>Las {R['no_bloqueantes']} restantes</td>
          <td>Datos de terreno y criterios de aceptación</td></tr>
      <tr><td><b>Con la oferta</b></td>
          <td>Este set como anexo «supuestos y dependencias del Mandante»</td>
          <td>Lo que las Bases exigen declarar</td></tr>
    </tbody>
  </table>

  <h2><span class="num">3.1</span>Lo que estas preguntas no resuelven</h2>
  <div class="note">
    <b>El gap 9 no se cierra con una respuesta.</b> La carta DE05186-26 ya imputa incumplimiento
    de plazo y la DE06777-26 fija el proceso de verificación del CSF-AGC. Si el Coordinador fijó
    un plazo conminatorio, la urgencia se gestiona con el Mandante antes de discutir precio.
    Ninguna pregunta de este set reemplaza esa conversación.
  </div>

  <div class="pie-pagina">
    <div>{CTX['codigo']} · Rev. {CTX['revision']}</div>
    <div>{CTX['tipo'].title()}</div>
    <div class="der">{CTX['fecha']}</div>
  </div>
</div>

</body></html>"""

dest = out_path("preguntas.html")
open(dest, "w").write(HTML)
print("OK ->", dest, "|", len(HTML), "bytes")
