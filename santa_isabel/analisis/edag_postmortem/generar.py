#!/usr/bin/env python3
"""Dossier del post-mortem de la adjudicación EDAG/PMU de Santa Isabel.

Uso interno de CONECTA. Compara lo adjudicado contra el costo propio medido y
termina en la regla de fijación de precio.

Uso: python edag_postmortem_html.py
"""
import html
import json
import sys
import os

# Este análisis vive aislado en analisis/edag_postmortem/.
AQUI = os.path.dirname(os.path.abspath(__file__))


def data_path(nombre):
    return os.path.join(AQUI, "dato.json")


def out_path(nombre):
    return os.path.join(AQUI, nombre)

CSS = """
:root{--azul:#1F3864;--teal:#009AA6;--tinta:#1a1a1a;--gris:#5b6470;--linea:#e3e7ec;
      --fondo:#f4f6f9;--ok:#1a7f4b;--alerta:#b3402e;--ambar:#8a6a12}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--tinta);
     font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 22px 64px}
header{border-left:5px solid var(--teal);padding:4px 0 4px 18px;margin-bottom:24px}
h1{font-size:25px;margin:0 0 6px;color:var(--azul);letter-spacing:-.2px}
h2{font-size:16px;color:var(--azul);margin:30px 0 12px}
.sub{color:var(--gris);font-size:13.5px}
.aviso{background:#fff8e6;border:1px solid #e8d9a8;border-radius:8px;padding:12px 16px;
       margin:0 0 22px;font-size:13.5px;color:#6b5416}
.aviso.rojo{background:#fdf4f2;border-color:#e8c4bb;color:#7d3325}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;
      overflow:hidden;box-shadow:0 1px 2px rgba(20,30,50,.05);font-size:14px}
th{background:var(--azul);color:#fff;text-align:left;padding:10px 12px;
   font-size:11px;text-transform:uppercase;letter-spacing:.7px;font-weight:600}
td{padding:10px 12px;border-top:1px solid var(--linea);font-variant-numeric:tabular-nums}
td.num,th.num{text-align:right}
tr.ganador td{background:#f2fbf4;font-weight:600}
tr.ganador td:first-child{border-left:3px solid var(--ok)}
tr.perdedor td:first-child{border-left:3px solid var(--alerta)}
.caso{background:#fff;border:1px solid var(--linea);border-radius:10px;margin:0 0 14px;
      overflow:hidden;box-shadow:0 1px 2px rgba(20,30,50,.04)}
.caso>summary{cursor:pointer;padding:14px 18px;list-style:none;display:flex;gap:12px;
              align-items:flex-start}
.caso>summary::-webkit-details-marker{display:none}
.caso[open]>summary{border-bottom:1px solid var(--linea);background:#fbfcfd}
.id{flex:0 0 auto;background:var(--alerta);color:#fff;font-weight:600;font-size:12px;
    padding:3px 9px;border-radius:5px;letter-spacing:.4px}
.tit{font-weight:600;font-size:15px;color:var(--azul);line-height:1.35;flex:1}
.base{flex:0 0 auto;font-size:10.5px;text-transform:uppercase;letter-spacing:.7px;
      color:var(--teal);border:1px solid var(--teal);border-radius:4px;padding:2px 7px;
      margin-top:2px;white-space:nowrap}
.cuerpo{padding:16px 18px 18px}
.et{font-size:10.5px;text-transform:uppercase;letter-spacing:.8px;color:var(--gris);
    font-weight:600;margin:14px 0 6px}
.et:first-child{margin-top:0}
ul{margin:4px 0 0;padding-left:20px}
li{margin:3px 0;font-variant-numeric:tabular-nums}
.regla{background:var(--azul);color:#fff;border-radius:10px;padding:20px 24px;
       margin-top:28px;font-size:15.5px;line-height:1.6}
.regla b{color:#9fe3ea}
.foot{margin-top:28px;padding-top:14px;border-top:1px solid var(--linea);
      font-size:12px;color:var(--gris)}
"""


def esc(s):
    return html.escape(str(s))


def main():
    D = json.load(open(data_path("edag_postmortem.json")))
    A = D["adjudicacion"]
    H = D["hallazgos"]
    UF = 41194.55

    h = []
    h.append("<!doctype html><html lang='es'><head><meta charset='utf-8'>"
             "<meta name='viewport' content='width=device-width,initial-scale=1'>"
             "<title>Post-mortem EDAG/PMU Santa Isabel — interno</title>"
             f"<style>{CSS}</style></head><body><div class='wrap'>")
    h.append("<header><h1>Por qué perdimos Santa Isabel, y a qué precio</h1>"
             f"<div class='sub'>{esc(A['servicio'])} · {esc(A['empresa'])} · "
             f"propuesta {esc(A['fecha_propuesta'])} · adjudicado a <b>{esc(A['adjudicado'])}</b></div></header>")

    h.append(f"<div class='aviso'><b>Uso interno.</b> Este documento compara el precio adjudicado "
             f"contra el costo propio medido de CONECTA. No sale de la empresa.</div>")

    if D.get("limitacion"):
        h.append(f"<div class='aviso rojo'><b>Limitación declarada.</b> {esc(D['limitacion'])}</div>")

    # --- comparativa
    h.append("<h2>La comparativa de precios</h2><table><thead><tr>"
             "<th>Proveedor</th><th class='num'>Neto (UF)</th><th class='num'>Con IVA (UF)</th>"
             "<th class='num'>En CLP</th><th>Condición</th></tr></thead><tbody>")
    for c in A["comparativa"]:
        cls = "ganador" if c["condicion"] == "adjudicado" else "perdedor"
        h.append(f"<tr class='{cls}'><td>{esc(c['proveedor'])}</td>"
                 f"<td class='num'>{c['neto_uf']:,.1f}</td>"
                 f"<td class='num'>{c['con_iva_uf']:,.2f}</td>"
                 f"<td class='num'>{c['neto_uf']*UF:,.0f}</td>"
                 f"<td>{esc(c['condicion'])}</td></tr>")
    h.append("</tbody></table>")
    h.append(f"<div class='sub' style='margin-top:8px'>Net amount declarado en la adjudicación: "
             f"<b>{A['net_amount_usd']:,.2f} USD</b>. {esc(A['nota_net'])}</div>")
    h.append(f"<div class='sub' style='margin-top:4px'>Razón que consta en el documento: "
             f"{esc(A['razon_declarada'])}</div>")
    if A.get("naturaleza_del_documento"):
        h.append("<div class='aviso' style='margin-top:10px'>"
                 f"<b>Qué es este documento.</b> {esc(A['naturaleza_del_documento'])}</div>")
    if A.get("interlocutor_comercial"):
        h.append(f"<div class='sub' style='margin-top:4px'>Interlocutor: "
                 f"{esc(A['interlocutor_comercial'])}</div>")

    # --- hallazgos
    h.append("<h2>Los nueve hallazgos</h2>")
    for c in H:
        h.append(f"<details class='caso' open><summary><span class='id'>{esc(c['id'])}</span>"
                 f"<span class='tit'>{esc(c['titulo'])}</span>"
                 f"<span class='base'>{esc(c['base'])}</span></summary>"
                 f"<div class='cuerpo'>"
                 f"<div class='et'>Qué pasó</div><p style='margin:0'>{esc(c['nucleo'])}</p>"
                 f"<div class='et'>Números</div><ul>")
        for n in c["numeros"]:
            h.append(f"<li>{esc(n)}</li>")
        h.append("</ul></div></details>")

    h.append(f"<div class='regla'><b>La regla que sale de esto.</b><br>{esc(D['regla'])}</div>")
    h.append("<div class='foot'>Generado por src/edag_postmortem_html.py desde "
             "data/edag_postmortem.json. Fuente de precios: carta DE 08985-26. "
             "Fuente de costos: inventario_hw/EDAG.json, prellenado_config_v2.json y "
             "casuistica_boms_detalle.json de CONECTA_Conocimiento.</div>")
    h.append("</div></body></html>")

    ruta = out_path("dossier.html")
    open(ruta, "w").write("".join(h))
    print("OK ->", ruta)
    print(f"{len(H)} hallazgos · comparativa de {len(A['comparativa'])} proveedores")


if __name__ == "__main__":
    main()
