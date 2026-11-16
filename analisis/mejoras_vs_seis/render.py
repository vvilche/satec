#!/usr/bin/env python3
"""Analisis de mejoras vs la competencia. Solo pagina: cada cifra sale del JSON."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "dato_mejoras.json")))
C = D["cabeza"]


def num(x, n=1):
    s = f"{x:,.{n}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


CSS = """
:root{--bg:#0e1116;--panel:#151a21;--line:#232b36;--txt:#d7dee7;--dim:#8b97a6;
--accent:#4da3ff;--ok:#39a06a;--warn:#c8871a;--bad:#c0392b;--mono:ui-monospace,Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:40px 28px 80px}
h1{font-size:26px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
h2{font-size:16px;margin:46px 0 16px;font-weight:600;letter-spacing:.03em;text-transform:uppercase;
color:var(--dim);border-bottom:1px solid var(--line);padding-bottom:8px}
.sub{color:var(--dim);font-size:13.5px}
.grid{display:grid;gap:14px}.g3{grid-template-columns:repeat(3,1fr)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-bottom:13px}
.kpi .v{font-size:28px;font-weight:650;font-family:var(--mono);letter-spacing:-.02em}
.kpi .l{font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em;margin-bottom:6px}
.kpi .n{font-size:12.5px;color:#7d8896;margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font-weight:600;color:var(--dim);font-size:11.5px;text-transform:uppercase;
letter-spacing:.05em;border-bottom:1px solid var(--line);padding:9px 10px}
td{padding:9px 10px;border-bottom:1px solid #1b222b;vertical-align:top}
td.n{text-align:right;font-family:var(--mono);white-space:nowrap}
tr:hover td{background:#181e26}
.mej{border-left:3px solid var(--line);padding-left:16px;margin-bottom:22px}
.mej .h{display:flex;gap:10px;align-items:baseline;margin-bottom:10px}
.mej .eje{font-weight:650;font-size:15px}
.mej .id{font-family:var(--mono);font-size:12px;color:var(--dim)}
.mej .dos{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:10px 0}
.mej .col{padding:11px 13px;border-radius:7px;font-size:13px}
.mej .col.s{background:#1d1418;color:#d9b0b0}
.mej .col.c{background:#13201a;color:#b6d8c4}
.mej .col b{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.06em;
margin-bottom:5px;opacity:.9}
.mej .gain{background:#16202c;border:1px solid #223145;border-radius:7px;padding:11px 13px;font-size:13.5px}
.mej .gain b{color:var(--accent)}
.mej .why{margin-top:9px;font-size:12.5px;color:#8b97a6;font-style:italic}
.pill{font-family:var(--mono);font-size:12px;background:#1d2531;border:1px solid var(--line);
padding:2px 8px;border-radius:20px;color:#a9b6c5}
ul{margin:8px 0 0;padding-left:20px}li{margin:6px 0}
.bad{color:var(--bad)}.ok{color:var(--ok)}.hi{color:var(--accent)}
.foot{margin-top:54px;padding-top:14px;border-top:1px solid var(--line);font-size:12px;color:#5c6674}
"""

P = []
A = P.append
A("<!doctype html><html lang='es'><head><meta charset='utf-8'>")
A(f"<title>{D['titulo']}</title>")
A(f"<style>{CSS}</style></head><body><div class='wrap'>")

A(f"<h1>{D['titulo']}</h1>")
A(f"<div class='sub'>{D['subtitulo']}</div>")
A(f"<div class='sub' style='margin-top:6px;font-size:12.5px'>{D['uso']}</div>")

# KPIs
A("<h2>La magnitud</h2><div class='grid g3'>")
A(f"<div class='card kpi'><div class='l'>Mantenimiento anual · competencia</div>"
  f"<div class='v'>{num(C['mantenimiento_anual_seis'],0)}</div><div class='n'>UF · a 5 años {num(C['mantenimiento_5a_seis'],0)} UF</div></div>")
A(f"<div class='card kpi'><div class='l'>Mantenimiento anual · CONECTA</div>"
  f"<div class='v ok'>{num(C['mantenimiento_anual_conecta'])}</div><div class='n'>UF · a 5 años {num(C['mantenimiento_5a_conecta'])} UF</div></div>")
A(f"<div class='card kpi'><div class='l'>Diferencia</div>"
  f"<div class='v hi'>−{num(abs(C['mantenimiento_anual_conecta']-C['mantenimiento_anual_seis']),0)}</div>"
  f"<div class='n'>UF al año · −{num(abs(C['mantenimiento_5a_conecta']-C['mantenimiento_5a_seis']),0)} UF a 5 años</div></div>")
A("</div>")

# Tabla resumen
A("<h2>Comparación directa</h2><div class='card'><table>")
A("<tr><th>Concepto</th><th>Competencia</th><th>CONECTA</th><th>Qué cambia</th></tr>")
for concept, s, c_, q in D["resumen_tabla"]:
    A(f"<tr><td>{concept}</td><td style='color:#d9b0b0'>{s}</td>"
      f"<td style='color:#b6d8c4'>{c_}</td><td style='color:#8b97a6;font-size:12.5px'>{q}</td></tr>")
A("</table></div>")

# Las nueve mejoras
A(f"<h2>Las nueve mejoras, una por una <span class='pill'>{len(D['mejoras'])}</span></h2>")
for m in D["mejoras"]:
    A("<div class='mej'>")
    A(f"<div class='h'><span class='id'>{m['id']}</span><span class='eje'>{m['eje']}</span></div>")
    A("<div class='dos'>")
    A(f"<div class='col s'><b>{m['te']}</b>{m['seis']}</div>")
    A(f"<div class='col c'><b>Lo que propone CONECTA</b>{m['conecta']}</div>")
    A("</div>")
    A(f"<div class='gain'><b>La mejora:</b> {m['mejora']}</div>")
    A(f"<div class='why'>{m['por_que']}</div>")
    A("</div>")

# Donde el competidor tiene mas alcance
G = D["donde_seis_tiene_mas_alcance"]
A("<h2>Dónde el competidor sí tiene más alcance <span class='pill'>partida por partida</span></h2>")
A(f"<div class='card'><div style='font-size:13.5px;color:#bfc9d4'>{G['por_que_importa']}</div></div>")

A("<div class='card'><table><tr><th>Partida</th><th style='text-align:right'>Competencia</th>"
  "<th style='text-align:right'>CONECTA</th><th style='text-align:right'>Razón</th>"
  "<th>¿Tiene más alcance?</th></tr>")
for x in G["partidas"]:
    cls = "bad" if x["mas_alcance"].startswith("Sí") else "ok"
    A(f"<tr><td><b>{x['partida']}</b><br><span style='font-size:12px;color:#8b97a6'>{x['detalle']}</span></td>"
      f"<td class='n'>{num(x['seis_uf'],0)}</td><td class='n'>{num(x['conecta_uf'])}</td>"
      f"<td class='n'>×{num(x['razon'])}</td><td class='{cls}' style='font-size:12.5px'>{x['mas_alcance']}</td></tr>")
A("</table>")
A(f"<div class='src' style='margin-top:8px'>{G['nota_partida_c']}</div></div>")

A("<h2>Las cuatro materias que ellos declaran y nosotros no</h2>")
for m in G["materias"]:
    A("<div class='mej'>")
    A(f"<div class='h'><span class='id'>{m['n']}</span><span class='eje'>{m['materia']}</span></div>")
    A("<div class='dos'>")
    A(f"<div class='col s'><b>Competencia</b>{m['seis']}</div>")
    A(f"<div class='col c'><b>CONECTA</b>{m['conecta']}</div>")
    A("</div>")
    A(f"<div class='gain' style='border-color:#3a2020;background:#1a1414'><b style='color:var(--bad)'>El riesgo:</b> {m['riesgo']}</div>")
    A("</div>")

A("<h2>Qué hacer con esto</h2><div class='card'><ul>")
for x in G["acciones"]:
    A(f"<li>{x}</li>")
A("</ul>")
A(f"<div class='src' style='margin-top:12px'>{G['conciliacion']['explicado_por_estructura']}</div></div>")

# Afinado desde el paquete de Acciona
AF = D["afinado_desde_acciona"]
A("<h2>Lo que afina el paquete de Acciona <span class='pill'>documento público del Coordinador</span></h2>")
A(f"<div class='card'><div style='font-size:13.5px;color:#bfc9d4'>{AF['por_que']}</div>"
  f"<div class='src'>{AF['fuente']}</div></div>")

A("<h2>Tres cosas que confirma</h2>")
for c_ in AF["confirmaciones"]:
    A("<div class='mej'>")
    A(f"<div class='h'><span class='id'>{c_['n']}</span><span class='eje'>{c_['tema']}</span></div>")
    A(f"<div class='card' style='margin:0 0 10px;padding:12px 14px'><span class='src'>EL DATO</span>"
      f"<div style='font-size:13px;margin-top:5px;color:#bfc9d4'>{c_['dato']}</div></div>")
    A(f"<div class='gain'><b>Qué cambia:</b> {c_['que_cambia']}</div>")
    A(f"<div class='why'>{c_['accion']}</div>")
    A("</div>")

A("<h2>Tres alertas</h2>")
for a_ in AF["alertas"]:
    A("<div class='mej' style='border-left-color:#c0392b'>")
    A(f"<div class='h'><span class='id'>{a_['n']}</span><span class='eje'>{a_['tema']}</span></div>")
    A(f"<div class='card' style='margin:0 0 10px;padding:12px 14px'><span class='src'>EL DATO</span>"
      f"<div style='font-size:13px;margin-top:5px;color:#bfc9d4'>{a_['dato']}</div></div>")
    A(f"<div class='gain'><b>Consecuencia:</b> {a_['consecuencia']}</div>")
    A(f"<div class='why bad'>{a_['riesgo']}</div>")
    A("</div>")

A(f"<div class='card' style='border-color:#3a2a20;background:#1a1612'><b>Lo que esto no cambia:</b> {AF['lo_que_esto_NO_cambia']}</div>")

# Lo que no mejora
A("<h2>Lo que no mejora <span class='pill'>declarado</span></h2>")
A("<div class='card'><ul>")
for x in D["lo_que_NO_mejora"]:
    A(f"<li class='bad'>{x}</li>")
A("</ul></div>")

A(f"<div class='foot'>{D['regla']}</div>")
A("</div></body></html>")

out = os.path.join(HERE, "analisis_mejoras.html")
open(out, "w").write("\n".join(P))
print("escrito:", out, os.path.getsize(out), "bytes")
