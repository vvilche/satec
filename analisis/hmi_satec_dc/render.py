#!/usr/bin/env python3
"""Genera hmi_satec_dc.html: HMI de respaldo (demo simulada) para estudiar la medición DC
de un EM235/PM335 PRO y el desfase entre PAS, gateway Modbus y DAS.

Todo el dato vive en dato_hmi.json; este archivo solo dibuja.
La simulación del desfase es sintética y la pantalla lo declara.
"""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DATO = os.path.join(AQUI, "dato_hmi.json")
SALIDA = os.path.join(AQUI, "hmi_satec_dc.html")


def e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def tabla(cabeceras, filas):
    """Filas: lista de listas de celdas ya en HTML."""
    th = "".join(f"<th>{c}</th>" for c in cabeceras)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def construir(d):
    eq = d["equipo"]
    dc = eq["dc"]

    # --- caminos de entrada DC ---
    filas_caminos = []
    for c in d["caminos"]:
        vmax = f'{c["tension_max_v"]:,} V'.replace(",", ".") if c["tension_max_v"] else "—"
        filas_caminos.append([
            f'<strong>{e(c["nombre"])}</strong>',
            vmax,
            e(c["escala"]),
            e(c["cuando"]),
            f'<span class="riesgo">{e(c["riesgo"])}</span>',
        ])

    # --- las tres fuentes ---
    tarjetas = "".join(
        f"""<div class="fuente" data-f="{e(f['id'])}">
      <div class="fh">{e(f['nombre'])}</div>
      <div class="fq">{e(f['que_es'])}</div>
      <div class="fv">{e(f['verde'])}</div>
    </div>""" for f in d["fuentes"])

    # --- checklist ---
    checks = "".join(f'<li><span class="box"></span>{e(x)}</li>' for x in d["checklist"])

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(d['titulo'])}</title>
<style>
  :root {{
    --fondo:#0e1116; --panel:#161b23; --panel2:#1c232d; --linea:#2a3442;
    --texto:#e6edf5; --tenue:#8c9bad; --acento:#3fa9f5; --verde:#2ecc8f;
    --ambar:#f5b93f; --rojo:#e8564a; --mono:'SF Mono',Menlo,monospace;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--fondo); color:var(--texto);
    font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; font-size:15px; line-height:1.55; }}
  header {{ padding:26px 32px 20px; border-bottom:1px solid var(--linea); background:var(--panel); }}
  h1 {{ margin:0 0 6px; font-size:22px; font-weight:600; letter-spacing:-.2px; }}
  .sub {{ color:var(--tenue); font-size:13.5px; max-width:900px; }}
  .badge {{ display:inline-block; margin-top:12px; padding:4px 10px; border-radius:20px;
    background:rgba(245,185,63,.14); color:var(--ambar); font-size:11.5px; font-weight:600;
    letter-spacing:.6px; text-transform:uppercase; }}
  main {{ padding:26px 32px 60px; max-width:1180px; }}
  section {{ margin-bottom:30px; }}
  h2 {{ font-size:14px; text-transform:uppercase; letter-spacing:1px; color:var(--tenue);
    margin:0 0 14px; font-weight:600; }}
  .panel {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; padding:18px; }}

  /* pantalla del medidor */
  .hmi {{ display:grid; grid-template-columns:1.35fr 1fr; gap:18px; }}
  .pantalla {{ background:#0a0d12; border:1px solid var(--linea); border-radius:10px; padding:18px; }}
  .pantalla .cab {{ display:flex; justify-content:space-between; align-items:center;
    font-size:11.5px; color:var(--tenue); letter-spacing:.5px; text-transform:uppercase;
    border-bottom:1px solid var(--linea); padding-bottom:10px; margin-bottom:14px; }}
  .led {{ display:inline-block; width:8px; height:8px; border-radius:50%; background:var(--verde);
    margin-right:6px; animation:pulso 2s infinite; }}
  @keyframes pulso {{ 0%,100%{{opacity:1}} 50%{{opacity:.35}} }}
  .mag {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-bottom:16px; }}
  .mag div {{ background:var(--panel2); border-radius:8px; padding:12px 14px; }}
  .mag .et {{ font-size:11px; color:var(--tenue); letter-spacing:.4px; text-transform:uppercase; }}
  .mag .val {{ font-family:var(--mono); font-size:26px; font-weight:500; margin-top:4px;
    font-variant-numeric:tabular-nums; }}
  .mag .u {{ font-size:13px; color:var(--tenue); margin-left:3px; }}
  .fases {{ font-family:var(--mono); font-size:12.5px; }}
  .fases tr td {{ padding:5px 8px; border-bottom:1px solid rgba(42,52,66,.5); }}
  .fases tr td:first-child {{ color:var(--tenue); }}
  .fases tr td:last-child {{ text-align:right; font-variant-numeric:tabular-nums; }}

  /* comparador de fuentes */
  .comp {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }}
  .fuente {{ background:var(--panel2); border:1px solid var(--linea); border-radius:9px; padding:14px; }}
  .fuente .fh {{ font-weight:600; font-size:13.5px; margin-bottom:4px; }}
  .fuente .fq {{ font-size:12px; color:var(--tenue); margin-bottom:10px; }}
  .fuente .fv {{ font-size:12px; color:var(--verde); line-height:1.45; }}
  .fuente .num {{ font-family:var(--mono); font-size:24px; font-variant-numeric:tabular-nums;
    margin:10px 0 2px; }}
  .fuente .uu {{ font-size:11.5px; color:var(--tenue); }}
  .fuente.on {{ border-color:var(--acento); }}

  .delta {{ margin-top:14px; padding:12px 14px; border-radius:8px; background:rgba(245,185,63,.08);
    border-left:3px solid var(--ambar); font-size:13px; }}
  .delta b {{ color:var(--ambar); }}

  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; font-weight:600; color:var(--tenue); font-size:11.5px;
    text-transform:uppercase; letter-spacing:.5px; padding:8px 10px; border-bottom:1px solid var(--linea); }}
  td {{ padding:11px 10px; border-bottom:1px solid rgba(42,52,66,.55); vertical-align:top; }}
  .riesgo {{ color:var(--ambar); }}
  .nota {{ margin-top:12px; font-size:12.5px; color:var(--tenue); }}
  .diag {{ display:grid; grid-template-columns:1fr; gap:12px; }}
  .diag div {{ background:var(--panel2); border-radius:9px; padding:14px 16px; }}
  .diag .t {{ font-size:11.5px; text-transform:uppercase; letter-spacing:.6px;
    color:var(--acento); margin-bottom:6px; font-weight:600; }}
  ul.check {{ list-style:none; padding:0; margin:0; }}
  ul.check li {{ padding:9px 0; border-bottom:1px solid rgba(42,52,66,.5); display:flex; gap:10px; }}
  .box {{ flex:0 0 15px; height:15px; border:1.5px solid var(--linea); border-radius:4px; margin-top:2px; }}
  .graf {{ width:100%; height:190px; }}
  footer {{ padding:18px 32px 40px; color:var(--tenue); font-size:12px; border-top:1px solid var(--linea); }}
  @media (max-width:900px) {{ .hmi,.comp,.mag {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<header>
  <h1>{e(d['titulo'])}</h1>
  <div class="sub">{e(d['subtitulo'])}</div>
  <div class="badge">{e(d['aviso'])} · datos generados, sin conexión a equipo</div>
</header>

<main>

<section>
  <h2>1 · Pantalla del medidor</h2>
  <div class="hmi">
    <div class="pantalla">
      <div class="cab"><span><span class="led"></span>EM235 PRO · medición DC</span><span id="reloj">—</span></div>
      <div class="mag">
        <div><div class="et">Tensión DC</div><div class="val"><span id="v">—</span><span class="u">V</span></div></div>
        <div><div class="et">Corriente DC</div><div class="val"><span id="i">—</span><span class="u">A</span></div></div>
        <div><div class="et">Potencia DC</div><div class="val"><span id="p">—</span><span class="u">kW</span></div></div>
      </div>
      <table class="fases">
        <tr><td>Camino de entrada</td><td id="camino">—</td></tr>
        <tr><td>Factor de escala</td><td id="factor">—</td></tr>
        <tr><td>Registros Modbus</td><td>120 asignables</td></tr>
        <tr><td>Timestamp</td><td id="ts">—</td></tr>
      </table>
    </div>

    <div class="panel">
      <h2 style="margin-bottom:12px">Las tres fuentes</h2>
      <div class="comp" id="comp"></div>
      <div class="delta" id="delta">—</div>
    </div>
  </div>
</section>

<section>
  <h2>2 · El desfase en el tiempo</h2>
  <div class="panel">
    <svg class="graf" id="graf" viewBox="0 0 900 190" preserveAspectRatio="none"></svg>
    <div class="nota">La curva azul es el medidor; la verde, lo que ve el gateway; la ámbar, lo que llega al DAS.
      Si el cociente entre ellas se mantiene constante, el problema es de escala y no de medición.</div>
  </div>
</section>

<section>
  <h2>3 · Caminos de entrada DC y su escala</h2>
  <div class="panel">
    {tabla(["Camino", "Tensión máx.", "Escala", "Cuándo se usa", "Qué sale mal si no se aplica"], filas_caminos)}
    <div class="nota"><strong>VRM:</strong> {e(dc['nota_vrm'])} · Corriente hasta {dc['corriente_max_a']:,} A por sensor Hall.
      Tensión directa {dc['tension_directa_v']} V, con VRM {dc['tension_con_vrm_v']:,} V.</div>
  </div>
</section>

<section>
  <h2>4 · Cómo se leería el diagnóstico</h2>
  <div class="diag">
    <div><div class="t">Hipótesis de partida</div>{e(d['diagnostico']['hipotesis'])}</div>
    <div><div class="t">Qué distingue escala de otro problema</div>{e(d['diagnostico']['señal'])}</div>
    <div><div class="t">Lo que muestra esta demo</div>{e(d['diagnostico']['prueba'])}</div>
  </div>
</section>

<section>
  <h2>5 · Lo que hay que pedir antes de la reunión</h2>
  <div class="panel"><ul class="check">{checks}</ul></div>
</section>

</main>

<footer>
  HMI de respaldo CONECTA · demo simulada para estudio. La especificación del equipo sale de la ficha de producto;
  el comportamiento del desfase es generado y sirve para discutir el método, no para concluir sobre una instalación real.
  Las tres fuentes y los caminos de entrada se declaran en <code>dato_hmi.json</code>.
</footer>

<script>
const D = {json.dumps(d["fuentes"], ensure_ascii=False)};
const CAMINOS = {json.dumps(d["caminos"], ensure_ascii=False)};

// --- estado de la simulación -------------------------------------------------
// El medidor es la referencia. El gateway aplica un factor de escala y el DAS otro,
// cada uno con su propio retardo de muestreo. Esa diferencia es lo que se reproduce.
const estado = {{
  camino: CAMINOS[1],           // el caso de un parque de 1.500 V: con VRM
  factor: 0.9646,               // del medidor al gateway
  factor2: 0.9581,              // del medidor al DAS
  t: 0,
}};

const fmt = (n, dec = 1) => n.toLocaleString('es-CL', {{minimumFractionDigits: dec, maximumFractionDigits: dec}});

function base(t) {{
  // Potencia del parque: rampa suave con ruido de nube. No es una serie medida.
  const rampa = 0.55 + 0.30 * Math.sin(t / 38) + 0.08 * Math.sin(t / 7.5);
  const nube = 0.012 * Math.sin(t / 2.3) + 0.006 * Math.sin(t / 0.7);
  return Math.max(0.05, Math.min(1, rampa + nube));
}}

function dibujarFuentes(vMed, vGw, vDas) {{
  const vals = {{ pas: vMed, gateway: vGw, das: vDas }};
  document.getElementById('comp').innerHTML = D.map(f => `
    <div class="fuente" data-f="${{f.id}}">
      <div class="fh">${{f.nombre}}</div>
      <div class="num">${{fmt(vals[f.id], 0)}}</div>
      <div class="uu">kW</div>
      <div class="fq" style="margin-top:8px">${{f.que_es}}</div>
    </div>`).join('');
}}

const hist = {{ med: [], gw: [], das: [] }};

function paso() {{
  estado.t += 1;
  const p = base(estado.t);
  // El medidor mide una planta de 1.500 V DC. La potencia sale de tensión por corriente.
  const vTension = 1240 + 170 * p + 6 * Math.sin(estado.t / 1.7);   // V DC
  const vCorriente = (p * 980.0 * 1000) / vTension;                  // A DC
  const vMed = vTension * vCorriente / 1000;                         // kW del medidor
  const vGw  = vMed * estado.factor;          // lo que ve el gateway
  const vDas = vMed * estado.factor2;         // lo que llega al DAS

    document.getElementById('v').textContent = fmt(vTension, 1);
  document.getElementById('i').textContent = fmt(vCorriente, 0);
  document.getElementById('p').textContent = fmt(vMed, 0);
  document.getElementById('camino').textContent = estado.camino.nombre;
  document.getElementById('factor').textContent = estado.camino.escala;

  const d = new Date();
  const hh = String(d.getHours()).padStart(2,'0'), mm = String(d.getMinutes()).padStart(2,'0');
  const ss = String(d.getSeconds()).padStart(2,'0');
  document.getElementById('reloj').textContent = `${{hh}}:${{mm}}:${{ss}}`;
  document.getElementById('ts').textContent = `${{hh}}:${{mm}}:${{ss}}.${{String(d.getMilliseconds()).padStart(3,'0')}}`;

  dibujarFuentes(vMed, vGw, vDas);

  const pctGw = (vGw / vMed - 1) * 100, pctDas = (vDas / vMed - 1) * 100;
  document.getElementById('delta').innerHTML =
    `Gateway <b>${{pctGw.toFixed(2)}} %</b> y DAS <b>${{pctDas.toFixed(2)}} %</b> respecto del medidor. ` +
    `El cociente se mantiene constante: es escala, no error de medición.`;

  [['med', vMed],['gw', vGw],['das', vDas]].forEach(([k, v]) => {{
    hist[k].push(v);
    if (hist[k].length > 120) hist[k].shift();
  }});
  graficar();
}}

function graficar() {{
  const svg = document.getElementById('graf');
  const W = 900, H = 190, pad = 8;
  const todas = [...hist.med, ...hist.gw, ...hist.das];
  if (!todas.length) return;
  const max = Math.max(...todas) * 1.04, min = Math.min(...todas) * 0.96;
  const y = v => pad + (H - 2*pad) * (1 - (v - min) / (max - min || 1));
  const linea = (arr, color) => {{
    if (arr.length < 2) return '';
    const dx = (W - 2*pad) / (arr.length - 1);
    return `<polyline fill="none" stroke="${{color}}" stroke-width="1.8" points="` +
      arr.map((v,i) => `${{(pad + i*dx).toFixed(1)}},${{y(v).toFixed(1)}}`).join(' ') + `"/>`;
  }};
  svg.innerHTML = linea(hist.med, '#3fa9f5') + linea(hist.gw, '#2ecc8f') + linea(hist.das, '#f5b93f');
}}

paso();
setInterval(paso, 700);
</script>
</body>
</html>
"""


def main():
    with open(DATO, encoding="utf-8") as f:
        d = json.load(f)
    html = construir(d)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"escrito: {SALIDA}")
    print(f"  equipo: {', '.join(d['equipo']['familias'])}")
    print(f"  caminos: {len(d['caminos'])} · fuentes: {len(d['fuentes'])} · checklist: {len(d['checklist'])}")
    print(f"  {os.path.getsize(SALIDA)} bytes")


if __name__ == "__main__":
    main()
