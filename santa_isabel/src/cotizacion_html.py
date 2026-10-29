#!/usr/bin/env python3
"""Genera el HTML de la cotización desde cotizacion_data.json.
Los datos NO se transcriben a mano: se inyectan y se renderizan client-side."""
import json, os

from paths import data as data_path, out as out_path
C = json.load(open(data_path('cotizacion.json')))

D = {
    'filas': C['filas'],
    'logistica': C['logistica'],
    'totales': C['totales'],
    'hardware': C['hardware'],
    'total': C['total_integrador'],
    'fuentes': {'hh': C['fuente_hh'], 'hw': C['fuente_hw'], 'tarifa': C['advertencia_tarifa']},
    'fuera': C['fuera_de_alcance'],
}
j = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')

HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cotización SSCC — Central Santa Isabel</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b1020;--card:#111a2e;--card2:#131d34;--line:#1e2a47;--ink:#e6edf7;--mut:#8fa2c0;
--ac:#2563eb;--am:#d97706;--ok:#10b981}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,system-ui,sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:1180px;margin:0 auto;padding:32px 24px 80px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:-.4px;font-weight:800}
.sub{color:var(--mut);font-size:13.5px;max-width:880px}
h2{font-size:16px;margin:34px 0 12px;font-weight:700;letter-spacing:-.2px}
h2 span{color:var(--ac);font-weight:500;font-size:12.5px}
.hero{background:linear-gradient(150deg,#0f1c33,#132743 55%,#1b3a66);border:1px solid #2d4a8a;
border-radius:22px;padding:26px 28px;margin:22px 0}
.hero .lbl{font-size:10.5px;text-transform:uppercase;letter-spacing:1px;color:#9dc0ff;font-weight:700}
.hero .big{font-family:'IBM Plex Mono',monospace;font-size:42px;font-weight:600;letter-spacing:-1.5px;
color:#fff;line-height:1.1;margin:6px 0 2px}
.hero .clp{font-family:'IBM Plex Mono',monospace;font-size:15px;color:#a8bde0}
.hero .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px;margin-top:20px}
.hero .item .k{font-size:10px;text-transform:uppercase;letter-spacing:.6px;color:#7d97c4;font-weight:600}
.hero .item .v{font-family:'IBM Plex Mono',monospace;font-size:17px;color:#fff;font-weight:600}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);
border-radius:14px;overflow:hidden;font-size:12.5px}
th{text-align:left;padding:9px 10px;font-size:9.5px;text-transform:uppercase;letter-spacing:.4px;
color:var(--mut);background:var(--card2);border-bottom:1px solid var(--line);font-weight:600}
td{padding:9px 10px;border-bottom:1px solid rgba(30,42,71,.55);vertical-align:top}
tr:last-child td{border-bottom:none}
tr.out td{opacity:.5}
.mono{font-family:'IBM Plex Mono',monospace}
.r{text-align:right}
.nm{font-weight:600;color:#fff}
.bs{font-size:11px;color:var(--mut);margin-top:2px}
.chip{display:inline-block;font-size:9.5px;font-weight:700;padding:2px 8px;border-radius:100px;
border:1px solid var(--line);background:#16233f;color:#a8bde0;white-space:nowrap}
.chip.ok{background:#16301f;border-color:#255c3a;color:#7ddca8}
.chip.am{background:#2a1f10;border-color:#5c431f;color:#e0b073}
.chip.no{background:#1e2433;border-color:#334155;color:#94a3b8}
.tot{background:var(--card2);font-weight:700}
.tot td{border-top:2px solid var(--line);font-size:13.5px}
.note{background:#1a1408;border:1px solid #5c431f;border-radius:14px;padding:14px 18px;
font-size:12.5px;color:#e0c9a8;margin:18px 0}
.note b{color:var(--am)}
.note.blue{background:#0f1a2e;border-color:#2d4a8a;color:#a8bde0}
.note.blue b{color:#9dc0ff}
.foot{margin-top:38px;border-top:1px solid var(--line);padding-top:16px;color:#5f7194;font-size:11.5px;line-height:1.85}
</style></head><body><div class="wrap">

<h1>Cotización — Verificación SSCC Central Santa Isabel</h1>
<div class="sub">PFV Santa Isabel · TSGF SpA · 158,75 MWac · Antofagasta.
CONECTA como integrador: ingeniería, ensayos, soporte CEN y suministro de la cadena de medición.</div>

<div class="hero" id="hero"></div>

<h2>Por entregable <span>— cada fila declara a qué casuística está anclada</span></h2>
<table id="filas"><thead><tr>
<th style="width:30px">#</th><th>Entregable</th><th style="width:70px" class="r">HH</th>
<th style="width:70px" class="r">UF/h</th><th style="width:80px" class="r">UF venta</th>
<th style="width:150px">Ancla · fiabilidad</th><th style="width:120px">Método</th>
</tr></thead><tbody></tbody></table>

<h2>Logística <span>— cantidades medidas, no estimadas</span></h2>
<table id="log"><thead><tr><th>Evento</th><th style="width:70px" class="r">Cantidad</th>
<th style="width:70px" class="r">HH</th><th style="width:90px" class="r">Costo UF</th></tr></thead><tbody></tbody></table>

<h2>Hardware <span>— suministro CONECTA, con su muestra</span></h2>
<table id="hw"><thead><tr><th>Equipo</th><th style="width:56px">Línea</th>
<th style="width:80px" class="r">Costo USD</th><th style="width:64px" class="r">Muestra</th>
<th style="width:80px" class="r">Costo UF</th></tr></thead><tbody></tbody></table>

<div class="note"><b>Dos advertencias que no se pueden omitir al presentar:</b><br>
1. <b>La tarifa HH es de agosto de 2023.</b> El precio va en UF y se reajusta solo, pero el costo interno puede haberse movido más que la UF: el margen real de hoy puede ser menor al que muestra esta tabla.<br>
2. <b>El medidor SATEC no tiene muestra.</b> Los otros cinco equipos salen de BOMs reales (n entre 8 y 166); el medidor es precio de referencia de la skill, no medido. Es el ítem que hay que cotizar con el fabricante antes de firmar.</div>

<div class="note blue"><b>Fuera de alcance:</b> el Estudio SCR/XR y los modelos RMS/EMT (Entregable 6) no están en este precio.
Se listan arriba para que el alcance se vea completo, pero deben adjudicarse aparte — la vía acordada es que el Mandante lo contrate directo con USACH.
Las Bases exigen declarar los subcontratos con empresa, actividad y porcentaje: sin esa definición no se puede ofertar ese entregable.</div>

<div class="foot" id="foot"></div>
</div>

<script>
const D = __DATA__;
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fI = v => Math.round(v).toLocaleString('es-CL');
const f1 = v => Number(v).toLocaleString('es-CL',{minimumFractionDigits:1,maximumFractionDigits:1});
const fN = v => Number(v).toLocaleString('es-CL',{maximumFractionDigits:2});

// --- hero ---
const T = D.total, S = D.totales, H = D.hardware;
document.getElementById('hero').innerHTML = `
  <div class="lbl">Total integrador</div>
  <div class="big">${f1(T.uf)} UF</div>
  <div class="clp">CLP $${fI(T.clp)} · UF ${fN(T.uf_hoy)} al cierre · sin IVA</div>
  <div class="grid">
    <div class="item"><div class="k">Horas totales</div><div class="v">${f1(S.hh)}</div></div>
    <div class="item"><div class="k">Servicio</div><div class="v">${f1(S.venta_servicio_uf)} UF</div></div>
    <div class="item"><div class="k">Hardware</div><div class="v">${f1(H.venta_uf)} UF</div></div>
    <div class="item"><div class="k">Costo total</div><div class="v">${f1(T.costo_uf)} UF</div></div>
    <div class="item"><div class="k">Margen</div><div class="v">${f1(T.margen_pct)}%</div></div>
  </div>`;

// --- entregables ---
document.querySelector('#filas tbody').innerHTML = D.filas.map(f=>{
  const out = f.fiable === 'FUERA';
  const chip = out ? '<span class="chip no">FUERA</span>'
    : (f.fiable === 'MEDIDO' ? `<span class="chip ok">MEDIDO</span>`
       : `<span class="chip am">${esc(f.fiable)}</span>`);
  return `<tr class="${out?'out':''}">
    <td class="mono">${f.num}</td>
    <td><div class="nm">${esc(f.nombre)}</div><div class="bs">${esc(f.base)}</div></td>
    <td class="r mono">${out?'—':f1(f.hh)}</td>
    <td class="r mono">${out?'—':fN(f.uf_h)}</td>
    <td class="r mono">${out?'—':f1(f.venta_uf)}</td>
    <td>${chip}<div class="bs">${out?'—':esc(f.ancla)+' n='+f.n}</div></td>
    <td class="bs">${esc(f.metodo)}</td>
  </tr>`;
}).join('') + `<tr class="tot"><td></td><td>Total servicio (7 entregables)</td>
  <td class="r mono">${f1(S.hh_servicio)}</td><td></td>
  <td class="r mono">${f1(S.venta_servicio_uf)}</td><td colspan="2" class="bs">+ logística ${f1(S.hh_logistica)} h</td></tr>`;

// --- logística ---
document.querySelector('#log tbody').innerHTML = D.logistica.items.map(i=>`
  <tr><td>${esc(i.etiqueta)}</td><td class="r mono">${i.cantidad}</td>
  <td class="r mono">${i.hh}</td><td class="r mono">${f1(i.costo_uf)}</td></tr>`).join('')
  + `<tr class="tot"><td colspan="2">Total logística <span class="bs">(${esc(D.logistica.referencia)})</span></td>
     <td class="r mono">${D.logistica.hh}</td><td class="r mono">${f1(D.logistica.costo_uf)}</td></tr>`;

// --- hardware ---
document.querySelector('#hw tbody').innerHTML = D.hardware.items.map(i=>`
  <tr><td>${esc(i.item)}${i.nota?`<div class="bs">${esc(i.nota)}</div>`:''}</td>
  <td class="mono bs">${esc(i.linea)}</td>
  <td class="r mono">${fI(i.usd)}</td>
  <td class="r mono">${i.n?('n='+i.n):'<span class="chip am">sin n</span>'}</td>
  <td class="r mono">${f1(i.costo_uf)}</td></tr>`).join('')
  + `<tr class="tot"><td colspan="2">Total hardware</td><td class="r mono">${fI(H.costo_usd)}</td>
     <td class="r mono bs">UF/USD ${fN(H.uf_usd)}</td>
     <td class="r mono">${f1(H.costo_uf)}</td></tr>
     <tr><td colspan="4"><b>Venta hardware</b> <span class="bs">margen ${f1(H.margen_pct)}%</span></td>
     <td class="r mono" style="color:#7ddca8">${f1(H.venta_uf)}</td></tr>`;

// --- pie ---
document.getElementById('foot').innerHTML =
  `<b>Fuente de las horas:</b> ${esc(D.fuentes.hh)}<br>`+
  `<b>Fuente del hardware:</b> ${esc(D.fuentes.hw)}<br>`+
  `<b>Nota del archivo de tarifas:</b> ${esc(D.fuentes.tarifa)}<br>`+
  `Las horas se calculan sobre la mediana de cada línea de negocio, con el factor indicado por entregable. `+
  `Los entregables sin casuística comparable se declaran como supuesto explícito. Uso interno CONECTA.`;
</script></body></html>"""

dest = out_path('cotizacion.html')
open(dest, 'w').write(HTML.replace('__DATA__', j))
print('OK ->', dest)
print(f"total: {C['total_integrador']['uf']} UF | HH: {C['totales']['hh']} | filas: {len(C['filas'])}")
