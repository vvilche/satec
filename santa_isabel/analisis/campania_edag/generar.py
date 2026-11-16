#!/usr/bin/env python3
"""Genera la campania EDAG a partir del dato del post-mortem.

Todo el texto y todas las cifras viven en dato_campania.json. Este script NO
decide nada: solo pagina. Si el JSON no cuadra, el verificador lo frena; aca no
se valida para no esconder el error en dos lugares distintos.
"""
import html
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, "dato_campania.json")))
OUT = os.path.join(AQUI, "campania.html")


def e(s):
    return html.escape(str(s))


def fmt(v):
    """Formato chileno: miles con punto, decimales con coma."""
    if isinstance(v, int) or (isinstance(v, float) and v == int(v)):
        return f"{int(v):,}".replace(",", ".")
    s = f"{v:,.1f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


CSS = """
:root{--azul:#16233f;--teal:#0a9aa8;--rojo:#b3402e;--verde:#1a7f4b;--ambar:#8a6a12;
      --tinta:#151a21;--gris:#5b6470;--linea:#e2e7ee;--fondo:#f5f7fa;--blanco:#fff}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--tinta);
     font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:30px 24px 70px}
header{border-left:5px solid var(--rojo);padding:6px 0 6px 20px;margin-bottom:26px}
h1{font-size:27px;margin:0 0 8px;color:var(--azul);letter-spacing:-.3px;line-height:1.2}
h2{font-size:17px;color:var(--azul);margin:34px 0 14px;padding-bottom:7px;
   border-bottom:1px solid var(--linea)}
h3{font-size:14px;color:var(--azul);margin:18px 0 8px}
.sub{color:var(--gris);font-size:13.5px}
.aviso{background:#fff8e6;border:1px solid #e8d9a8;border-radius:8px;padding:12px 16px;
       margin:0 0 20px;font-size:13.5px;color:#6b5416}
.aviso.rojo{background:#fdf4f2;border-color:#e8c4bb;color:#7d3325}
.aviso.azul{background:#eef4fb;border-color:#c9dcf0;color:#1d3d63}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:12px;margin:0 0 8px}
.kpi{background:var(--blanco);border:1px solid var(--linea);border-radius:10px;padding:14px 16px}
.kpi .n{font-size:25px;font-weight:700;color:var(--rojo);line-height:1.1;
        font-variant-numeric:tabular-nums}
.kpi .l{font-size:11.5px;color:var(--gris);text-transform:uppercase;letter-spacing:.6px;margin-top:5px}
.kpi.ok .n{color:var(--verde)}
.kpi.teal .n{color:var(--teal)}
table{width:100%;border-collapse:collapse;background:var(--blanco);border-radius:8px;
      overflow:hidden;box-shadow:0 1px 2px rgba(20,30,50,.06);font-size:13.5px;margin:0 0 10px}
th{background:var(--azul);color:#fff;text-align:left;padding:9px 12px;font-size:10.5px;
   text-transform:uppercase;letter-spacing:.7px;font-weight:600}
td{padding:9px 12px;border-top:1px solid var(--linea);vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr.total td{font-weight:700;background:#f2fbf4}
tr.sep td{border-top:2px solid var(--azul)}
details{background:var(--blanco);border:1px solid var(--linea);border-radius:10px;
        margin:0 0 12px;overflow:hidden}
details>summary{cursor:pointer;padding:13px 18px;list-style:none;display:flex;gap:12px;align-items:flex-start}
details>summary::-webkit-details-marker{display:none}
details[open]>summary{border-bottom:1px solid var(--linea);background:#fbfcfd}
.id{flex:0 0 auto;background:var(--rojo);color:#fff;font-weight:700;font-size:11.5px;
    padding:3px 9px;border-radius:5px;letter-spacing:.3px}
.id.ok{background:var(--verde)}
.id.teal{background:var(--teal)}
.tit{font-weight:600;font-size:14.5px;color:var(--azul);line-height:1.35;flex:1}
.base{flex:0 0 auto;font-size:10px;text-transform:uppercase;letter-spacing:.7px;color:var(--teal);
      border:1px solid var(--teal);border-radius:4px;padding:2px 7px;margin-top:1px;white-space:nowrap}
.cuerpo{padding:15px 18px 18px}
.et{font-size:10.5px;text-transform:uppercase;letter-spacing:.8px;color:var(--gris);
    font-weight:600;margin:13px 0 5px}
.et:first-child{margin-top:0}
blockquote{margin:6px 0;padding:9px 14px;background:#f7f9fb;border-left:3px solid var(--teal);
           font-size:13.5px;color:#333c48}
ul{margin:4px 0 0;padding-left:20px}
li{margin:3px 0;font-variant-numeric:tabular-nums}
.pitch{background:var(--blanco);border:1px solid var(--linea);border-radius:10px;
       padding:16px 18px;margin:0 0 12px}
.pitch .h{font-size:11px;text-transform:uppercase;letter-spacing:.7px;color:var(--teal);
          font-weight:700;margin-bottom:6px}
.pitch .t{font-weight:700;font-size:15px;color:var(--azul);margin-bottom:8px}
.pitch .m{font-size:13.5px;color:#333c48;margin-bottom:8px}
.pitch .q{font-size:13px;color:var(--gris);font-style:italic}
.regla{background:var(--azul);color:#fff;border-radius:10px;padding:20px 24px;margin-top:30px;
       font-size:15px;line-height:1.6}
.regla b{color:#9fe3ea}
.foot{margin-top:26px;padding-top:14px;border-top:1px solid var(--linea);font-size:12px;color:var(--gris)}
"""

h = []
h.append("<!doctype html><html lang='es'><head><meta charset='utf-8'>"
         "<meta name='viewport' content='width=device-width,initial-scale=1'>")
h.append(f"<title>{e(D['titulo'])}</title><style>{CSS}</style></head><body><div class='wrap'>")

h.append(f"<header><h1>{e(D['titulo'])}</h1>"
         f"<div class='sub'>{e(D['subtitulo'])}</div></header>")
h.append(f"<div class='aviso rojo'><b>Uso interno de CONECTA.</b> {e(D['uso'])}</div>")
h.append(f"<div class='aviso azul'><b>Qué es.</b> {e(D['que_es'])}</div>")

# ---------- KPIs
h.append("<h2>El paquete en cinco cifras</h2><div class='kpis'>")
for k in D["kpis"]:
    h.append(f"<div class='kpi {e(k['tono'])}'><div class='n'>{e(k['valor'])}</div>"
             f"<div class='l'>{e(k['label'])}</div></div>")
h.append("</div>")

# ---------- precios
P = D["precios"]
h.append("<h2>1 · La línea de precios, y los tres montos que no cierran</h2>")
h.append("<table><thead><tr><th>Ítem</th><th>Descripción</th><th class='num'>Unitario UF</th>"
         "<th class='num'>Cant.</th><th class='num'>Subtotal UF</th><th class='num'>Con IVA UF</th></tr></thead><tbody>")
for p in P["lineas"]:
    h.append(f"<tr><td><b>{e(p['item'])}</b></td><td>{e(p['descripcion'])}</td>"
             f"<td class='num'>{fmt(p['unitario_uf'])}</td><td class='num'>{fmt(p['cantidad'])}</td>"
             f"<td class='num'>{fmt(p['subtotal_uf'])}</td><td class='num'>{fmt(p['con_iva_uf'])}</td></tr>")
t = P["totales"]
h.append(f"<tr class='sep'><td></td><td>Total implementación (celda + PMU), sin IVA</td><td></td><td></td>"
         f"<td class='num'>{fmt(t['neto_uf'])}</td><td class='num'>{fmt(t['con_iva_uf'])}</td></tr>")
if t.get("elpros_uf", 0) > 0:
    h.append(f"<tr class='total'><td></td><td>Con licencias ELPROS (ítem marcado opcional)</td><td></td><td></td>"
             f"<td class='num'>{fmt(t['neto_con_elpros_uf'])}</td><td class='num'>{fmt(t['con_iva_con_elpros_uf'])}</td></tr>")
h.append("</tbody></table>")

h.append("<h3>El monto adjudicado internamente: tres cifras para el mismo trabajo</h3>")
h.append("<table><thead><tr><th>Dato</th><th>Dónde aparece</th><th class='num'>UF</th><th class='num'>USD</th><th>Qué es</th></tr></thead><tbody>")
for m in P["montos"]:
    h.append(f"<tr><td><b>{e(m['etiqueta'])}</b></td><td>{e(m['fuente'])}</td>"
             f"<td class='num'>{fmt(m['uf']) if m['uf'] is not None else '—'}</td>"
             f"<td class='num'>{fmt(m['usd']) if m['usd'] is not None else '—'}</td>"
             f"<td>{e(m['descripcion'])}</td></tr>")
h.append("</tbody></table>")
h.append("<ul>")
for n in P["notas"]:
    h.append(f"<li>{e(n)}</li>")
h.append("</ul>")

# ---------- lineas del competidor
C = D["comparativa"]
h.append("<h2>2 · Qué cobra el competidor por el mismo trabajo</h2>")
h.append("<table><thead><tr><th>Proveedor</th><th class='num'>Neto UF</th><th class='num'>Con IVA UF</th>"
         f"<th class='num'>En USD</th><th>Condición</th></tr></thead><tbody>")
for c in C["filas"]:
    h.append(f"<tr><td>{e(c['proveedor'])}</td><td class='num'>{fmt(c['neto_uf'])}</td>"
             f"<td class='num'>{fmt(c['con_iva_uf'])}</td><td class='num'>{fmt(c['usd'])}</td>"
             f"<td>{e(c['condicion'])}</td></tr>")
h.append("</tbody></table>")
h.append(f"<div class='sub'>{e(C['lectura'])}</div>")

# ---------- hallazgos
h.append("<h2>3 · Los diecisiete errores, con su cita</h2>")
h.append("<div class='sub' style='margin-bottom:14px'>Cada uno se puede mostrar en el documento del "
         "competidor. No hace falta opinar: se abre la página y se lee.</div>")
for x in D["hallazgos"]:
    h.append(f"<details><summary><span class='id'>{e(x['id'])}</span>"
             f"<span class='tit'>{e(x['titulo'])}</span>"
             f"<span class='base'>{e(x['base'])}</span></summary><div class='cuerpo'>")
    h.append(f"<div class='et'>Qué dice el documento</div><blockquote>“{e(x['cita'])}”</blockquote>")
    h.append(f"<div class='sub' style='font-size:12.5px'>Ubicación: {e(x['pagina'])}</div>")
    h.append(f"<div class='et'>Por qué es un error</div><p style='margin:0'>{e(x['problema'])}</p>")
    if x.get("consecuencia"):
        h.append(f"<div class='et'>Consecuencia para TSGF</div><p style='margin:0'>{e(x['consecuencia'])}</p>")
    if x.get("puerta"):
        h.append(f"<div class='et'>Y para CONECTA</div><p style='margin:0'><b>{e(x['puerta'])}</b></p>")
    h.append("</div></details>")

# ---------- mantenimiento
M = D["mantenimiento"]
h.append("<h2>4 · El contrato de mantenimiento, línea por línea</h2>")
h.append("<table><thead><tr><th>Ítem</th><th>Qué cubre</th><th class='num'>UF/año</th>"
         "<th class='num'>5 años</th><th>Lo que implica</th></tr></thead><tbody>")
for i in M["items"]:
    h.append(f"<tr><td><b>{e(i['item'])}</b></td><td>{e(i['cubre'])}</td>"
             f"<td class='num'>{fmt(i['uf_anio'])}</td><td class='num'>{fmt(i['uf_5a'])}</td>"
             f"<td>{e(i['implica'])}</td></tr>")
h.append(f"<tr class='total'><td></td><td>Total anual y a 5 años</td>"
         f"<td class='num'>{fmt(M['total_anio_uf'])}</td><td class='num'>{fmt(M['total_5a_uf'])}</td>"
         f"<td></td></tr></tbody></table>")
h.append("<ul>")
for n in M["notas"]:
    h.append(f"<li>{e(n)}</li>")
h.append("</ul>")

# ---------- exclusiones
X = D["exclusiones"]
h.append("<h2>5 · Lo que no está incluido: seis puertas abiertas</h2>")
h.append("<table><thead><tr><th>Literal</th><th>Qué excluye</th><th class='num'>Valor CONECTA UF</th>"
         "<th>Por qué es puerta</th></tr></thead><tbody>")
for x in X["filas"]:
    v = fmt(x["valor_uf"]) if x.get("valor_uf") else "—"
    h.append(f"<tr><td><b>{e(x['literal'])}</b></td><td>{e(x['excluye'])}</td>"
             f"<td class='num'>{v}</td><td>{e(x['puerta'])}</td></tr>")
h.append(f"<tr class='total'><td></td><td>Suma de las tres puertas valorizadas</td>"
         f"<td class='num'>{fmt(X['total_valorizado_uf'])}</td><td></td></tr></tbody></table>")
h.append(f"<div class='sub'>{e(X['lectura'])}</div>")

# ---------- evidencia CEN
E = D["evidencia_cen"]
h.append("<h2>6 · La evidencia del CEN, con número de carta</h2>")
h.append("<table><thead><tr><th>Carta</th><th>Fecha</th><th>Qué dice</th></tr></thead><tbody>")
for c in E["cartas"]:
    h.append(f"<tr><td><b>{e(c['numero'])}</b></td><td class='num'>{e(c['fecha'])}</td>"
             f"<td>{e(c['hecho'])}</td></tr>")
h.append("</tbody></table>")
h.append("<ul>")
for n in E["notas"]:
    h.append(f"<li>{e(n)}</li>")
h.append("</ul>")

# ---------- cronologia
h.append("<h2>7 · Cronología del paquete</h2>")
h.append("<table><thead><tr><th>Fecha</th><th>Hecho</th><th>Fuente</th></tr></thead><tbody>")
for c in D["cronologia"]:
    h.append(f"<tr><td class='num'><b>{e(c['fecha'])}</b></td><td>{e(c['hecho'])}</td>"
             f"<td class='sub'>{e(c['fuente'])}</td></tr>")
h.append("</tbody></table>")

# ---------- pitch
Y = D["pitch"]
h.append("<h2>8 · Guion de conversación</h2>")
h.append(f"<div class='aviso azul'><b>Regla de la campaña.</b> {e(Y['regla'])}</div>")
for p in Y["piezas"]:
    h.append(f"<div class='pitch'><div class='h'>{e(p['canal'])}</div>"
             f"<div class='t'>{e(p['titulo'])}</div>"
             f"<div class='m'>{e(p['mensaje'])}</div>"
             f"<div class='q'>{e(p['cierre'])}</div></div>")

# ---------- mercado
G = D["mercado"]
h.append("<h2>9 · El mercado al que aplica</h2>")
h.append("<table><thead><tr><th>Indicador</th><th class='num'>Valor</th><th>Lectura</th></tr></thead><tbody>")
for m in G["filas"]:
    h.append(f"<tr><td>{e(m['indicador'])}</td><td class='num'><b>{e(m['valor'])}</b></td>"
             f"<td>{e(m['lectura'])}</td></tr>")
h.append("</tbody></table>")

# ---------- reglas
h.append(f"<div class='regla'><b>Lo que no se hace.</b><br>{e(D['lo_que_no_se_hace'])}</div>")
h.append(f"<div class='foot'>{e(D['pie'])}</div>")
h.append("</div></body></html>")

open(OUT, "w").write("".join(h))
print("OK ->", OUT)
print(f"{len(D['hallazgos'])} errores · {len(X['filas'])} exclusiones · {len(Y['piezas'])} piezas de pitch")
