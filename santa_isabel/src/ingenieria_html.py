#!/usr/bin/env python3
"""Genera el HTML de ingeniería de la oferta Santa Isabel:
HH por fase × rol, arquitectura de solución y equipos.

Todo el contenido sale de ingenieria_data.json. HTML sin dependencias.
Uso: python gen_ingenieria.py   →  ingenieria_santa_isabel.html
"""
import json, os

from paths import data as data_path, out as out_path
D = json.load(open(data_path("ingenieria.json")))

# --- datos que se hornean como literales JS (no hay backend)
def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")

FASES_JS = js(D["fases"])
ROLES_JS = js(D["roles"])
CASOS_JS = js(D["casos"])
NUEVAS_JS = js(D["tareas_nuevas"])
EQUIPOS_JS = js(D["equipos"])
ARQ_JS = js(D["arquitectura"])
LOG_JS = js(D["logistica"])
HH_JS = js(D["hh"])
EQT_JS = js(D["equipos_totales"])
EXC_JS = js(D["excluidas"])

HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ingeniería de la oferta — SSCC Central Santa Isabel</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b1020;--card:#111a2e;--card2:#131d34;--line:#1e2a47;--ink:#e6edf7;--mut:#8fa2c0;
--ac:#2563eb;--am:#d97706;--ok:#10b981;--gy:#64748b;--vio:#7c5cff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,system-ui,sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:1280px;margin:0 auto;padding:32px 24px 90px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:-.5px;font-weight:800}
.sub{color:var(--mut);font-size:13.5px;max-width:920px}
h2{font-size:16px;margin:38px 0 4px;font-weight:700;letter-spacing:-.2px}
h2 span{color:var(--ac);font-weight:500;font-size:12.5px}
.lead{color:var(--mut);font-size:12.5px;margin-bottom:14px;max-width:940px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:26px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px 18px}
.kpi .n{font-family:'IBM Plex Mono',monospace;font-size:26px;font-weight:600;color:#fff}
.kpi .n small{font-size:12px;color:var(--mut);font-weight:500}
.kpi .l{font-size:10.5px;color:var(--mut);margin-top:2px;text-transform:uppercase;letter-spacing:.5px}
.kpi.ok{border-color:#255c3a}.kpi.ok .n{color:#7ddca8}
.kpi.am{border-color:#5c431f}.kpi.am .n{color:#e0b073}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;margin-bottom:14px}
table{width:100%;border-collapse:collapse;font-size:12.5px;background:var(--card);border-radius:14px;
overflow:hidden;border:1px solid var(--line)}
th{text-align:left;padding:9px 11px;font-size:9.5px;text-transform:uppercase;letter-spacing:.4px;
color:var(--mut);background:var(--card2);border-bottom:1px solid var(--line);font-weight:600}
td{padding:9px 11px;border-bottom:1px solid rgba(30,42,71,.55);vertical-align:top}
tr:last-child td{border-bottom:none}
tr.tot td{background:#16203a;font-weight:700;color:#fff}
.mono{font-family:'IBM Plex Mono',monospace;font-size:11.5px}
.num{text-align:right;font-family:'IBM Plex Mono',monospace}
.bar{height:7px;border-radius:5px;background:#1b2740;overflow:hidden;margin-top:5px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--ac),var(--vio))}
.bar.m i{background:linear-gradient(90deg,#d97706,#eab308)}
.bar.s i{background:linear-gradient(90deg,#475569,#64748b)}
.tag{font-size:9.5px;font-weight:700;padding:3px 8px;border-radius:100px;text-transform:uppercase;letter-spacing:.4px;white-space:nowrap}
.t-med{background:#16301f;border:1px solid #255c3a;color:#7ddca8}
.t-der{background:#2a1f10;border:1px solid #5c431f;color:#e0b073}
.t-sup{background:#1e2433;border:1px solid #334155;color:#94a3b8}
.fases{display:grid;gap:9px}
.f{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px}
.frow{display:grid;grid-template-columns:210px 90px 1fr;gap:14px;align-items:center}
.f .nm{font-weight:700;color:#fff;font-size:13px}
.f .rg{font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--mut)}
.f .hh{font-family:'IBM Plex Mono',monospace;font-size:15px;color:#fff;font-weight:600;text-align:right}
.tareas{font-size:11.5px;color:var(--mut);margin-top:5px;display:none}
.f.open .tareas{display:block}
.f{cursor:pointer}
.svg-wrap{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;margin:14px 0;overflow:auto}
.svg-wrap img{width:100%;height:auto;display:block;border-radius:10px}
.flow{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin:14px 0 4px}
.flow span{background:var(--card2);border:1px solid var(--line);border-radius:100px;padding:6px 13px;font-size:12px;color:#dbe6f5}
.flow b{color:var(--ac);font-size:13px}
.note{background:#1a1408;border:1px solid #5c431f;border-radius:14px;padding:13px 17px;font-size:12.5px;color:#e0c9a8;margin:16px 0}
.note b{color:var(--am)}
.note.blue{background:#0f1a2e;border-color:#2d4a8a;color:#a8bde0}
.note.blue b{color:#9dc0ff}
.svg-wrap{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;margin:14px 0;overflow:auto}
.svg-wrap img{width:100%;height:auto;display:block;border-radius:10px}
.src{font-size:10.5px;color:#5f7194;font-style:italic;margin-top:3px}
.foot{margin-top:34px;border-top:1px solid var(--line);padding-top:15px;color:#5f7194;font-size:11.5px;line-height:1.85}
ul{margin:6px 0;padding-left:18px}
</style></head><body><div class="wrap">

<h1>Ingeniería de la oferta — SSCC Central Santa Isabel</h1>
<div class="sub">Tres cosas concretas: <b>cuántas horas</b> por fase y por tipo de ingeniero, <b>cómo se conecta</b>
la solución, y <b>cuántos equipos</b> hacen falta. Todo está anclado a BOMs reales de CONECTA: no hay un número
sin su fuente, y cada uno dice si es medido, derivado o supuesto.</div>

<div class="kpis" id="kpis"></div>

<h2>Trazabilidad de la muestra <span>— qué BOMs se usaron y cuáles no</span></h2>
<div class="lead">Los BOMs de CONECTA no son estándar: algunos son implementaciones completas de un sitio y otros son
adicionales (solo cableado, solo tarjetas). Para que la mediana tenga sentido, se usan <b>solo las implementaciones
completas</b>. Las excluidas se listan con su motivo, para que el número sea auditable.</div>
<table id="muestra"><thead><tr><th>Caso incluido</th><th class="num">HH totales</th><th class="num">fases con datos</th></tr></thead><tbody></tbody></table>
<div class="src" id="muestratot" style="margin-top:8px"></div>
<div style="margin-top:10px">
<table id="excluidas"><thead><tr><th style="width:110px">OT</th><th>BOM excluido</th><th>Motivo</th></tr></thead><tbody></tbody></table>
</div>

<h2>HH por fase <span>— mediana de las implementaciones completas, con su rango</span></h2>
<div class="lead">Cada fila es una fase de la plantilla CONECTA. La cifra es la <b>mediana</b> y el rango entre paréntesis
es el mínimo y el máximo observado — el rango importa porque los BOMs son desordenados: Montaje va de 81 a 270 h
según si el gabinete ya existe. Pincha una fila para ver las tareas que la componen.</div>
<div class="fases" id="fases"></div>

<h2>HH por tipo de ingeniería <span>— quién ejecuta esas horas</span></h2>
<div class="lead">La plantilla del BOM desagrega cada tarea en 20 columnas (5 disciplinas × 3 seniorities × oficina/terreno).
Para la propuesta se agrega al rol que CONECTA usa en el organigrama. La asignación de rol por fase es criterio propio,
salvo planificación, donde la casuística PMU (n=117) marca la proporción.</div>
<table id="roles"><thead><tr><th>Rol</th><th>Fases que ejecuta</th><th class="num">HH</th><th class="num">% del total</th><th>Criterio</th></tr></thead><tbody></tbody></table>

<h2>Lo que la plantilla NO cubre <span>— y estas bases sí exigen</span></h2>
<div class="lead">Una implementación PMU no incluye diagnóstico SSCC, protocolos de ensayo normativos, matriz del art. 3-8
ni análisis de curvas P-Q. Esas cinco tareas se agregan aparte, cada una con su ancla declarada. Tres de las cinco
no tienen casuística: son supuesto propio y aparecen marcadas como tal.</div>
<table id="nuevas"><thead><tr><th>Tarea</th><th style="width:150px">Rol</th><th class="num" style="width:70px">HH</th><th style="width:90px">Fidelidad</th><th>Ancla</th></tr></thead><tbody></tbody></table>

<h2>Arquitectura de señales <span>— quién entrega qué dato y por qué protocolo</span></h2>
<div class="lead">No es un esquema de capas: es el recorrido real de cada señal. Cada caja dice si ya existe en la
planta, si la suministra CONECTA o si es de un tercero; cada flecha lleva su protocolo y su sentido. En rojo
punteado, lo que todavía no está definido. La PMU no reemplaza nada: se suma al PPC y al SCADA existentes.</div>
<div class="svg-wrap"><img src="arquitectura.svg" alt="Arquitectura de señales — Santa Isabel"></div>
<div class="note blue" id="decisiones"></div>

<h2>Equipos <span>— cantidad, precio y de dónde sale</span></h2>
<div class="lead">CONECTA es integrador: el hardware va dentro del alcance. Las cantidades son las mínimas para montar
una PMU con medición de referencia en el punto de conexión. Si el Mandante ya tiene canal habilitado al CEN, el RTU
pasa a reserva y el monto baja.</div>
<table id="equipos"><thead><tr><th>Equipo</th><th class="num" style="width:46px">Cant.</th><th class="num" style="width:80px">USD</th><th class="num" style="width:78px">UF</th><th style="width:56px">Muestra</th><th>Para qué / fuente</th></tr></thead><tbody></tbody></table>

<h2>Logística de terreno <span>— lo que no es hora de ingeniería</span></h2>
<div class="lead" id="logref"></div>
<table id="log"><thead><tr><th>Ítem</th><th class="num">Cantidad</th><th class="num">HH</th></tr></thead><tbody></tbody></table>

<div class="note"><b>Lo que este documento NO decide.</b> El precio no está acá: el cálculo económico vive en la cotización.
Lo que falta cerrar antes de firmar: (1) si el banco de 13 Mvar del estudio P-Q ya se instaló, porque eso cambia el
alcance del Gap 10; (2) la figura contractual con USACH para el estudio SCR/XR; (3) la fecha real de cierre de la licitación.</div>

<div class="foot" id="foot"></div>
</div>

<script>
const FASES = __FASES__, ROLES = __ROLES__, CASOS = __CASOS__, NUEVAS = __NUEVAS__,
      EQUIPOS = __EQUIPOS__, ARQ = __ARQ__, LOG = __LOG__, HH = __HH__,
      EQT = __EQT__, EXC = __EXC__;
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const n0 = v => v.toLocaleString('es-CL', {maximumFractionDigits:1});

// --- KPIs
const totNuevas = NUEVAS.reduce((a,b)=>a+b.hh,0);
document.getElementById('kpis').innerHTML = [
  {n:n0(HH.total), l:'HH de ingeniería (fases + tareas nuevas)', c:''},
  {n:n0(HH.medido), l:'HH medidas de BOMs reales', c:'ok'},
  {n:n0(HH.nuevo), l:'HH de tareas que ningún BOM cubre', c:'am'},
  {n:n0(HH.logistica), l:'HH de logística en terreno', c:''},
  {n:EQUIPOS.length, l:'líneas de equipos', c:''},
  {n:n0(EQT.uf), l:'UF en equipos (costo)', c:''},
].map(x=>`<div class="kpi ${x.c}"><div class="n">${x.n}</div><div class="l">${x.l}</div></div>`).join('');

// --- muestra
document.querySelector('#muestra tbody').innerHTML = CASOS.map(c=>`
  <tr><td>${esc(c.ot)}<div class="src">${esc(c.archivo)}</div></td>
  <td class="num">${n0(c.hh)}</td><td class="num">${c.n_fases}</td></tr>`).join('');
document.getElementById('muestratot').innerHTML =
  `Total de las ${CASOS.length} implementaciones completas: <b>${n0(HH.medido)} HH de mediana sumada por fase</b>`;

document.querySelector('#excluidas tbody').innerHTML = EXC.map(e=>`
  <tr><td class="mono">${esc(e[0])}</td><td style="font-size:11.5px">${esc(e[1])}</td>
  <td style="font-size:12px;color:#8fa2c0">${esc(e[2])}</td></tr>`).join('');

// --- fases
const maxF = Math.max(...FASES.map(f=>f.mediana));
// --- HH por fase en UF y en CLP (tarifa de venta de la línea PMU, 1,2 UF/h)
const UF_H = 1.2;  // prellenado_config_v2.json → uf_por_hh_por_linea.PMU.venta
document.getElementById('fases').innerHTML = FASES.map((f,i)=>`
  <div class="f" onclick="this.classList.toggle('open')">
    <div class="frow">
      <div><div class="nm">${esc(f.fase)}</div><div class="rg">${f.n} de 6 casos · ${f.min}–${f.max} h</div></div>
      <div class="hh">${n0(f.mediana)} h</div>
      <div><div class="bar"><i style="width:${(f.mediana/maxF*100).toFixed(1)}%"></i></div>
      <div class="rg" style="margin-top:4px">${n0(f.mediana*UF_H)} UF</div></div>
    </div>
    <div class="tareas">${f.tareas.map(t=>`${esc(t.tarea)} <span class="mono">${n0(t.mediana)} h</span>`).join(' · ')}</div>
  </div>`).join('');

// --- roles
const totRol = ROLES.reduce((a,b)=>a+b.hh_medido,0);
document.querySelector('#roles tbody').innerHTML = ROLES.sort((a,b)=>b.hh_medido-a.hh_medido).map(r=>`
  <tr><td><b>${esc(r.rol)}</b></td>
  <td style="font-size:11.5px;color:#8fa2c0">${esc(r.fases.join(' · '))}</td>
  <td class="num">${n0(r.hh_medido)}</td><td class="num">${(r.hh_medido/totRol*100).toFixed(1)}%</td>
  <td style="font-size:11.5px;color:#8fa2c0">${esc(r.criterio)}</td></tr>`).join('') +
  `<tr class="tot"><td>Total medido de las fases</td><td></td><td class="num">${n0(totRol)}</td><td class="num">100%</td><td></td></tr>`;

// --- tareas nuevas
const tagCls = f => f.startsWith('MEDIDO')?'t-med':(f.startsWith('DERIVADO')?'t-der':'t-sup');
document.querySelector('#nuevas tbody').innerHTML = NUEVAS.map(t=>`
  <tr><td><b>${esc(t.tarea)}</b></td><td>${esc(t.rol)}</td><td class="num">${n0(t.hh)}</td>
  <td><span class="tag ${tagCls(t.fidelidad)}">${esc(t.fidelidad.split(' ')[0])}</span></td>
  <td style="font-size:11.5px;color:#a8bde0">${esc(t.base)}</td></tr>`).join('') +
  `<tr class="tot"><td>Total tareas nuevas</td><td></td><td class="num">${n0(totNuevas)}</td><td></td><td></td></tr>`;

// --- arquitectura: el SVG se dibuja aparte (src/arquitectura_svg.py); acá solo las decisiones
document.getElementById('decisiones').innerHTML = '<b>Las decisiones que ordenan el diseño</b><ul>' +
  ARQ.decisiones.map(d=>`<li>${esc(d)}</li>`).join('') + '</ul>';

// --- equipos
const totUsd = EQUIPOS.reduce((a,e)=>a+e.usd*e.cant,0);
document.querySelector('#equipos tbody').innerHTML = EQUIPOS.map(e=>`
  <tr><td><b>${esc(e.item)}</b>${e.arriendo?' <span class="tag t-der">arriendo</span>':''}</td>
  <td class="num">${e.cant}</td><td class="num">${e.usd.toLocaleString('es-CL')}</td>
  <td class="num">${(e.usd*e.cant/EQT.uf_usd).toFixed(1)}</td>
  <td>${e.n?`<span class="mono">n=${e.n}</span>`:'<span class="tag t-sup">sin n</span>'}</td>
  <td style="font-size:11.5px">${esc(e.para)}<div class="src">${esc(e.fuente)}</div></td></tr>`).join('') +
  `<tr class="tot"><td>Costo total equipos</td><td></td>
   <td class="num">${totUsd.toLocaleString('es-CL')}</td><td class="num">${n0(EQT.uf)}</td><td></td>
   <td style="font-weight:500;color:#a8bde0">UF/USD ${EQT.uf_usd}. Venta con margen ${EQT.margen_pct}%: <b>${n0(EQT.venta_uf)} UF</b></td></tr>`;

// --- logística
document.getElementById('logref').textContent = 'Referencia: ' + LOG.referencia + '. Los eventos son los de una visita de zona Norte; las horas son jornadas de 8 h por evento.';
document.querySelector('#log tbody').innerHTML = LOG.items.map(i=>`
  <tr><td>${esc(i.etiqueta)}</td><td class="num">${i.cantidad}</td><td class="num">${n0(i.hh)}</td></tr>`).join('') +
  `<tr class="tot"><td>Total logística</td><td></td><td class="num">${n0(HH.logistica)}</td></tr>`;

// --- pie
document.getElementById('foot').innerHTML =
 'Fuentes: <b>hoja &laquo;Calculo HH&raquo; de 6 BOMs reales</b> de implementación PMU/EDAG (OT 5223 Barrick, 5221 Guacolda, '+
 '5209 COMASA, 5222 Enlight, 5217 Arauco-Cholguan, 5194 AES EDAG) · costos_hardware.json (BOMs por ZIP+XML, sept 2026) · '+
 'prellenado_config_v2.json (435 BOMs únicos por OT) · Bases de Licitación Rev 0.<br>'+
 'Los rangos entre paréntesis son mínimo–máximo observado, no desviación estándar: con n≤6 un rango dice más que un promedio.<br>'+
 'Uso interno CONECTA.';
</script></body></html>"""

for k, v in (("__FASES__", FASES_JS), ("__ROLES__", ROLES_JS), ("__CASOS__", CASOS_JS),
             ("__NUEVAS__", NUEVAS_JS), ("__EQUIPOS__", EQUIPOS_JS), ("__ARQ__", ARQ_JS),
             ("__LOG__", LOG_JS), ("__HH__", HH_JS), ("__EQT__", EQT_JS), ("__EXC__", EXC_JS)):
    HTML = HTML.replace(k, v)

dest = out_path("ingenieria.html")
open(dest, "w").write(HTML)
print("OK ->", dest, "|", len(HTML), "bytes")
