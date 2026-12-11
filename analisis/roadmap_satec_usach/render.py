#!/usr/bin/env python3
"""Genera roadmap_satec_usach.html desde dato_roadmap.json.

Documento para conversar con SATEC: cursos, equipos, normas y alumnos.
Todo el dato vive en el JSON; aquí solo se dibuja.
"""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DATO = os.path.join(AQUI, "dato_roadmap.json")
SALIDA = os.path.join(AQUI, "roadmap_satec_usach.html")


def e(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def tabla(cabs, filas, clase=""):
    th = "".join(f"<th>{e(c)}</th>" for c in cabs)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return (f'<div class="tw"><table class="{clase}"><thead><tr>{th}</tr></thead>'
            f"<tbody>{trs}</tbody></table></div>")


def bloque(num, titulo, cuerpo):
    return (f'<section class="bloque"><div class="cab"><span class="num">{num}</span>'
            f'<h2>{e(titulo)}</h2></div>{cuerpo}</section>')


def bloque_caso(c):
    """Bloque de caso real anonimizado: solo existe si el curso lo trae."""
    caso = c.get("caso")
    if not caso:
        return ""
    return (
        '<div class="caso">'
        '<div class="ch2">Caso real anonimizado</div>'
        f'<div class="cq">{e(caso["que_es"])}</div>'
        f'<div class="can">{e(caso["anonimizacion"])}</div>'
        f'<div class="cw">{e(caso["por_que"])}</div>'
        '</div>'
    )


def construir(d):
    p = d["portada"]
    cursos = d["cursos"]

    # --- equipos → cursos (el cruce inverso) ---
    filas_eq = [[
        f'<strong>{e(x["equipo"])}</strong>',
        e(x["para_que"]),
        " ".join(f'<span class="chip">{e(c)}</span>' for c in x["cursos"]),
        e(x["bancos"]),
    ] for x in d["equipos_y_su_curso"]]

    # --- cursos ---
    tarjetas = []
    for c in cursos:
        ley = c["ley"]
        tarjetas.append(f"""
      <article class="curso">
        <div class="ch"><span class="cid">{e(c['id'])}</span><span class="cnom">{e(c['nombre'])}</span>
          <span class="cmeta">{e(c['forma'])} · {e(str(c['cohortes_anio']))}×/año · {e(c['alumnos'])}</span></div>
        <div class="cb">
          <div class="row"><span class="rl">Qué enseña</span><span class="rv">{e(c['que_ensena'])}</span></div>
          <div class="row"><span class="rl">Equipo SATEC</span><span class="rv eq">{e(c['equipo_que_habilita'])}</span></div>
          <div class="row"><span class="rl">Por qué ese y no otro</span><span class="rv">{e(c['por_que_es_este_y_no_otro'])}</span></div>
          <div class="ley">
            <div class="lh"><span class="lnorm">{e(ley['nombre'])}</span>
              {f'<span class="lart">{e(ley["articulo"])}</span>' if ley['articulo'] and ley['articulo'] != '—' else ''}
              <span class="lniv">{e(ley['nivel'])}</span></div>
            <div class="lgancho">{e(ley['gancho'])}</div>
          </div>
          <div class="row"><span class="rl">Quién lo compra</span><span class="rv">{e(c['publico'])}</span></div>
          {bloque_caso(c)}
        </div>
      </article>""")

    # --- cobertura normativa ---
    filas_ley = [[
        f'<strong>{e(l["n"])}</strong>',
        e(l["que_exige"]),
        " ".join(f'<span class="chip">{e(c)}</span>' for c in l["cursos"]),
        f'<span class="verif">{e(l["verificacion"])}</span>',
    ] for l in d["cobertura_normativa"]["leyes"]]

    # --- roadmap año 1 ---
    filas_a1 = [[
        f'<strong>{e(m["mes"])}</strong>',
        e(m["hito"]),
        f'<span class="numal">{m["alumnos"]}</span>',
        e(m["equipo"]),
        f'<span class="est">{e(m["estado"])}</span>',
    ] for m in d["roadmap"]["anio_1"]]
    a2, a3 = d["roadmap"]["anio_2"], d["roadmap"]["anio_3"]

    # --- catálogo extendido ---
    filas_ext = [[f'<strong>{e(x["nombre"])}</strong>', e(x["por_que_no_ahora"])]
                 for x in d["catalogo_extendido"]["cursos"]]

    # --- pide / da ---
    pd = d["lo_que_pide_la_usach_y_lo_que_da"]

    cuerpo1 = f"""
      <div class="tesis">{e(d['tesis']['en_una_frase'])}</div>
      <p>{e(d['tesis']['por_que_este_documento'])}</p>
      <div class="panel reglas">
        <h3>Reglas con las que se armó este roadmap</h3>
        <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in d['reglas_del_roadmap'])}</ul>
      </div>"""

    cuerpo2 = f"""
      <p class="lead">Cada curso existe porque hay un equipo que lo hace posible, y cada equipo entra porque hay un curso que lo necesita. Si un equipo no tiene curso, no entra; si un curso necesita otro instrumento, no está en este roadmap.</p>
      {tabla(["Equipo SATEC", "Para qué sirve", "Cursos que lo usan", "Banco"], filas_eq, "equipos")}"""

    cuerpo3 = f'<div class="cursos">{"".join(tarjetas)}</div>'

    kpis = f"""
      <div class="kpis">
        <div class="kpi"><div class="kl">Cursos</div><div class="kv">{len(cursos)}</div><div class="kp">en el catálogo del año 1</div></div>
        <div class="kpi"><div class="kl">Equipos SATEC</div><div class="kv">{len(d['equipos_y_su_curso'])}</div><div class="kp">cada uno con al menos un curso</div></div>
        <div class="kpi"><div class="kl">Leyes y normas</div><div class="kv">{len(d['cobertura_normativa']['leyes'])}</div><div class="kp">una por curso, como mínimo</div></div>
        <div class="kpi"><div class="kl">Alumnos a 3 años</div><div class="kv">400–480</div><div class="kp">estimado de dimensionamiento</div></div>
      </div>"""

    cuerpo4 = f"""
      <p class="lead">{e(d['cobertura_normativa']['descrito'])}</p>
      {tabla(["Ley o norma", "Qué exige", "Cursos", "Cómo se verificó"], filas_ley, "leyes")}
      <div class="panel noia">
        <h3>Lo que no se usa como gancho</h3>
        <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in d['cobertura_normativa']['lo_que_no_se_usa_como_gancho'])}</ul>
      </div>"""

    cuerpo5 = f"""
      <p class="lead">{e(d['roadmap']['horizonte'])}. {e(d['roadmap']['nota_cohortes'])}</p>
      <h3>Año 1 · mes a mes</h3>
      {tabla(["Mes", "Hito", "Alumnos", "Equipo en uso", "Estado"], filas_a1, "anio1")}
      <div class="dos">
        <div class="panel">
          <h3>Año 2</h3>
          <div class="fila"><span>Catálogo</span><b>{a2['cursos_en_catalogo']} cursos</b></div>
          <div class="fila"><span>Dictados</span><b>{a2['cursos_dictados']} cursos</b></div>
          <div class="fila"><span>Cohortes</span><b>{e(a2['cohortes'])}</b></div>
          <div class="fila"><span>Alumnos</span><b>{e(a2['alumnos'])}</b></div>
          <div class="fila"><span>Nuevo</span><span class="small">{e(a2['nuevo'])}</span></div>
        </div>
        <div class="panel">
          <h3>Año 3</h3>
          <div class="fila"><span>Catálogo</span><b>{a3['cursos_en_catalogo']} cursos</b></div>
          <div class="fila"><span>Dictados</span><b>{a3['cursos_dictados']} cursos</b></div>
          <div class="fila"><span>Cohortes</span><b>{e(a3['cohortes'])}</b></div>
          <div class="fila"><span>Alumnos</span><b>{e(a3['alumnos'])}</b></div>
          <div class="fila"><span>Nuevo</span><span class="small">{e(a3['nuevo'])}</span></div>
        </div>
      </div>
      <div class="panel acum">{e(d['roadmap']['acumulado_3_anios'])}</div>"""

    cuerpo6 = f"""
      <p class="lead">{e(d['catalogo_extendido']['descrito'])}</p>
      {tabla(["Curso", "Por qué todavía no"], filas_ext, "extendido")}"""

    cuerpo7 = f"""
      <p class="lead">{e(pd['descrito'])}</p>
      <div class="dos">
        <div class="panel pide">
          <h3>Lo que se pide</h3>
          <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in pd['pide'])}</ul>
        </div>
        <div class="panel da">
          <h3>Lo que se da</h3>
          <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in pd['da'])}</ul>
        </div>
      </div>
      <div class="panel noacepta">
        <h3>Lo que no se pide ni se acepta en la primera ronda</h3>
        <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in pd['lo_que_no_se_pide_ni_se_acepta_en_la_primera_ronda'])}</ul>
      </div>"""

    cuerpo8 = f"""
      <div class="panel adv">
        <ul class="bullets">{''.join(f'<li>{e(x)}</li>' for x in d['advertencias'])}</ul>
      </div>"""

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
  header {{ padding:40px 40px 28px; border-bottom:1px solid var(--linea);
    background:linear-gradient(160deg,#171c23,#0f1216); }}
  header h1 {{ margin:0 0 8px; font-size:30px; font-weight:600; letter-spacing:-.5px; }}
  header .st {{ color:var(--tenue); font-size:15px; max-width:860px; }}
  header .ver {{ margin-top:12px; font-size:12px; color:var(--tenue); letter-spacing:.4px; }}
  .aviso {{ margin-top:16px; padding:10px 14px; border-radius:8px; font-size:12.5px;
    background:rgba(232,180,74,.09); border-left:3px solid var(--ambar); color:#d9c48d; max-width:940px; }}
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
  p {{ margin:0 0 12px; max-width:940px; }}
  .lead {{ font-size:15.5px; color:#cfdbe8; }}
  h3 {{ font-size:13px; text-transform:uppercase; letter-spacing:.7px;
    color:var(--acento); margin:20px 0 10px; font-weight:600; }}
  .tesis {{ background:var(--panel2); border-left:3px solid var(--acento); border-radius:0 10px 10px 0;
    padding:16px 20px; font-size:16px; line-height:1.55; margin-bottom:14px; }}
  ul.bullets {{ margin:8px 0; padding-left:20px; max-width:960px; }}
  ul.bullets li {{ margin-bottom:7px; }}
  .tw {{ overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; padding:9px 11px; font-size:11px; text-transform:uppercase;
    letter-spacing:.5px; color:var(--tenue); border-bottom:1px solid var(--linea); font-weight:600; }}
  td {{ padding:12px 11px; border-bottom:1px solid rgba(42,51,63,.6); vertical-align:top; }}
  .chip {{ display:inline-block; font-family:'SF Mono',Menlo,monospace; font-size:11px;
    color:var(--acento); background:rgba(74,168,224,.12); padding:1px 6px; border-radius:4px; margin:1px 3px 1px 0; }}
  .verif {{ font-size:11.5px; color:var(--tenue); }}
  .panel {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; padding:16px 18px; margin-top:14px; }}
  .reglas {{ margin-top:16px; }}
  .reglas h3, .noia h3, .noacepta h3, .adv h3 {{ margin-top:0; }}
  .cursos {{ display:grid; gap:14px; }}
  .curso {{ background:var(--panel); border:1px solid var(--linea); border-radius:10px; overflow:hidden; }}
  .ch {{ display:flex; align-items:center; gap:10px; padding:13px 18px; background:var(--panel2); flex-wrap:wrap; }}
  .cid {{ font-family:'SF Mono',Menlo,monospace; font-size:11.5px; color:var(--acento);
    background:rgba(74,168,224,.14); padding:2px 7px; border-radius:4px; }}
  .cnom {{ font-weight:600; font-size:14.5px; flex:1; min-width:200px; }}
  .cmeta {{ font-size:11.5px; color:var(--tenue); }}
  .cb {{ padding:14px 18px 8px; }}
  .row {{ display:grid; grid-template-columns:150px 1fr; gap:12px; margin-bottom:10px; }}
  .rl {{ font-size:11px; text-transform:uppercase; letter-spacing:.5px; color:var(--tenue); padding-top:3px; }}
  .rv {{ font-size:13.5px; }}
  .rv.eq {{ color:var(--verde); }}
  .ley {{ background:rgba(139,124,232,.08); border-left:3px solid var(--violeta);
    border-radius:0 8px 8px 0; padding:11px 14px; margin:12px 0 14px; }}
  .lh {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px; }}
  .lnorm {{ font-weight:600; font-size:13px; color:#b9aeee; }}
  .lart {{ font-family:'SF Mono',Menlo,monospace; font-size:11px; color:var(--violeta);
    background:rgba(139,124,232,.16); padding:1px 6px; border-radius:4px; }}
  .lniv {{ font-size:10.5px; color:var(--tenue); margin-left:auto; }}
  .lgancho {{ font-size:13px; color:#d5dceb; }}
  .dos {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  .fila {{ display:flex; justify-content:space-between; gap:14px; padding:7px 0;
    border-bottom:1px solid rgba(42,51,63,.5); font-size:13px; }}
  .fila span:first-child {{ color:var(--tenue); font-size:12px; text-transform:uppercase; letter-spacing:.4px; }}
  .small {{ font-size:12.5px; color:#c4d0dc; text-align:right; }}
  .acum {{ margin-top:14px; border-left:3px solid var(--verde); font-size:14.5px; }}
  .noia {{ border-left:3px solid var(--ambar); }}
  .noia h3 {{ color:var(--ambar); }}
  .pide {{ border-left:3px solid var(--acento); }}
  .da {{ border-left:3px solid var(--verde); }}
  .noacepta {{ border-left:3px solid var(--rojo); }}
  .noacepta h3 {{ color:var(--rojo); }}
  .adv {{ border-left:3px solid var(--rojo); }}
  .adv li {{ color:#e8c4bf; }}
  .numal {{ font-family:'SF Mono',Menlo,monospace; color:var(--verde); }}
  .est {{ font-size:11.5px; color:var(--ambar); }}
  .caso {{ background:rgba(56,201,138,.07); border-left:3px solid var(--verde);
    border-radius:0 8px 8px 0; padding:11px 14px; margin:12px 0 14px; }}
  .ch2 {{ font-weight:600; font-size:12.5px; color:var(--verde); text-transform:uppercase;
    letter-spacing:.6px; margin-bottom:6px; }}
  .cq {{ font-size:13.5px; margin-bottom:6px; }}
  .can {{ font-size:12px; color:var(--tenue); margin-bottom:6px; }}
  .cw {{ font-size:12.5px; color:#c8d6e2; font-style:italic; }}
  footer {{ border-top:1px solid var(--linea); padding:22px 40px 50px; color:var(--tenue); font-size:12px; }}
  @media (max-width:880px) {{ .kpis,.dos {{ grid-template-columns:1fr; }} .row {{ grid-template-columns:1fr; gap:3px; }} main {{ padding:8px 20px 60px; }} }}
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
  {kpis}
  {bloque("01", "La tesis", cuerpo1)}
  {bloque("02", "Equipos y el curso que los justifica", cuerpo2)}
  {bloque("03", "Los cursos", cuerpo3)}
  {bloque("04", "Cobertura normativa", cuerpo4)}
  {bloque("05", "El roadmap", cuerpo5)}
  {bloque("06", "Catálogo extendido", cuerpo6)}
  {bloque("07", "Lo que se pide y lo que se da", cuerpo7)}
  {bloque("08", "Advertencias", cuerpo8)}
</main>
<footer>
  Documento generado desde <code>dato_roadmap.json</code>. Cada afirmación normativa indica cómo se verificó:
  texto verificado en el corpus, marco verificado sin texto, o no verificado. Los cursos son del laboratorio de la USACH;
  C-SES SpA representa a SATEC. Las cohortes y alumnos son estimaciones de dimensionamiento, no compromisos.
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
    print(f"  {len(d['cursos'])} cursos · {len(d['equipos_y_su_curso'])} equipos · "
          f"{len(d['cobertura_normativa']['leyes'])} leyes/normas · {len(d['roadmap']['anio_1'])} hitos año 1")
    print(f"  {len(re.findall(r'<section', html))} secciones · {html.count('<table')} tablas · "
          f"{os.path.getsize(SALIDA)} bytes")


if __name__ == "__main__":
    main()
