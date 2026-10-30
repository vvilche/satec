#!/usr/bin/env python3
"""HTML del set de preguntas al Mandante. Lee data/preguntas.json.

Salida: out/preguntas.html   Uso: python preguntas_html.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path, out as out_path

D = json.load(open(data_path("preguntas.json")))


def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preguntas al Mandante — SSCC Central Santa Isabel</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b1020;--card:#111a2e;--card2:#131d34;--line:#1e2a47;--ink:#e6edf7;--mut:#8fa2c0;
--ac:#2563eb;--am:#d97706;--ok:#10b981;--gy:#64748b;--rojo:#e05252}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,system-ui,sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:1180px;margin:0 auto;padding:32px 24px 90px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:-.5px;font-weight:800}
.sub{color:var(--mut);font-size:13.5px;max-width:900px}
h2{font-size:15px;margin:36px 0 4px;font-weight:700}
h2 span{color:var(--ac);font-weight:500;font-size:12.5px}
.lead{color:var(--mut);font-size:12.5px;margin-bottom:14px;max-width:900px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:26px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px 18px}
.kpi .n{font-family:'IBM Plex Mono',monospace;font-size:26px;font-weight:600;color:#fff}
.kpi .l{font-size:10.5px;color:var(--mut);margin-top:2px;text-transform:uppercase;letter-spacing:.5px}
.kpi.r{border-color:#5c2323}.kpi.r .n{color:#f09090}
.filtro{display:flex;gap:8px;margin:18px 0 6px;flex-wrap:wrap}
.filtro button{background:var(--card2);border:1px solid var(--line);color:var(--mut);border-radius:100px;
padding:7px 16px;font-size:12px;font-weight:600;cursor:pointer;font-family:inherit}
.filtro button.on{background:#1d3a6b;border-color:var(--ac);color:#fff}
.q{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:0;margin-bottom:12px;overflow:hidden}
.q.bloq{border-left:3px solid var(--rojo)}
.qh{padding:14px 18px;display:grid;grid-template-columns:56px 1fr;gap:12px;align-items:start}
.qn{font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:600;color:var(--ac);padding-top:2px}
.qt{font-size:14px;font-weight:600;color:#fff}
.tags{margin-top:7px;display:flex;gap:6px;flex-wrap:wrap}
.tag{font-size:9.5px;font-weight:700;padding:3px 9px;border-radius:100px;text-transform:uppercase;letter-spacing:.4px}
.t-bloq{background:#3a1414;border:1px solid #6b2020;color:#f09090}
.t-gap{background:#0f1a2e;border:1px solid #2d4a8a;color:#9dc0ff}
.t-no{background:#1e2433;border:1px solid #334155;color:#94a3b8}
.qb{padding:0 18px 16px 86px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:820px){.qb{grid-template-columns:1fr;padding-left:18px}.qh{grid-template-columns:42px 1fr}}
.lbl{font-size:9.5px;text-transform:uppercase;letter-spacing:.6px;color:var(--mut);font-weight:600;margin-bottom:3px}
.txt{font-size:12.5px;color:#c3cfe2}
.riesgo .txt{color:#e0b073}
.src{font-size:10.5px;color:#5f7194;font-style:italic;margin-top:5px}
.oculto{display:none}
.resumen{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin:18px 0}
.resumen table{width:100%;border-collapse:collapse;font-size:12.5px}
.resumen td{padding:6px 8px;border-bottom:1px solid rgba(30,42,71,.6)}
.resumen tr:last-child td{border-bottom:none}
.resumen td:last-child{text-align:right;font-family:'IBM Plex Mono',monospace;color:#fff}
.note{background:#1a1408;border:1px solid #5c431f;border-radius:14px;padding:14px 18px;font-size:12.5px;color:#e0c9a8;margin:18px 0}
.note b{color:var(--am)}
.note.blue{background:#0f1a2e;border-color:#2d4a8a;color:#a8bde0}
.note.blue b{color:#9dc0ff}
.foot{margin-top:34px;border-top:1px solid var(--line);padding-top:15px;color:#5f7194;font-size:11.5px;line-height:1.8}
</style></head><body><div class="wrap">

<h1>Preguntas al Mandante — Central Santa Isabel</h1>
<div class="sub">Lo que hay que preguntar antes de firmar, y por qué cada pregunta importa. Cada una declara el gap que
cierra, qué fuente la respalda, y <b>qué pasa si la respuesta es «no» o «no sabemos»</b> — porque ese es el escenario
que cambia el precio o el plazo.</div>

<div class="kpis" id="kpis"></div>

<div class="filtro" id="filtro">
  <button class="on" data-f="todas">Todas</button>
  <button data-f="bloq">Solo bloqueantes</button>
  <button data-f="A">A · Alcance</button>
  <button data-f="B">B · Gap 8</button>
  <button data-f="C">C · Gap 9</button>
  <button data-f="D">D · Gaps 10 y 14</button>
  <button data-f="E">E · Terreno</button>
  <button data-f="F">F · Contrato</button>
</div>

<div id="lista"></div>

<h2>Cobertura de los gaps <span>— ninguna pregunta sin gap, ningún gap sin pregunta</span></h2>
<div class="resumen" id="cobertura"></div>

<div class="note blue"><b>Cómo usarlas.</b> Las bloqueantes van en un solo correo, numeradas, con la fecha en que se
necesitan las respuestas. Las demás se llevan al levantamiento: preguntarlas antes hace que la oferta parezca
suposición; preguntarlas en terreno las convierte en hallazgo. El set completo se adjunta a la oferta como
<section>«supuestos y dependencias del Mandante», que es lo que las Bases piden declarar.</div>

<div class="note"><b>Lo que estas preguntas NO resuelven.</b> Ninguna pregunta cierra el gap 9 por sí sola: la carta
DE05186-26 ya imputa incumplimiento de plazo. Si el CEN fijó un plazo conminatorio, la urgencia se gestiona con el
Mandante antes de discutir precio, no después.</div>

<div class="foot" id="foot"></div>
</div>

<script>
const B = __BLOQUES__, R = __RESUMEN__;
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

document.getElementById('kpis').innerHTML = [
  {n:R.total, l:'preguntas en total', c:''},
  {n:R.bloqueantes, l:'bloqueantes (sin respuesta no se cierra)', c:'r'},
  {n:R.no_bloqueantes, l:'para el levantamiento', c:''},
  {n:R.bloques, l:'bloques temáticos', c:''},
  {n:Object.keys(R.por_gap).length, l:'temas cubiertos', c:''}
].map(x=>`<div class="kpi ${x.c}"><div class="n">${x.n}</div><div class="l">${x.l}</div></div>`).join('');

function render(filtro){
  const out = [];
  B.forEach(b => {
    const qs = b.preguntas.filter(p => filtro==='todas' || (filtro==='bloq' ? p.bloqueante : b.id===filtro));
    if (!qs.length) return;
    out.push(`<h2>${esc(b.id)} · ${esc(b.nombre)} <span>— ${qs.length} de ${b.preguntas.length}</span></h2>`);
    out.push(`<div class="lead">${esc(b.lead)}</div>`);
    qs.forEach(p => {
      out.push(`<div class="q ${p.bloqueante?'bloq':''}">
        <div class="qh"><div class="qn">${esc(p.n)}</div><div>
          <div class="qt">${esc(p.q)}</div>
          <div class="tags">
            ${p.bloqueante?'<span class="tag t-bloq">Bloqueante</span>':''}
            <span class="tag t-gap">${esc(p.gap)}</span>
          </div>
        </div></div>
        <div class="qb">
          <div><div class="lbl">Por qué se pregunta</div><div class="txt">${esc(p.por_que)}</div>
            <div class="src">Fuente: ${esc(p.fuente)}</div></div>
          <div class="riesgo"><div class="lbl">Si la respuesta es «no» o «no sabemos»</div>
            <div class="txt">${esc(p.si_no)}</div></div>
        </div>
      </div>`);
    });
  });
  document.getElementById('lista').innerHTML = out.join('');
}
render('todas');

document.querySelectorAll('#filtro button').forEach(b => {
  b.onclick = () => {
    document.querySelectorAll('#filtro button').forEach(x=>x.classList.remove('on'));
    b.classList.add('on');
    render(b.dataset.f);
  };
});

document.getElementById('cobertura').innerHTML =
  '<table><tbody>' +
  Object.entries(R.por_gap).sort((a,b)=>b[1]-a[1]).map(([g,n])=>
    `<tr><td>${esc(g)}</td><td>${n} ${n===1?'pregunta':'preguntas'}</td></tr>`).join('') +
  '</tbody></table>';

document.getElementById('foot').innerHTML =
 'Fuentes de cada pregunta: <b>Bases de Licitación SSCC Central Santa Isabel Rev 0</b> · expediente del Coordinador '+
 '(docs 262443 estudio P-Q, 344920 informe PPyD, 251424 unilineal, cartas DE05186-26 y DE06777-26) · '+
 'arquitectura de señales (enlaces sin definir) · BOMs reales de CONECTA.<br>'+
 'Uso interno CONECTA.';
</script></body></html>"""

HTML = HTML.replace("__BLOQUES__", js(D["bloques"])).replace("__RESUMEN__", js(D["resumen"]))

dest = out_path("preguntas.html")
open(dest, "w").write(HTML)
print("OK ->", dest, "|", len(HTML), "bytes")
