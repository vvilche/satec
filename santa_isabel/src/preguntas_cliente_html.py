#!/usr/bin/env python3
"""Documento de preguntas PARA ENVIAR AL MANDANTE — Santa Isabel.

Solo la pregunta, su referencia y un espacio para la respuesta. Sin el análisis
interno: no aparece el "si la respuesta es no", ni el nombre del incumbente, ni
los supuestos de CONECTA.

Lee data/preguntas_cliente.json (lo produce src/preguntas_cliente.py).
Salida: out/preguntas_cliente.html   Uso: python preguntas_cliente_html.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import hoja_de_estilo
from paths import data as data_path, out as out_path

D = json.load(open(data_path("preguntas_cliente.json")))
R = D["resumen"]

CTX = {
    "mandante": "TSGF SpA — Central Santa Isabel",
    "proyectista": "CONECTA Ingeniería S.A.",
    "proyecto": "Verificación de Servicios Complementarios — Licitación SSCC",
    "tipo": "CONSULTA TÉCNICA",
    "titulo": "Preguntas para el levantamiento de información",
    "codigo": "CT-SI-SSCC-CON-001",
    "revision": "A",
    "fecha": "29 de octubre de 2026",
}


def body(D):
    out = []
    n = 1
    for b in D["bloques"]:
        out.append(f"<h2><span class='num'>2.{n}</span>{b['nombre']}</h2>")
        out.append(f"<p class='lead'>{b['lead']}</p>")
        out.append("<table class='preg'>"
                   "<thead><tr><th style='width:8%'>N°</th>"
                   "<th>Pregunta</th>"
                   "<th style='width:14%'>Referencia</th></tr></thead><tbody>")
        for p in b["preguntas"]:
            marca = " <span class='tag t-bloq'>Prioritaria</span>" if p["bloqueante"] else ""
            out.append(
                f"<tr><td class='mono'>{p['n']}</td>"
                f"<td>{p['q']}{marca}</td>"
                f"<td class='mono'>{p['gap']}</td></tr>")
        out.append("</tbody></table>")
        n += 1
    return "\n".join(out)


HTML = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{CTX['titulo']} — {CTX['mandante']}</title>
<style>
{hoja_de_estilo()}
/* --- membrete de carta --- */
.carta {{ display: grid; grid-template-columns: 1fr 1fr; gap: .6cm; align-items: start;
  padding-bottom: .3cm; margin-bottom: .3cm; border-bottom: 1px solid var(--linea); }}
.destinatario {{ font-size: 9.5pt; line-height: 1.5; }}
.destinatario b {{ color: var(--azul); }}
.carta .ref {{ font-size: 9.5pt; margin: 0; }}
.carta .ref b {{ color: var(--azul); }}
/* --- lo propio de la tabla de preguntas --- */
table.preg th {{ font-size: 8pt; }}
table.preg td {{ padding: 7pt 6pt; }}
td.mono {{ font-size: 8pt; color: var(--azul); font-weight: 700; white-space: nowrap; }}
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
    <div class="titulo">Set de {R['total']} preguntas técnicas para el cierre del alcance</div>
    <div class="sub">Solicitud de información al Mandante · referencias al proceso de licitación</div>
    <div class="codigo">{CTX['codigo']} · Rev. {CTX['revision']}</div>
    <table class="meta">
      <tbody>
        <tr><td style="width:38%">Dirigido a</td><td>TSGF SpA — Central Santa Isabel</td></tr>
        <tr><td>Preparado por</td><td>CONECTA Ingeniería S.A.</td></tr>
        <tr><td>Documento</td><td>{CTX['tipo'].title()}</td></tr>
        <tr><td>Código</td><td>{CTX['codigo']}</td></tr>
        <tr><td>Revisión</td><td>{CTX['revision']}</td></tr>
        <tr><td>Fecha</td><td>{CTX['fecha']}</td></tr>
        <tr><td>Respuesta requerida</td><td>Por confirmar con el Mandante</td></tr>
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

  <h1><span class="num">1</span>Presentación</h1>
  <div class="carta">
    <div class="destinatario">
      <b>Señores</b><br>
      TSGF SpA — Central Santa Isabel<br>
      Atn.: Interlocutor técnico del proyecto
    </div>
    <p class="ref"><b>Ref.:</b> Verificación de Servicios Complementarios — solicitud de
    información técnica previa a la propuesta.</p>
  </div>
  <p>De nuestra consideración: en el marco del proceso de verificación de Servicios
  Complementarios de Central Santa Isabel, ponemos a su disposición el siguiente set de
  <b>{R['total']} preguntas</b>, cuyo objetivo es levantar la información necesaria para el
  correcto dimensionamiento del servicio.</p>
  <p>Las preguntas se agrupan por tema y cada una indica la referencia al proceso que la
  origina. Las marcadas como <b>prioritarias</b> ({R['bloqueantes']}) condicionan el alcance,
  el plazo o la valorización de la propuesta; las demás pueden responderse durante el
  levantamiento en terreno.</p>

  <div class="caja">
    <b>Solicitud.</b> Agradecemos su respuesta a la brevedad posible. Si alguna información
    no está disponible, indicarlo: es igual de útil saber que el dato no existe.
  </div>

  <h2><span class="num">1.1</span>Temas del cuestionario</h2>
  <table>
    <thead><tr><th>Tema</th><th class="num" style="width:14%">Preguntas</th>
    <th class="bloque" style="width:10%">Bloque</th></tr></thead>
    <tbody>
{"".join(f"<tr><td><b>{b['nombre']}</b></td><td class='num'>{len(b['preguntas'])}</td>"
         f"<td class='bloque'>{b['id']}</td></tr>" for b in D["bloques"])}
    </tbody>
  </table>

  <h1><span class="num">2</span>Preguntas</h1>
{body(D)}

  <p style="margin-top:.5cm">Quedamos atentos a sus comentarios. Sin otro particular, les
  saluda atentamente,</p>
  <p style="margin-top:.35cm"><b>CONECTA Ingeniería S.A.</b></p>

  <div class="pie-pagina">
    <div>{CTX['codigo']} · Rev. {CTX['revision']}</div>
    <div>{CTX['tipo'].title()}</div>
    <div class="der">{CTX['fecha']}</div>
  </div>
</div>

</body></html>"""

dest = out_path("preguntas_cliente.html")
open(dest, "w").write(HTML)
print("OK ->", dest, "|", len(HTML), "bytes")
