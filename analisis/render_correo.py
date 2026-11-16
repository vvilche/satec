#!/usr/bin/env python3
"""Render del correo de dudas EDAG a un HTML de lectura.

Lee el .txt (fuente única de verdad) y produce un HTML standalone.
Ningún texto del correo se reescribe aquí: si hay que cambiar el correo,
se cambia el .txt y se vuelve a correr este script.

    ~/.hermes/hermes-agent/venv/bin/python render_correo.py           # v3 (por defecto)
    ~/.hermes/hermes-agent/venv/bin/python render_correo.py v2        # versión anterior
"""
import html as H
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
VERSIONES = {
    "corto": ("correo_dudas_edag_corto.txt", "correo_dudas_edag_corto.html"),
    "anexo": ("anexo_antecedentes_edag.txt", "anexo_antecedentes_edag.html"),
    "v3": ("correo_dudas_edag_v3.txt", "correo_dudas_edag.html"),
    "v2": ("correo_dudas_edag_v2.txt", "correo_dudas_edag_v2.html"),
}
ver = (sys.argv[1] if len(sys.argv) > 1 else "corto").lstrip("-")
if ver not in VERSIONES:
    sys.exit(f"versión desconocida: {ver}. Usar: {' | '.join(VERSIONES)}")
TXT, OUT = (os.path.join(AQUI, f) for f in VERSIONES[ver])

e = lambda s: H.escape(s)


def render_bloque(lineas):
    """Convierte las líneas de un bloque en HTML: párrafos, listas, tarjetas."""
    salida = []
    lista = []

    def cerrar_lista():
        if lista:
            salida.append("<ul>" + "".join(f"<li>{x}</li>" for x in lista) + "</ul>")
            lista.clear()

    for l in lineas:
        s = l.strip()
        if not s:
            cerrar_lista()
            continue
        if s.startswith("- "):
            lista.append(e(s[2:]))
            continue
        cerrar_lista()
        salida.append(f"<p>{e(s)}</p>")
    cerrar_lista()
    return "\n".join(salida)


def leer_correo():
    with open(TXT, encoding="utf-8") as f:
        texto = f.read()
    lineas = texto.split("\n")
    # el asunto es opcional: el anexo y otros documentos no lo llevan
    asunto = lineas[0].replace("Asunto: ", "").strip() if lineas[0].startswith("Asunto:") else ""
    resto = lineas[1:] if asunto else lineas
    # cabecera: el saludo va antes del primer bloque y debe llegar al HTML
    cortes = [i for i, l in enumerate(resto) if re.match(r"^===== .+ =====", l)]
    if not cortes:
        sys.exit(f"sin bloques '===== ... =====' en {os.path.basename(TXT)}")
    ini = cortes[0]
    cabecera = [l for l in resto[:ini] if l.strip()]
    # el cierre (despedida + firma) vive en el último bloque numerado, si lo hay
    nums = [int(n) for n in re.findall(r"^===== (\d+)\. ", "\n".join(resto), re.M)]
    ultimo = str(max(nums)) if nums else ""
    # bloques
    bloques = []
    i = ini
    while i < len(resto):
        # encabezado: '===== N. TÍTULO =====' en un correo, '===== A. TÍTULO =====' en un anexo
        m = re.match(r"^===== ([A-Z0-9]+)[\.\)] (.+?) =====$", resto[i])
        if not m:
            i += 1
            continue
        num, titulo = m.group(1), m.group(2)
        j = i + 1
        cuerpo, tarjetas = [], []
        while j < len(resto) and not re.match(r"^===== [A-Z0-9]+[\.\)] .+ =====", resto[j]):
            # [tarjeta] literal|título|descripción  → decoración declarada en la fuente
            if resto[j].strip().startswith("[tarjeta]"):
                tarjetas.append(resto[j].strip()[9:].strip())
            else:
                cuerpo.append(resto[j])
            j += 1
        # la línea de despedida y la firma se separan: tampoco se pierden
        firma = []
        if num == ultimo:
            corte = next((k for k, l in enumerate(cuerpo)
                          if l.strip().startswith("Saludos cordiales")), None)
            if corte is not None:
                firma = [l for l in cuerpo[corte:] if l.strip()]
                cuerpo = cuerpo[:corte]
        bloques.append({"num": num, "titulo": titulo, "cuerpo": cuerpo,
                        "firma": firma, "tarjetas": tarjetas})
        i = j
    return asunto, cabecera, bloques, [l for l in bloques[-1]["firma"]]


def main():
    asunto, cabecera, bloques, firma = leer_correo()

    # el saludo va en su propia línea; el resto de la cabecera es contexto
    saludo = cabecera[-1] if cabecera else ""
    # todo lo que va entre el asunto y el primer bloque debe llegar al HTML
    intro = cabecera[:-1]

    secciones = []
    for b in bloques:
        cuerpo = render_bloque(b["cuerpo"])
        if b.get("tarjetas"):
            # la decoración se declara en el .txt con el marcador [tarjetas]:
            # el render no inventa contenido que no esté en la fuente
            filas = [f.split("|", 2) for f in b["tarjetas"]]
            cuerpo += '<div class="tarjetas">' + "".join(
                f'<div class="tarjeta"><div class="literal">{e(n)}</div>'
                f'<div class="txt"><strong>{e(t)}</strong><span>{e(d)}</span></div></div>'
                for n, t, d in filas) + "</div>"
        secciones.append(f"""
    <section class="bloque">
      <div class="cabecera-bloque">
        <span class="num">{e(b['num'])}</span>
        <h3>{e(b['titulo'])}</h3>
      </div>
      {cuerpo}
    </section>""")

    firma_html = ""
    if firma:
        firma_html = "<div class='firma'>" + "<br>".join(e(l) for l in firma) + "</div>"

    html = f"""<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Correo EDAG — dudas del proceso</title>
<style>
  :root {{
    --tinta: #1b2430; --suave: #5b6878; --linea: #dfe4ea;
    --papel: #ffffff; --fondo: #f2f4f7; --acento: #1f5c9e; --alerta: #b03a2e;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 40px 20px; background: var(--fondo); color: var(--tinta);
    font: 16px/1.65 -apple-system, "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
  }}
  .hoja {{
    max-width: 780px; margin: 0 auto; background: var(--papel);
    border: 1px solid var(--linea); border-radius: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,.06);
  }}
  .barra {{
    padding: 18px 40px; border-bottom: 1px solid var(--linea);
    background: #fafbfc; border-radius: 10px 10px 0 0;
  }}
  .barra .rotulo {{
    font-size: 11px; letter-spacing: .09em; text-transform: uppercase;
    color: var(--suave); margin-bottom: 4px;
  }}
  .barra .asunto {{ font-weight: 600; font-size: 17px; line-height: 1.4; }}
  .cuerpo-mail {{ padding: 34px 40px 40px; }}
  .contexto {{ color: var(--suave); font-size: 15px; }}
  .contexto p {{ margin: 0 0 14px; }}
  .saludo {{ margin: 22px 0 26px; font-size: 16px; }}
  .bloque {{
    margin: 0 0 30px; padding: 0 0 0 0;
    border-top: 2px solid var(--linea); padding-top: 22px;
  }}
  .cabecera-bloque {{ display: flex; align-items: baseline; gap: 12px; margin-bottom: 12px; }}
  .num {{
    flex: none; width: 26px; height: 26px; border-radius: 50%;
    background: var(--acento); color: #fff; font-size: 14px; font-weight: 600;
    display: inline-flex; align-items: center; justify-content: center;
    transform: translateY(2px);
  }}
  h3 {{
    margin: 0; font-size: 15px; letter-spacing: .05em; text-transform: uppercase;
    color: var(--acento); font-weight: 650;
  }}
  p {{ margin: 0 0 14px; }}
  ul {{ margin: 0 0 16px; padding-left: 22px; }}
  li {{ margin-bottom: 6px; }}
  .firma {{
    margin-top: 30px; padding-top: 18px; border-top: 1px solid var(--linea);
    font-size: 15px; line-height: 1.5; color: var(--tinta);
  }}
  .tarjetas {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 10px;
    margin: 18px 0 20px;
  }}
  .tarjeta {{
    display: flex; gap: 12px; padding: 12px 14px;
    background: #f7f9fb; border: 1px solid var(--linea); border-radius: 8px;
  }}
  .tarjeta .literal {{
    flex: none; width: 24px; height: 24px; border-radius: 6px;
    background: var(--tinta); color: #fff; font-size: 13px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
    text-transform: uppercase;
  }}
  .tarjeta .txt {{ display: flex; flex-direction: column; gap: 3px; }}
  .tarjeta strong {{ font-size: 14px; font-weight: 620; }}
  .tarjeta span {{ font-size: 13px; line-height: 1.45; color: var(--suave); }}
  @media (max-width: 620px) {{ .tarjetas {{ grid-template-columns: 1fr; }} }}
  .nota {{
    margin: 26px 0 0; padding: 12px 16px; background: #fdf6f4;
    border-left: 3px solid var(--alerta); border-radius: 4px;
    font-size: 14px; color: #7b3a31;
  }}
  @media print {{
    body {{ background: #fff; padding: 0; }}
    .hoja {{ box-shadow: none; border: none; }}
  }}
</style>
</head>
<body>
<div class="hoja">
  <div class="barra">
    <div class="rotulo">Correo para enviar · versión de lectura</div>
    <div class="asunto">{e(asunto)}</div>
  </div>
  <div class="cuerpo-mail">
    {''.join(f"<p class='contexto'>{e(l)}</p>" for l in intro)}
    <p class="saludo">{e(saludo)}</p>
    {''.join(secciones)}
    {firma_html}
    <div class="nota">
      Versión de lectura. El texto a enviar es <code>{e(os.path.basename(TXT))}</code>;
      este HTML se genera desde ese archivo y no lo reemplaza.
    </div>
  </div>
</div>
</body>
</html>
"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"escrito: {OUT}")
    print(f"  asunto: {asunto[:70]}")
    print(f"  bloques: {len(bloques)} · firma: {len(firma)} lineas")
    print(f"  {len(html)} bytes")


if __name__ == "__main__":
    main()
