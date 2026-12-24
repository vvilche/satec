#!/usr/bin/env python3
"""Dibuja levantamiento.html desde dato_levantamiento.json. No calcula: solo dibuja."""
import json
import os
from collections import Counter

import diagrama as DIAG

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "dato_levantamiento.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "levantamiento.html")


def e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def num(x, n=2):
    s = f"{x:,.{n}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


# totales derivados de las condiciones, nunca escritos a mano
total_cond = sum(c["n"] for c in D["condiciones"])
assert total_cond == D["origen"]["planilla_filas_con_datos"], (total_cond, D["origen"]["planilla_filas_con_datos"])

CSS = """
:root{--bg:#0e1116;--panel:#151a21;--line:#232b36;--txt:#d7dee7;--dim:#8b97a6;
--accent:#4da3ff;--ok:#39a06a;--warn:#c8871a;--bad:#c0392b;--mono:ui-monospace,SFMono-Regular,Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:40px 28px 80px}
h1{font-size:26px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
h2{font-size:17px;margin:44px 0 14px;font-weight:600;letter-spacing:.02em;text-transform:uppercase;
color:var(--dim);border-bottom:1px solid var(--line);padding-bottom:8px}
.sub{color:var(--dim);font-size:13.5px;margin-bottom:4px}
.src{color:#5c6674;font-size:12px;font-family:var(--mono)}
.grid{display:grid;gap:14px}
.g3{grid-template-columns:repeat(3,1fr)}
.g2{grid-template-columns:1fr 1fr}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 20px}
.kpi .v{font-size:27px;font-weight:650;font-family:var(--mono);letter-spacing:-.02em}
.kpi .l{font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em;margin-bottom:6px}
.kpi .n{font-size:12.5px;color:#7d8896;margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font-weight:600;color:var(--dim);font-size:11.5px;text-transform:uppercase;
letter-spacing:.05em;border-bottom:1px solid var(--line);padding:8px 10px}
td{padding:8px 10px;border-bottom:1px solid #1b222b;vertical-align:top}
td.n{text-align:right;font-family:var(--mono)}
tr:hover td{background:#181e26}
.tag{display:inline-block;font-size:10.5px;font-weight:700;letter-spacing:.08em;padding:2px 7px;border-radius:4px;color:#fff}
details{background:var(--panel);border:1px solid var(--line);border-radius:9px;margin-bottom:9px;overflow:hidden}
summary{cursor:pointer;padding:13px 17px;font-size:14px;font-weight:550;list-style:none;display:flex;gap:10px;align-items:baseline}
summary::-webkit-details-marker{display:none}
summary:hover{background:#191f27}
summary .id{font-family:var(--mono);font-size:12px;color:var(--dim);min-width:30px}
summary .cnt{font-family:var(--mono);font-size:12.5px;color:var(--accent);margin-left:auto}
details[open] summary{border-bottom:1px solid var(--line)}
.body{padding:13px 17px 15px;font-size:13.8px;color:#bfc9d4}
.body h4{margin:14px 0 6px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--dim)}
.body h4:first-child{margin-top:0}
ul{margin:6px 0 0 0;padding-left:20px}
li{margin:5px 0}
.hi{color:var(--accent)}
.bad{color:var(--bad)}.warn{color:var(--warn)}.ok{color:var(--ok)}
.pill{font-family:var(--mono);font-size:12px;background:#1d2531;border:1px solid var(--line);
padding:2px 8px;border-radius:20px;color:#a9b6c5}
.bar{height:8px;border-radius:4px;background:#222a34;overflow:hidden;min-width:120px}
.bar>i{display:block;height:100%;background:var(--accent)}
.foot{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:#5c6674}
.verdict{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}
.verdict div{padding:9px 11px;border-radius:7px;font-size:13px;background:#10151c;border-left:3px solid var(--line)}
.verdict .r{border-left-color:var(--ok)}
.verdict .c{border-left-color:var(--bad)}
.verdict b{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--dim);margin-bottom:3px}
.diag-grid{display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:16px;align-items:start}
.diag-full{margin-bottom:14px}
.diag-full svg{display:block;border:1px solid var(--line);border-radius:8px;background:#0b0e13}
.diag svg{display:block;border:1px solid var(--line);border-radius:8px;background:#0b0e13}
@media(max-width:820px){.diag-grid{grid-template-columns:1fr}}
"""

P = []
A = P.append
A("<!doctype html><html lang='es'><head><meta charset='utf-8'>")
A("<title>Levantamiento correctivo SATEC EM235 PRO — Andes Solar III</title>")
A(f"<style>{CSS}</style></head><body><div class='wrap'>")

# --- portada / contexto
A(f"<h1>{e(D['titulo'])}</h1>")
A(f"<div class='sub'>{e(D['subtitulo'])}</div>")
A(f"<div class='sub'>{e(D['cliente'])} · {e(D['sitio'])}</div>")
A(f"<div class='src'>Equipo: {e(D['equipo']['modelo'])} · {e(D['equipo']['codigo'])} · {e(D['equipo']['formato'])}</div>")

# --- KPIs
oc = D["oc"]
A("<div class='grid g3' style='margin-top:16px'>")
A(f"<div class='card kpi'><div class='l'>Medidores identificables</div>"
  f"<div class='v'>{D['origen']['planilla_filas_con_datos']}</div>"
  f"<div class='n'>filas con datos en la planilla (PV 50 + Bat 37). El cliente declara {D['origen']['planilla_resumen_declara']}; faltan {D['brecha']['faltan']} por conciliar.</div></div>")
A(f"<div class='card kpi'><div class='l'>Con condición asignada</div>"
  f"<div class='v'>{total_cond}</div>"
  f"<div class='n'>suma exacta de las 6 condiciones del análisis (derivada de la tabla, no escrita a mano)</div></div>")
A(f"<div class='card kpi'><div class='l'>Equipos de reemplazo comprados</div>"
  f"<div class='v'>{oc['cantidad']}</div>"
  f"<div class='n'>OC {e(oc['numero'])} · neto US$ {num(oc['neto_usd'])} · US$ {num(oc['neto_unitario_usd'])}/u · {e(oc['estado'])}</div></div>")
A("</div>")

# --- condiciones (la matriz)
A("<h2>Matriz de condiciones: qué puede tener cada medidor y qué se prueba</h2>")
A("<div class='card' style='padding:0'><table><tr><th>#</th><th>Condición</th><th style='text-align:right'>n</th>"
  "<th>Causa que declara la planilla</th><th>% del diagnóstico</th></tr>")
mx = max(c["n"] for c in D["condiciones"])
for c in D["condiciones"]:
    pct = c["n"] / total_cond * 100
    A(f"<tr><td class='n'>{e(c['id'])}</td><td><b>{e(c['condicion'])}</b></td>"
      f"<td class='n'>{c['n']}</td><td>{e(c['causa_declarada'])}</td>"
      f"<td><div class='bar'><i style='width:{pct:.1f}%'></i></div>"
      f"<span class='src'>{pct:.1f} %</span></td></tr>")
A(f"<tr><td></td><td><b>Total</b></td><td class='n'><b>{total_cond}</b></td><td></td><td></td></tr>")
A("</table></div>")
A("<div class='src'>n = filas reales de la planilla Medidores_en_falla_01112026.xlsx. La planilla se usa como INSUMO DE FALLAS "
  "POTENCIALES; no es una lista de medidores a cambiar.</div>")

# --- diagrama del equipo (una vez, arriba de los casos)
A("<h2>Cómo es el medidor — SATEC EM235 PRO</h2>")
A("<div class='card'>")
A(DIAG.svg_frente())
A("<div class='src' style='margin-top:10px'>Esquema propio del frente y la vista trasera. Disposición de borneras según "
  "manual de instalación/quickstart PM335 PRO (BG0635 rev A2, fig. 2) que comparte la serie PRO; frente y pantalla "
  "1,77\" según datasheet EM235/PM335 PRO (ago-2025). El EM235 PRO del cliente usa entradas HACS/DC (40 mA).</div></div>")

# --- detalle por condicion
A("<h2>Qué probar, si es reparable, cuándo se cambia y qué se mejora</h2>")
for c in D["condiciones"]:
    A("<details>")
    A(f"<summary><span class='id'>{e(c['id'])}</span><span>{e(c['condicion'])}</span>"
      f"<span class='cnt'>{c['n']} medidores</span></summary>")
    A("<div class='body'>")
    A(f"<div class='diag-full'>{DIAG.svg_medidor(c['id'])}</div>")
    A("<div class='diag-grid'>")
    A(f"<div class='diag'>{DIAG.svg_zona(c['id'])}</div>")
    A("<div class='diag'><h4>Qué probar</h4><ul>"
      + "".join(f"<li>{e(x)}</li>" for x in c["que_probar"]) + "</ul></div>")
    A("</div>")
    A("<div class='verdict'>"
      f"<div class='r'><b>Reparar / no cambiar</b>{e(c['reparable'])}</div>"
      f"<div class='c'><b>Cambiar el medidor</b>{e(c['cambiar'])}</div></div>")
    A(f"<h4>Mejora / acción siguiente</h4>{e(c['mejora'])}")
    A("</div></details>")

# --- set de pruebas
A("<h2>Set de pruebas de terreno — por medidor</h2>")
A("<div class='grid g2'>")
for g in D["pruebas"]:
    A(f"<div class='card'><div class='l' style='font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em'>{e(g['grupo'])}</div>"
      "<ul>" + "".join(f"<li>{e(x)}</li>" for x in g["items"]) + "</ul></div>")
A("</div>")

# --- pruebas extra con fuente (de los manuales)
if D.get("pruebas_extra"):
    A("<h2>Qué más se le puede probar — con su fuente</h2>")
    A("<div class='src' style='margin-bottom:12px'>Lo que entregan el manual de operación, la guía Modbus y el datasheet, "
      "por grupo. La cita abrevia: DS datasheet · QS quickstart · MAN manual BG0612 · MOD guía Modbus BG0613 · OT OT5210.</div>")
    for g in D["pruebas_extra"]:
        A("<details>")
        A(f"<summary><span>{e(g['grupo'])}</span><span class='cnt'>{len(g['items'])} pruebas</span></summary>")
        A("<div class='body'><table>" + "".join(
            f"<tr><td>{e(it['t'])}</td><td class='n' style='white-space:nowrap;color:var(--dim)'>{e(it['f'])}</td></tr>"
            for it in g["items"]) + "</table></div></details>")

# --- fuentes tecnicas
if D.get("fuentes_tecnicas"):
    A("<h2>Qué aprendimos de cada documento</h2>")
    for f in D["fuentes_tecnicas"]:
        A("<details>")
        A(f"<summary><span class='id'>{e(f['id'])}</span><span>{e(f['doc'])}</span>"
          f"<span class='cnt'>{e(f['rev'])}</span></summary>")
        A(f"<div class='body'>{e(f['aprendimos'])}"
          f"<span class='src' style='display:block;margin-top:8px'>{e(f['url'])}</span></div></details>")

# --- guia del fabricante (mantenimiento) + hoja de acta
GF = D.get("guia_fabricante")
if GF:
    A("<h2>Guía del fabricante — mantenimiento y acta de servicio</h2>")
    A(f"<div class='src' style='margin-bottom:12px'>{e(GF['doc'])} · {e(GF['rev'])} · {e(GF['fuente'])}</div>")

    A("<div class='card' style='border-left:3px solid var(--warn);margin-bottom:14px'>"
      "<div class='l' style='font-size:12px;color:var(--warn);text-transform:uppercase;letter-spacing:.06em'>Alertas de seguridad</div><ul>"
      + "".join(f"<li>{e(x)}</li>" for x in GF["alertas"]) + "</ul></div>")

    A("<details><summary><span>Preparación · estado inicial y respaldo (5 pasos)</span>"
      f"<span class='cnt'>{len(GF['pasos'])}</span></summary><div class='body'>")
    for i, p in enumerate(GF["pasos"], 1):
        A(f"<div style='margin-bottom:12px'><b>{i}. {e(p['t'])}</b>"
          f" <span class='src'>{e(p.get('f',''))}</span><br>{e(p['d'])}</div>")
    A("</div></details>")

    A("<details><summary><span>Cadena de medida · por versión (AC / DC-Hall / VRM)</span>"
      f"<span class='cnt'>{len(GF['cadena_medida'])}</span></summary><div class='body'>")
    for c in GF["cadena_medida"]:
        A(f"<div style='margin-bottom:12px'><b>{e(c['t'])}</b><br>{e(c['d'])}</div>")
    A("</div></details>")

    V = GF["verificacion"]
    A("<details><summary><span>Verificación contra patrón · fórmula y criterio</span>"
      "<span class='cnt'>método</span></summary><div class='body'>")
    A(f"<div class='card' style='background:#0b0e13;font-family:var(--mono);font-size:13px;margin-bottom:10px'>{e(V['formula'])}</div>")
    A("<ul>" + "".join(f"<li>{e(x)}</li>" for x in V["detalle"]) + "</ul>")
    A("<h4>Localizar una discrepancia</h4><ul>" + "".join(f"<li>{e(x)}</li>" for x in V["discrepancia"]) + "</ul>")
    A(f"<div class='src'>{e(V['fuente'])}</div>")
    A("</div></details>")

    AC = GF["acta"]
    A("<details open><summary><span>Acta de servicio · hoja de verificación (una por medidor)</span>"
      "<span class='cnt'>plantilla</span></summary><div class='body'>")
    A(f"<div class='src' style='margin-bottom:10px'>{e(AC['que'])}</div>")
    A("<div class='l' style='font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em'>Cabecera</div>"
      "<div class='grid g3' style='margin-bottom:12px'>"
      + "".join(f"<div class='card' style='padding:8px 10px;font-family:var(--mono);font-size:12px'>{e(x)}</div>" for x in AC["cabecera"]) + "</div>")
    A("<div class='l' style='font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em'>Lecturas por canal</div>"
      "<table style='margin-bottom:12px'><tr>" + "".join(f"<th>{e(x)}</th>" for x in AC["canales"]) + "</tr>"
      "<tr>" + "".join("<td class='n'>—</td>" for _ in AC["canales"][1:]) + "</tr></table>")
    A("<div class='l' style='font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em'>Si se supera el límite</div>"
      "<ul>" + "".join(f"<li>{e(x)}</li>" for x in AC["si_supera"]) + "</ul>")
    A("<div class='l' style='font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em;margin-top:10px'>Cierre</div>"
      "<ul>" + "".join(f"<li>{e(x)}</li>" for x in AC["cierre"]) + "</ul>")
    A("</div></details>")

# --- decision
A("<h2>Criterio reparable vs cambiar</h2>")
A(f"<div class='card'>{e(D['decision']['criterio'])}"
  f"<div class='src' style='margin-top:10px'>{e(D['decision']['umbral'])}</div></div>")

# --- brecha + pendientes
A("<h2>Lo que falta confirmar</h2>")
A("<div class='card'><ul>" + "".join(f"<li>{e(x)}</li>" for x in D["pendientes"]) + "</ul>")
A(f"<div class='src' style='margin-top:10px'>Brecha planilla: {D['brecha']['registros_identificables']} identificables vs "
  f"{D['brecha']['declarados_por_cliente']} declarados → faltan {D['brecha']['faltan']}. {e(D['brecha']['nota'])}</div></div>")

A(f"<div class='foot'>Fuentes: {e(D['origen']['planilla'])} · {e(D['origen']['plano'])} · OC {e(oc['numero'])} "
  f"(id {oc['id']}, proveedor {e(oc['proveedor'])}) · {e(D['equipo']['referencia'])}.<br>"
  "Documento de trabajo CONECTA — generado desde dato_levantamiento.json.</div>")

A("</div></body></html>")

open(OUT, "w", encoding="utf-8").write("\n".join(P))
print("escrito:", OUT, os.path.getsize(OUT), "bytes")
