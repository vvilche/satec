#!/usr/bin/env python3
"""Genera laboratorio_satec_usach.html desde dato_laboratorio.json.

Documento único de lectura: propuesta de laboratorio, aplicaciones docentes y
oferta académica con perfiles. Todo el dato vive en el JSON; aquí solo se dibuja.
"""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DATO = os.path.join(AQUI, "dato_laboratorio.json")
SALIDA = os.path.join(AQUI, "laboratorio_satec_usach.html")


def e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def bloque(num, titulo, cuerpo):
    return (f'<section class="bloque"><div class="cab"><span class="num">{num}</span>'
            f'<h2>{e(titulo)}</h2></div>{cuerpo}</section>')


def lista(items, clase=""):
    return f'<ul class="{clase}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def tabla(cabs, filas, clase=""):
    th = "".join(f"<th>{e(c)}</th>" for c in cabs)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return (f'<div class="tw"><table class="{clase}"><thead><tr>{th}</tr></thead>'
            f"<tbody>{trs}</tbody></table></div>")


def tarjeta(label, valor, pie=""):
    return (f'<div class="kpi"><div class="kl">{e(label)}</div><div class="kv">{valor}</div>'
            f'{f"<div class=kp>{e(pie)}</div>" if pie else ""}</div>')


def construir(d):
    p = d["portada"]
    ctx = d["contexto"]
    lab = d["laboratorio"]

    # --- 1. contexto ---
    cuerpo1 = f"""
      <p class="lead">{e(ctx["por_que_ahora"])}</p>
      <p>{e(ctx["la_oportunidad"])}</p>
      <div class="fuente"><b>Fuentes:</b> {e(" · ".join(ctx["fuentes"]))}</div>"""

    # --- 2. tesis ---
    cuerpo2 = f"""
      <div class="tesis">{e(d["tesis"]["en_una_frase"])}</div>
      <h3>Por qué SATEC y no otro</h3>
      {lista([e(x) for x in d["tesis"]["por_que_satec_y_no_otro"]], "bullets")}"""

    # --- 3. laboratorio: bancos ---
    filas_b = []
    for b in lab["bancos"]:
        filas_b.append([
            f'<span class="bid">{e(b["id"])}</span>',
            f'<strong>{e(b["nombre"])}</strong>',
            lista([e(x) for x in b["equipos"]], "mini"),
            e(b["habilita"]),
            e(b["por_que_en_el_lab"]),
            e(b["reusa"]),
        ])
    cuerpo3 = f"""
      <p class="lead">{e(lab["principio"])}</p>
      {tabla(["", "Banco", "Equipos", "Qué habilita", "Por qué entra al laboratorio", "Qué reutiliza del actual"], filas_b, "bancos")}
      <div class="dos">
        <div class="panel">
          <h3>Dotación mínima para arrancar</h3>
          <p>{e(lab["dotacion_minima_para_arrancar"]["nota"])}</p>
          {lista([e(x) for x in lab["dotacion_minima_para_arrancar"]["equipos"]], "bullets")}
        </div>
        <div class="panel">
          <h3>Lo que no se compra porque ya existe</h3>
          {lista([e(x) for x in lab["infraestructura_que_no_se_compra"]], "bullets chico")}
        </div>
      </div>
      <div class="panel brechas">
        <h3>Brechas del laboratorio que esta propuesta cierra</h3>
        {lista([e(x) for x in lab["brechas_del_laboratorio_que_esta_propuesta_cierra"]], "bullets")}
      </div>"""

    # --- 4. aplicaciones ---
    tarjetas_ap = []
    for a in d["aplicaciones"]:
        tarjetas_ap.append(f"""
        <article class="ap">
          <div class="aph"><span class="apn">{e(a['id'])}</span>{e(a['nombre'])}</div>
          <div class="apb">
            <div class="row"><span class="rl">Qué enseña</span><span class="rv">{e(a['que_ensena'])}</span></div>
            <div class="row"><span class="rl">Con qué banco</span><span class="rv">{e(a['con_que'])}</span></div>
            <div class="row"><span class="rl">Quién lo compra</span><span class="rv">{e(a['quien_lo_compra'])}</span></div>
            <div class="row"><span class="rl">Mercado</span><span class="rv">{e(a['mercado'])}</span></div>
          </div>
        </article>""")
    cuerpo4 = f'<div class="aps">{"".join(tarjetas_ap)}</div>'

    # --- 5. oferta académica ---
    prods = []
    for q in d["oferta_academica"]["productos"]:
        pr = q["precio"]
        prods.append(f"""
        <article class="prod">
          <div class="ph"><span class="pid">{e(q['id'])}</span><span class="pnom">{e(q['nombre'])}</span>
            <span class="ptag {e(pr['tipo'].lower())}">{e(pr['tipo'])}</span></div>
          <div class="pmeta"><span><b>Formato</b> {e(q['formato'])}</span></div>
          <div class="pbody">
            <div class="row"><span class="rl">Público</span><span class="rv">{e(q['publico'])}</span></div>
            <div class="row"><span class="rl">Contenido</span><span class="rv">{e(q['contenido'])}</span></div>
            <div class="row"><span class="rl">Precio</span><span class="rv"><strong class="precio">{e(pr['valor'])}</strong><br><span class="base">{e(pr['base'])}</span></span></div>
            <div class="row"><span class="rl">Margen</span><span class="rv">{e(q['margen'])}</span></div>
            <div class="row"><span class="rl">Riesgo</span><span class="rv riesgo">{e(q['riesgo'])}</span></div>
          </div>
        </article>""")
    an = d["oferta_academica"]["ancla_de_precio_de_mercado"]
    cuerpo5 = f"""
      <p class="lead">{e(d['oferta_academica']['principio_de_diseno'])}</p>
      <div class="prods">{''.join(prods)}</div>
      <div class="panel ancla">
        <h3>Ancla de precio de mercado</h3>
        <p>{e(an['descrito'])}</p>
        {tabla(["Referencia", "Precio verificado", "Nivel"], [
            [e(an['diplomado']['producto']), f"<strong>{e(an['diplomado']['precio'])}</strong>", e(an['diplomado']['nivel'])],
            [e(an['curso_corto']['producto']), f"<strong>{e(an['curso_corto']['precio'])}</strong>", e(an['curso_corto']['nivel'])],
        ])}
        <p class="implicancia">{e(an['implicancia'])}</p>
        <div class="fuente"><b>Fuente:</b> {e(an['fuente'])}</div>
      </div>"""

    # --- 6. perfiles ---
    filas_pf = [[
        f'<strong>{e(x["rol"])}</strong>',
        e(x["dedicacion"]),
        e(x["perfil"]),
        e(x["por_que"]),
    ] for x in d["perfiles"]]
    cuerpo6 = tabla(["Rol", "Dedicación", "Perfil", "Por qué hace falta"], filas_pf, "perfiles")

    # --- 7. modelo de negocio ---
    mn = d["modelo_de_negocio"]
    filas_mn = [[e(f["fuente"]), e(f["que_es"]), e(f["riesgo"])] for f in mn["tres_fuentes_de_ingreso"]]
    cuerpo7 = f"""
      {tabla(["Fuente de ingreso", "Qué es", "Riesgo"], filas_mn, "ingresos")}
      <div class="panel porquee">{e(mn['por_que_el_tercero_importa'])}</div>
      <div class="panel nopromete">
        <h3>Lo que esta propuesta no promete</h3>
        {lista([e(x) for x in mn['lo_que_no_se_promete']], 'bullets')}
      </div>"""

    # --- 8. riesgos ---
    filas_r = [[e(r["riesgo"]), e(r["senal"]), e(r["mitigacion"])] for r in d["riesgos"]]
    cuerpo8 = tabla(["Riesgo", "Cómo se detecta", "Mitigación"], filas_r, "riesgos")

    # --- 9. secuencia ---
    filas_s = [[
        f'<strong>{e(s["fase"])}</strong>',
        e(s["duracion"]),
        e(s["entregable"]),
        e(s["quien"]),
    ] for s in d["secuencia"]]
    cuerpo9 = tabla(["Fase", "Duración", "Entregable", "Quién"], filas_s, "secuencia")

    # --- 10. preguntas abiertas ---
    cuerpo10 = f"""
      <p class="lead">Son las decisiones que no se pueden tomar en este documento porque no dependen de criterio técnico: dependen de cómo se estructure el convenio.</p>
      {lista([e(x) for x in d['preguntas_abiertas']], 'preguntas')}"""

    kpis = "".join([
        tarjeta("Bancos", str(len(lab["bancos"])), "equipos que habilitan currículo"),
        tarjeta("Aplicaciones", str(len(d["aplicaciones"])), "cada una con banco asignado"),
        tarjeta("Productos académicos", str(len(d["oferta_academica"]["productos"])), "cuatro públicos distintos"),
        tarjeta("Perfiles", str(len(d["perfiles"])), "incluye el alumno objetivo"),
    ])

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['titulo'])}</title>
<style>
  :root {{
    --fondo:#0f1216; --panel:#171c23; --panel2:#1d242d; --linea:#2a333f;
    --texto:#e8eef5; --tenue:#8b9aab; --acento:#4aa8e0; --verde:#38c98a;
    --ambar:#e8b44a; --rojo:#e0655a; --violeta:#8b7ce8;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--fondo); color:var(--texto); line-height:1.6; font-size:15px;
    font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; }}
  header {{ padding:40px 40px 30px; border-bottom:1px solid var(--linea);
    background:linear-gradient(160deg,#171c23,#0f1216); }}
  header h1 {{ margin:0 0 8px; font-size:30px; font-weight:600; letter-spacing:-.5px; }}
  header .st {{ color:var(--tenue); font-size:15px; max-width:820px; }}
  header .ver {{ margin-top:14px; font-size:12px; color:var(--tenue); letter-spacing:.4px; }}
  .aviso {{ margin-top:16px; padding:10px 14px; border-radius:8px; font-size:12.5px;
    background:rgba(232,180,74,.09); border-left:3px solid var(--ambar); color:#d9c48d; max-width:900px; }}
  main {{ max-width:1200px; margin:0 auto; padding:8px 40px 80px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:26px 0 8px; }}
  .kpi {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; padding:14px 16px; }}
  .kl {{ font-size:11px; text-transform:uppercase; letter-spacing:.7px; color:var(--tenue); }}
  .kv {{ font-size:26px; font-weight:600; margin:4px 0 2px; }}
  .kp {{ font-size:11.5px; color:var(--tenue); }}
  .bloque {{ margin-top:44px; }}
  .cab {{ display:flex; align-items:baseline; gap:12px; margin-bottom:16px;
    border-bottom:1px solid var(--linea); padding-bottom:10px; }}
  .num {{ font-size:12px; font-weight:700; color:var(--acento); letter-spacing:1px; min-width:26px; }}
  .cab h2 {{ margin:0; font-size:18px; font-weight:600; letter-spacing:-.2px; }}
  p {{ margin:0 0 12px; max-width:920px; }}
  .lead {{ font-size:15.5px; color:#cfdbe8; }}
  h3 {{ font-size:13.5px; text-transform:uppercase; letter-spacing:.7px;
    color:var(--acento); margin:22px 0 10px; font-weight:600; }}
  .tesis {{ background:var(--panel2); border-left:3px solid var(--acento); border-radius:0 10px 10px 0;
    padding:16px 20px; font-size:16px; line-height:1.55; margin-bottom:8px; }}
  .fuente {{ font-size:11.5px; color:var(--tenue); margin:10px 0 0; padding:8px 12px;
    background:rgba(139,154,171,.07); border-radius:6px; }}
  ul.bullets {{ margin:8px 0; padding-left:20px; max-width:900px; }}
  ul.bullets li {{ margin-bottom:6px; }}
  ul.bullets.chico li {{ font-size:13.5px; color:#c4d0dc; }}
  .tw {{ overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; padding:9px 11px; font-size:11px; text-transform:uppercase;
    letter-spacing:.5px; color:var(--tenue); border-bottom:1px solid var(--linea); font-weight:600; }}
  td {{ padding:12px 11px; border-bottom:1px solid rgba(42,51,63,.6); vertical-align:top; }}
  .bid {{ font-family:'SF Mono',Menlo,monospace; font-size:11.5px; color:var(--acento);
    background:rgba(74,168,224,.12); padding:2px 7px; border-radius:4px; }}
  ul.mini {{ margin:0; padding-left:16px; font-size:12.5px; color:#c4d0dc; }}
  .dos {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:18px; }}
  .panel {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; padding:16px 18px; }}
  .brechas {{ margin-top:14px; }}
  .brechas li {{ color:var(--verde); }}
  .aps {{ display:grid; gap:12px; }}
  .ap {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; overflow:hidden; }}
  .aph {{ padding:13px 18px; background:var(--panel2); font-weight:600; font-size:14.5px;
    display:flex; align-items:center; gap:10px; }}
  .apn {{ font-family:'SF Mono',Menlo,monospace; font-size:11.5px; color:var(--acento);
    background:rgba(74,168,224,.14); padding:2px 7px; border-radius:4px; }}
  .apb {{ padding:14px 18px 6px; }}
  .row {{ display:grid; grid-template-columns:130px 1fr; gap:12px; margin-bottom:10px; }}
  .rl {{ font-size:11px; text-transform:uppercase; letter-spacing:.5px; color:var(--tenue); padding-top:3px; }}
  .rv {{ font-size:13.5px; }}
  .prods {{ display:grid; gap:14px; margin-top:16px; }}
  .prod {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; overflow:hidden; }}
  .ph {{ display:flex; align-items:center; gap:10px; padding:14px 18px; background:var(--panel2); }}
  .pid {{ font-family:'SF Mono',Menlo,monospace; font-size:11.5px; color:var(--acento);
    background:rgba(74,168,224,.14); padding:2px 7px; border-radius:4px; }}
  .pnom {{ font-weight:600; font-size:14.5px; flex:1; }}
  .ptag {{ font-size:10px; letter-spacing:.6px; text-transform:uppercase; padding:3px 8px;
    border-radius:20px; background:rgba(139,124,232,.16); color:var(--violeta); }}
  .pmeta {{ padding:10px 18px 0; font-size:12.5px; color:#c4d0dc; }}
  .pbody {{ padding:12px 18px 8px; }}
  .precio {{ color:var(--verde); font-size:14px; }}
  .base {{ font-size:12px; color:var(--tenue); }}
  .riesgo {{ color:var(--ambar); }}
  .ancla {{ margin-top:16px; }}
  .implicancia {{ margin-top:12px; font-size:14px; color:#cfdbe8; }}
  .porquee {{ margin-top:14px; border-left:3px solid var(--verde); font-size:14px; }}
  .nopromete {{ margin-top:12px; border-left:3px solid var(--rojo); }}
  .nopromete h3 {{ color:var(--rojo); margin-top:0; }}
  ul.preguntas {{ list-style:none; padding:0; }}
  ul.preguntas li {{ padding:12px 16px; background:var(--panel); border:1px solid var(--linea);
    border-radius:8px; margin-bottom:9px; font-size:14px; }}
  ul.preguntas li:before {{ content:"?"; color:var(--ambar); font-weight:700; margin-right:10px; }}
  footer {{ border-top:1px solid var(--linea); padding:22px 40px 50px; color:var(--tenue); font-size:12px; }}
  @media (max-width:880px) {{ .kpis,.dos {{ grid-template-columns:1fr 1fr; }} .row {{ grid-template-columns:1fr; gap:3px; }} main {{ padding:8px 20px 60px; }} }}
</style>
</head>
<body>
<header>
  <h1>{e(p['titulo'])}</h1>
  <div class="st">{e(p['subtitulo'])}</div>
  <div class="ver">{e(p['version'])}</div>
  <div class="aviso">{e(p['aviso'])}</div>
</header>
<main>
  <div class="kpis">{kpis}</div>
  {bloque("01", "De dónde viene esto", cuerpo1)}
  {bloque("02", "La tesis", cuerpo2)}
  {bloque("03", "El laboratorio: cinco bancos, uno por currículo", cuerpo3)}
  {bloque("04", "Aplicaciones docentes", cuerpo4)}
  {bloque("05", "Oferta académica", cuerpo5)}
  {bloque("06", "Perfiles asociados", cuerpo6)}
  {bloque("07", "Modelo de negocio", cuerpo7)}
  {bloque("08", "Riesgos", cuerpo8)}
  {bloque("09", "Secuencia de entrada", cuerpo9)}
  {bloque("10", "Preguntas abiertas", cuerpo10)}
</main>
<footer>
  Documento de trabajo generado desde <code>dato_laboratorio.json</code>. Las cifras marcadas FUENTE salen de
  documentos verificados del Mac citados en cada bloque; las marcadas ESTIMADO son supuestos de dimensionamiento
  y requieren cotización del distribuidor antes de presentarse como precio.
</footer>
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
    print(f"  {len(d['laboratorio']['bancos'])} bancos · {len(d['aplicaciones'])} aplicaciones · "
          f"{len(d['oferta_academica']['productos'])} productos · {len(d['perfiles'])} perfiles")
    print(f"  {len(re.findall(r'<section', html))} secciones · {html.count('<table')} tablas · "
          f"{os.path.getsize(SALIDA)} bytes")


if __name__ == "__main__":
    main()
