#!/usr/bin/env python3
"""Genera dashboard.html desde dato_oferta.json. No calcula nada: solo dibuja."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "dato_oferta.json")))


def f(x, n=2):
    return f"{x:,.{n}f}".replace(",", ".").replace(".", ",", 0) if False else f"{x:,.{n}f}"


def uf(x):
    return f"{x:,.2f} UF".replace(",", "X").replace(".", ",").replace("X", ".")


def num(x, n=2):
    s = f"{x:,.{n}f}"
    return s.replace(",", "Â§").replace(".", ",").replace("Â§", ".")


cot = D["cotizacion"]
pw = D["pricing_waterfall"]
mt = D["mantenimiento"]
rel = D["relacion_pc_tablero"]

SEV = {"alta": ("#c0392b", "ALTA"), "media": ("#c8871a", "MEDIA"), "baja": ("#5a7d9a", "BAJA")}

css = """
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
td{padding:8px 10px;border-bottom:1px solid #1b222b}
td.n{text-align:right;font-family:var(--mono)}
tr:hover td{background:#181e26}
.bar{height:7px;border-radius:4px;background:#222a34;overflow:hidden}
.bar>i{display:block;height:100%;background:var(--accent)}
.tag{display:inline-block;font-size:10.5px;font-weight:700;letter-spacing:.08em;padding:2px 7px;border-radius:4px;color:#fff}
details{background:var(--panel);border:1px solid var(--line);border-radius:9px;margin-bottom:9px;overflow:hidden}
summary{cursor:pointer;padding:13px 17px;font-size:14px;font-weight:550;list-style:none;display:flex;gap:10px;align-items:baseline}
summary::-webkit-details-marker{display:none}
summary:hover{background:#191f27}
summary .id{font-family:var(--mono);font-size:12px;color:var(--dim);min-width:30px}
details[open] summary{border-bottom:1px solid var(--line)}
.body{padding:13px 17px 15px;font-size:13.8px;color:#bfc9d4}
.body .src{display:block;margin-top:9px}
.waterfall{display:flex;align-items:flex-end;gap:0;height:190px;margin:18px 0 6px}
.wf{flex:1;position:relative;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding:0 6px}
.wf .col{width:100%;border-radius:5px 5px 0 0;background:var(--accent)}
.wf .lbl{font-family:var(--mono);font-size:12.5px;margin-bottom:6px;color:var(--txt)}
.wf .cap{font-size:11.5px;color:var(--dim);margin-top:7px;text-align:center;line-height:1.3}
.pill{font-family:var(--mono);font-size:12px;background:#1d2531;border:1px solid var(--line);
padding:2px 8px;border-radius:20px;color:#a9b6c5}
ul{margin:8px 0 0 0;padding-left:20px}
li{margin:5px 0}
.hi{color:var(--accent)}
.bad{color:var(--bad)}.warn{color:var(--warn)}.ok{color:var(--ok)}
.foot{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:#5c6674}
"""

parts = []
A = parts.append

A(f"<!doctype html><html lang='es'><head><meta charset='utf-8'>")
A("<title>Oferta Santa Isabel 260926 — cruce PT / PC / tablero</title>")
A(f"<style>{css}</style></head><body><div class='wrap'>")

A("<h1>Oferta Santa Isabel 260926 — cruce PT · PC · tablero</h1>")
A(f"<div class='sub'>Total Energies · Implementación EDAGxCE PFV Santa Isabel · "
  f"documentos Rev 0 del {cot['fecha_docs']} vs tablero Rev {cot['rev_tablero']} "
  f"(tipo de cambio UF {num(cot['uf'])}, USD {num(cot['usd'])}, ficha del {cot['tipo_cambio_ficha']})</div>")
A("<div class='src'>Todos los números salen de los tres archivos, leídos con openpyxl y python-docx.</div>")

# ---------------- KPIs
A("<h2>Lo que dicen los tres papeles</h2><div class='grid g3'>")
A(f"<div class='card kpi'><div class='l'>Tablero · precio de venta</div>"
  f"<div class='v'>{num(pw['venta_UF'])}</div><div class='n'>UF · Resumen!H81 · margen neto {num(pw['margen_neto_pct'])} %</div></div>")
A(f"<div class='card kpi'><div class='l'>Propuesta Comercial · neto</div>"
  f"<div class='v'>{num(D['detalle_pc']['subtotal_declarado'])}</div>"
  f"<div class='n'>UF · + IVA = {num(D['detalle_pc']['total_declarado'])} UF</div></div>")
A(f"<div class='card kpi'><div class='l'>Brecha tablero → PC</div>"
  f"<div class='v bad'>{num(rel['delta_UF'])}</div>"
  f"<div class='n'>UF · {num(rel['delta_UF']/D['detalle_pc']['subtotal_declarado']*100,1)} % sobre lo que se firma</div></div>")
A("</div>")

A("<div class='grid g3' style='margin-top:14px'>")
A(f"<div class='card kpi'><div class='l'>Mantenimiento anual</div><div class='v'>{num(mt['anual'],0)}</div>"
  f"<div class='n'>UF/año = {num(mt['lifetime_pct_por_anio'],1)} % de la inversión, cada año</div></div>")
A(f"<div class='card kpi'><div class='l'>Ciclo de vida 5 años</div><div class='v'>{num(mt['total_ciclo_vida'],0)}</div>"
  f"<div class='n'>UF · implementación + 5 × mantenimiento</div></div>")
A(f"<div class='card kpi'><div class='l'>Margen que depende de HH propias</div><div class='v'>{num(pw['HH']['margen_hh_pct_del_total'],1)} %</div>"
  f"<div class='n'>del margen total sale del 76,5 % aplicado a {num(pw['HH']['costo_hh_neto_UF'])} UF de HH</div></div>")
A("</div>")

# ---------------- cascada
mx = max(pw["venta_UF"], pw["costo_neto_UF"], D["detalle_pc"]["subtotal_declarado"])
def wfcol(v, cap, color):
    h = v / mx * 100
    return (f"<div class='wf'><div class='lbl'>{num(v)}</div>"
            f"<div class='col' style='height:{h:.1f}%;background:{color}'></div>"
            f"<div class='cap'>{cap}</div></div>")
A("<h2>Cascada de precio</h2>")
A("<div class='card'><div class='waterfall'>")
A(wfcol(pw["costo_neto_UF"], "costo neto<br>(tablero)", "#4a5a70"))
A(wfcol(pw["precio_al_10pct_UF"], "piso margen 10 %<br>(nota interna)", "#2f4a63"))
A(wfcol(pw["precio_al_20pct_UF"], "piso margen 20 %<br>(objetivo interno)", "#2f6088"))
A(wfcol(pw["venta_UF"], "venta tablero<br>22,43 %", "#4da3ff"))
A(wfcol(D["detalle_pc"]["subtotal_declarado"], "PC neto<br>lo que se firma", "#c8871a"))
A("</div>")
A(f"<div class='src'>Resumen!E81 costo neto {num(pw['costo_neto_UF'])} · H81 venta {num(pw['venta_UF'])} · "
  f"G8 margen neto {num(pw['margen_neto_pct'])} % · G7 margen bruto {num(pw['margen_bruto_pct'])} % · "
  f"nota Resumen!C94: «El Margen Neto mínimo es de 10 %. Debemos apuntar a un 20 %»</div></div>")

A(f"<div class='card' style='margin-top:14px'>{rel['interpretacion']}<br>"
  f"<span class='src'>PC {num(rel['contrato_UF'])} UF · tablero {num(rel['tablero_UF'])} UF · delta {num(rel['delta_UF'])} UF</span></div>")

# ---------------- descuadres
A("<h2>Descuadres encontrados <span class='pill'>%d</span></h2>" % len(D["descuadres"]))
for x in sorted(D["descuadres"], key=lambda z: {"alta": 0, "media": 1, "baja": 2}[z["sev"]]):
    col, txt = SEV[x["sev"]]
    A("<details>")
    A(f"<summary><span class='id'>{x['id']}</span><span class='tag' style='background:{col}'>{txt}</span>"
      f"<span>{x['tema']}</span></summary>")
    A(f"<div class='body'>{x['detalle']}<span class='src'>{x['fuente']}</span></div></details>")

# ---------------- tabla PC vs tablero
A("<h2>Partida por partida: PC contra tablero</h2>")
A("<div class='card'><table><tr><th>Partida de la PC</th><th style='text-align:right'>PC (UF)</th>"
  "<th style='text-align:right'>Tablero (UF)</th><th>Observación</th></tr>")
bl = {b["n"]: b for b in D["bloques"]}
pc = D["detalle_pc"]["partidas"]
obs = {
 "A01 Levantamiento y visita": ("Levantamiento", "Tablero 24,30 UF incluye traslado (JP + técnico × 1 día a Antofagasta, 9 + 9 h). Sale por debajo."),
 "A02 Ingeniería conceptual": ("Ing. Básica", "Tablero 37,97 UF (45 HH). PC pide 33,89: 4 UF menos que el costo de su propio BOM."),
 "A03 Ingeniería de detalle": ("Ingeniería de Detalle", "Tablero 63,93 UF (73 HH). PC 61,21."),
 "A04 Controladores/IED/relés": ("Otros (2 relés GE 9.600 USD + blocks pruebas)", "Idéntico: 172,92 UF. Pero 2 relés GE a 9.600 USD cada uno son 441,41 UF de costo: la partida no los cubre."),
 "A06 Telecomunicaciones y sincronismo": ("NOVATECH Hermes2050 x2 + Kronos 2R", "Idéntico: 192,28 UF (144,21 costo + 25 %)."),
 "A05 Gabinetes, fuentes y E/S": ("Gabinete Rittal (82,66) + Materiales menores (68,89−?)", "91,85 UF en la PC; el gabinete solo cuesta 82,66. La E/S y las fuentes no tienen línea propia."),
 "A10 FAT": ("Pruebas FAT", "46,82 UF ambos (40 HH + arriendo maletín 2 días)."),
 "A11 SAT y pruebas E2E": ("Pruebas SAT", "114,67 UF ambos (46,5 HH en terreno)."),
 "A14 Repuestos iniciales": ("Repuestos Hermes2050", "PC 141,21 UF promete '1 switch + 1 Relé'; tablero solo paga el switch (65,14 UF)."),
 "A16 Transporte de armario": ("Transporte de armario", "67,19 UF ambos (2.200.000 CLP)."),
}
for k, v in pc.items():
    if k in obs:
        tn, o = obs[k]
        tv = bl.get(tn, {}).get("venta")
    else:
        tn, o = "—", "No tiene partida equivalente en el tablero."
        tv = None
    tvs = num(tv) if tv is not None else "<span class='dim'>—</span>"
    A(f"<tr><td>{k}</td><td class='n'>{num(v)}</td><td class='n'>{tvs}</td>"
      f"<td style='color:#9aa6b4;font-size:12.5px'>{o}</td></tr>")
pmu = bl.get("VIZIMAX PMU", {})
el = bl.get("ELPROS licencia PDC", {})
A(f"<tr style='background:#1d1418'><td><span class='bad'>Sin partida en la PC</span> · PMU Vizimax</td>"
  f"<td class='n bad'>0</td><td class='n'>{num(pmu.get('venta',0))}</td>"
  f"<td style='color:#e0a0a0;font-size:12.5px'>El tablero la compra (95,53 UF) y la cobra (127,37 UF). La PT no la lista.</td></tr>")
A(f"<tr style='background:#1d1418'><td><span class='bad'>Contradicho</span> · Licencia ELPROS</td>"
  f"<td class='n bad'>0<br><span style='font-size:11px'>A07 «no se requiere»</span></td>"
  f"<td class='n'>{num(el.get('venta',0))}</td>"
  f"<td style='color:#e0a0a0;font-size:12.5px'>El tablero la cobra y además deja 3 h de configuración ELPROS en la FAT.</td></tr>")
A(f"<tr><td><b>Total neto</b></td><td class='n'><b>{num(D['detalle_pc']['subtotal_declarado'])}</b></td>"
  f"<td class='n'><b>{num(rel['tablero_UF'])}</b></td><td style='color:#8b97a6;font-size:12.5px'>Brecha {num(rel['delta_UF'])} UF</td></tr>")
A("</table></div>")

# ---------------- bloques y margen
A("<h2>Dónde está el margen (tablero, vista bruta)</h2>")
A(f"<div class='card'><div style='font-size:13.5px;color:#bfc9d4;margin-bottom:14px'>"
  f"La vista bruta del tablero suma costo {num(D['cuadre_bloques']['costo_bruto_resumen_UF'])} UF → venta "
  f"{num(rel['tablero_UF'])} UF, vía {num(D['cuadre_bloques']['productos_UF'])} UF de productos + "
  f"{num(D['cuadre_bloques']['servicios_expenses_UF'])} UF de servicios y gastos + {num(D['cuadre_bloques']['hh_venta_UF'])} UF de HH propias "
  f"+ {num(D['cuadre_bloques']['subcontratos_UF'])} UF de subcontratos. "
  f"El costo neto (lo que realmente se desembolsa) es {num(D['cuadre_bloques']['costo_neto_resumen_UF'])} UF: la diferencia de "
  f"{num(D['cuadre_bloques']['delta_UF'])} UF ({num(D['cuadre_bloques']['delta_USD'],0)} USD) es el costo de "
  f"las HH propias, que en esta vista aparece reducido al neto. El margen real es el del Resumen neto, no el de esta tabla.</div>")
A("<table><tr><th>Bloque</th><th style='text-align:right'>Costo UF</th><th style='text-align:right'>Venta UF</th>"
  "<th style='text-align:right'>Margen UF</th><th style='text-align:right'>Margen %</th><th>Peso en el margen</th></tr>")
for b in sorted(D["bloques"], key=lambda z: -z["peso_margen_pct"]):
    peso = b["peso_margen_pct"]
    A(f"<tr><td>{b['n']}</td><td class='n'>{num(b['costo'])}</td><td class='n'>{num(b['venta'])}</td>"
      f"<td class='n'>{num(b['margen_uf'])}</td><td class='n'>{num(b['margen_pct'],1)} %</td>"
      f"<td><div class='bar'><i style='width:{peso:.1f}%'></i></div>"
      f"<span class='src'>{num(peso,1)} %</span></td></tr>")
A(f"<tr><td><b>Total</b></td><td class='n'><b>{num(sum(b['costo'] for b in D['bloques']))}</b></td>"
  f"<td class='n'><b>{num(sum(b['venta'] for b in D['bloques']))}</b></td>"
  f"<td class='n'><b>{num(D['margen_total_UF'])}</b></td><td class='n'>32,98 % bruto</td><td></td></tr>")
A("</table>")
A(f"<div class='src'>{pw['HH']['nota']}</div>")
A(f"<div class='src'>{D['cuadre_bloques']['explicacion']}</div></div>")

# ---------------- mantenimiento
A("<h2>Mantenimiento y ciclo de vida</h2>")
A("<div class='grid g2'><div class='card'>")
A("<table><tr><th>Concepto</th><th style='text-align:right'>UF / año</th><th>Condición declarada</th></tr>")
A(f"<tr><td>Preventivo programado</td><td class='n'>{num(mt['preventivo'],0)}</td>"
  "<td style='font-size:12.5px;color:#9aa6b4'>Cada 4 meses; el último con pruebas funcionales</td></tr>")
A(f"<tr><td>Correctivo / SLA</td><td class='n'>{num(mt['correctivo'],0)}</td>"
  "<td style='font-size:12.5px;color:#9aa6b4'>Una visita de reemplazo con prueba en sitio, sin repuesto</td></tr>")
A(f"<tr><td><b>Total anual</b></td><td class='n'><b>{num(mt['anual'],0)}</b></td><td></td></tr>")
A(f"<tr><td>Cinco años</td><td class='n'>{num(mt['total5'],0)}</td><td></td></tr>")
A("</table></div>")
A("<div class='card'><ul>")
A(f"<li>El mantenimiento anual equivale al <span class='hi'>{num(mt['lifetime_pct_por_anio'],1)} %</span> de "
  f"toda la inversión ({num(mt['implementacion'])} UF), <b>todos los años</b>.</li>")
A(f"<li>Total de ciclo de vida: <b>{num(mt['total_ciclo_vida'],0)} UF</b> en cinco años.</li>")
A("<li>La tabla no da horas ni alcance por visita: cuatro preventivos por 377 UF son "
  "<b>94,25 UF por visita</b>, sin decir qué se hace en cada una.</li>")
A("<li>El formulario no distingue la <b>PMU</b>: no hay repuesto, ni prueba de PMU, ni obsolescencia.</li>")
A("<li>La fila «TOTAL ANUAL NETO» dice «613 + IVA»: si cada año lleva IVA el ciclo son 3.646,85 UF, no 3.065.</li>")
A("</ul></div></div>")

# ---------------- hallazgos del documento
A("<h2>Lo que dicen el texto y los gráficos, no el tablero <span class='pill'>%d</span></h2>" % len(D["hallazgos_documento"]))
for x in sorted(D["hallazgos_documento"], key=lambda z: {"alta": 0, "media": 1, "baja": 2}[z["sev"]]):
    col, txt = SEV[x["sev"]]
    A("<details>")
    A(f"<summary><span class='id'>{x['id']}</span><span class='tag' style='background:{col}'>{txt}</span>"
      f"<span>{x['tema']}</span></summary>")
    A(f"<div class='body'>{x['detalle']}<span class='src'>{x['fuente']} · {x['cifra']}</span></div></details>")

# ---------------- cruce con SEIS
cs = D["cruce_seis"]
A("<h2>El cruce con SEIS: el tablero sí sabía, la PC no lo dijo</h2>")
A(f"<div class='card'><div style='font-size:13.5px;color:#bfc9d4;margin-bottom:14px'>{cs['lo_que_esto_significa']}</div>")
A("<table><tr><th>Concepto</th><th style='text-align:right'>SeisNRG (adjudicado)</th>"
  "<th style='text-align:right'>Tablero Rev 1</th><th style='text-align:right'>Diferencia</th><th>Nota</th></tr>")
for c in cs["comparativa"]:
    cls = "bad" if c["dif"] < 0 else "ok"
    A(f"<tr><td>{c['concepto']}</td><td class='n'>{num(c['seis'])}</td><td class='n'>{num(c['tablero'])}</td>"
      f"<td class='n {cls}'>{num(c['dif'])}</td><td style='font-size:12.5px;color:#9aa6b4'>{c['nota']}</td></tr>")
A(f"<tr><td><b>PC 260926 (lo que se ofertó a TSGF)</b></td><td class='n'>—</td>"
  f"<td class='n'><b>{num(cs['pc_subtotal_UF'])}</b></td><td class='n bad'>{num(cs['pc_subtotal_UF']-cs['tablero_total_UF'])}</td>"
  f"<td style='font-size:12.5px;color:#9aa6b4'>La oferta que se presentó el 16-oct</td></tr>")
A("</table>")
A(f"<div class='src'>Fuente: analisis/edag_postmortem/dato.json (carta DE 08985-26) · {cs['fuente'].split(' vs ')[0]}</div></div>")

A("<div class='card' style='margin-top:14px'><ul>")
for x in cs["coincidencia"]:
    A(f"<li><b>{x['hecho']}</b> — diferencia {num(x['dif_UF'])} UF. {x['lectura']}</li>")
A(f"<li><b>El precio de CONECTA en la adjudicación es esta misma PC.</b> "
  f"SeisNRG: celda {num(cs['seis_celda_UF'])} + PMU {num(cs['seis_pmu_UF'])} = {num(cs['seis_total_UF'])} UF. "
  f"Tablero: EDAG {num(cs['tablero_edag_solo_UF'])} + PMU {num(cs['tablero_pmu_UF'])} = {num(cs['tablero_total_UF'])} UF.</li>")
A(f"<li class='bad'><b>{cs['riesgo_abierto']}</b></li>")
A(f"<li>{cs['consulta_cen']}</li>")
A("</ul></div>")

# ---------------- riesgos
A("<h2>Riesgos de la oferta, no del tablero</h2>")
for r in D["riesgos"]:
    A(f"<div class='card' style='margin-bottom:10px'><b>{r['t']}</b><div style='margin-top:6px;color:#bfc9d4;font-size:13.5px'>{r['d']}</div></div>")

# ---------------- relacionados
A("<h2>Contraste con la propuesta interna de mantenimiento (molde B)</h2>")
A(f"<div class='card'>Las tarifas con que se cobra el trabajo adicional (Tabla 3) van de 1,1 a 1,7 UF/h; "
  f"el proyecto base del propio BOM vale {num(D['tarifas_vs_bom']['venta_uf_por_hora_bom'])} UF/h en promedio "
  f"({num(D['tarifas_vs_bom']['total_venta_hh_uf'])} UF de venta sobre {D['tarifas_vs_bom']['hh']} h). "
  f"{D['tarifas_vs_bom']['correccion']}</div>")
A("<div class='card'><table><tr><th>Concepto</th><th style='text-align:right'>Molde B (sesión previa)</th>"
  "<th style='text-align:right'>PC 260926</th><th style='text-align:right'>Diferencia</th></tr>")
A(f"<tr><td>Mantenimiento anual</td><td class='n'>317,70</td><td class='n'>613,00</td><td class='n bad'>+295,30 (×1,93)</td></tr>")
A(f"<tr><td>Implementación</td><td class='n'>1.621,60</td><td class='n'>{num(mt['implementacion'])}</td>"
  f"<td class='n'>−181,11</td></tr>")
A("</table><div class='src'>Molde B: analisis/propuesta_sonnedix/ (punto de parada 02-nov). "
  "PC: documento comercial 260926. Son fuentes distintas: el molde B sale del BOM South Energy Mtto EDAGxCE; "
  "la PC sale del formulario de la propia oferta.</div></div>")

# ---------------- decisiones
A("<h2>Decisiones que quedan abiertas</h2><div class='card'><ol style='margin:0;padding-left:20px'>")
for x in D["decisiones"]:
    A(f"<li style='margin:10px 0'><b>{x['t']}</b><br><span style='color:#bfc9d4;font-size:13.5px'>{x['detalle']}</span></li>")
A("<li style='margin:10px 0'><b>Riesgo del proyecto sin definir</b><br>"
  "<span style='color:#bfc9d4;font-size:13.5px'>Resumen!L54 dice «NOTA: ESTO DEBE SER DEFINIDO POR TOMÁS» y el riesgo está en 0. "
  "Sin eso el 22,4 % es un techo, no un objetivo.</span></li>")
A("</ol></div>")

A(f"<div class='foot'>Generado por render.py desde dato_oferta.json · "
  f"fuentes: {cot['fuente']} · PT y PC Rev 0 (09-10-2026).</div>")
A("</div></body></html>")

out = os.path.join(HERE, "dashboard.html")
open(out, "w").write("\n".join(parts))
print("escrito:", out, os.path.getsize(out), "bytes")
