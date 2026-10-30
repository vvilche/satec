"""Hoja de estilo de la propuesta — lenguaje de los documentos de ingeniería CONECTA.

El diseño sale del design system de las memorias de cálculo del proyecto SE
Automática (``FelipeSaesa/herramienta/equipos_patio/estilo/paleta.py`` y
``ESTETICA.md``): azul marino de títulos y encabezados, celeste de filete y pie,
tablas con filete grueso arriba y abajo, sin líneas verticales, encabezado azul
con texto blanco y filas alternas tenues.

Se reproduce en HTML y no se importa desde ese repo: la propuesta tiene que
seguir armando si el otro proyecto no está en disco.

    hoja_de_estilo() -> str   # el <style> completo, para inyectar en el HTML
"""

# --------------------------------------------------------------------------- #
# Paleta — los mismos hexadecimales del design system (sin la almohadilla)
# --------------------------------------------------------------------------- #
AZUL = "#1F3864"          # azul marino de títulos y encabezados de tabla
AZUL_OSCURO = "#16264A"   # banda de portada
AZUL_TEXTO = "#1F3050"    # cuerpo de texto
CELESTE = "#3FA9BE"       # acento de filetes y del pie
GRIS = "#595959"          # pies de figura y notas
GRIS_LINEA = "#BFBFBF"    # filetes suaves
GRIS_TENUE = "#E9EEF5"    # relleno de filas alternas
GRIS_CLARO = "#F4F7FB"    # cajas de resultado
BLANCO = "#FFFFFF"
VERDE = "#1E7B34"
ROJO = "#B02418"
AMBAR = "#B07000"

#: El papel no es infinito: la columna de texto de una carta es de 21 - 2,5 - 2,5 cm.
ANCHO_HOJA = "16rem"      # 21 cm - márgenes, en rem (1 rem = 16 px ≈ 0,423 cm)


def hoja_de_estilo() -> str:
    """Devuelve el CSS completo de la propuesta, en el lenguaje de las memorias."""
    return f"""
:root {{
  --azul: {AZUL};
  --azul-oscuro: {AZUL_OSCURO};
  --texto: {AZUL_TEXTO};
  --celeste: {CELESTE};
  --gris: {GRIS};
  --linea: {GRIS_LINEA};
  --tenue: {GRIS_TENUE};
  --claro: {GRIS_CLARO};
  --verde: {VERDE};
  --rojo: {ROJO};
  --ambar: {AMBAR};
}}
* {{ box-sizing: border-box; }}

body {{
  margin: 0;
  background: #e8ecf2;
  color: var(--texto);
  font-family: Arial, Helvetica, sans-serif;
  font-size: 10pt;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}

/* La hoja: como una página de la memoria, centrada sobre gris. */
.hoja {{
  width: 21cm;
  min-height: 29.7cm;
  margin: 0 auto;
  background: var(--blanco, #fff);
  padding: 2.6cm 2.5cm 2.2cm;
  box-shadow: 0 2px 18px rgba(22, 38, 74, .14);
}}

/* ---------- Portada: bandas azul oscuro arriba y abajo, título centrado ----- */
.portada {{
  background: #fff;
  padding: 0;
  display: flex;
  flex-direction: column;
  min-height: 29.7cm;
}}
.banda-top {{ height: .9cm; background: var(--azul-oscuro); }}
.banda-filete {{ height: .12cm; background: var(--celeste); }}
.portada-cuerpo {{
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  padding: 2cm 2.5cm;
  gap: .3cm;
}}
.portada .mandante {{ font-size: 12pt; font-weight: 700; color: var(--gris); letter-spacing: .02em; }}
.portada .proyecto {{ font-size: 11pt; color: var(--gris); }}
.portada .tipo {{
  font-size: 26pt; font-weight: 800; color: var(--azul);
  letter-spacing: -.01em; margin: .8cm 0 .2cm;
}}
.portada .titulo {{ font-size: 15pt; font-weight: 700; color: var(--texto); max-width: 15cm; }}
.portada .sub {{ font-size: 12pt; color: var(--gris); margin-top: .3cm; }}
.portada .codigo {{
  margin-top: 1.2cm; font-size: 11pt; font-weight: 700; color: var(--azul);
  border-top: 1px solid var(--linea); border-bottom: 1px solid var(--linea);
  padding: .25cm 1cm;
}}
.portada .meta {{ width: 100%; max-width: 15cm; margin-top: 1.4cm; }}

/* ---------- Encabezado de tres casillas (en pantalla), filete al pie ------- */
.encabezado {{
  display: grid;
  grid-template-columns: 1fr 1.9fr 1fr;
  border: 1px solid var(--linea);
  font-size: 8pt;
  margin-bottom: .7cm;
}}
.encabezado > div {{ padding: 6pt 8pt; border-right: 1px solid var(--linea); }}
.encabezado > div:last-child {{ border-right: none; text-align: center; }}
.encabezado .e-mandante {{ font-weight: 700; color: var(--azul); }}
.encabezado .e-tipo {{ color: var(--gris); text-transform: uppercase; letter-spacing: .04em; font-size: 7.5pt; }}
.encabezado .e-titulo {{ font-weight: 700; color: var(--azul); font-size: 9pt; }}
.encabezado .e-codigo {{ color: var(--gris); }}
.encabezado .e-proyectista {{ font-weight: 700; color: var(--azul); }}

/* ---------- Títulos numerados, con filete de acento ------------------------ */
h1, h2, h3 {{ color: var(--azul); margin: 0; line-height: 1.25; }}
h1 {{
  font-size: 13pt; font-weight: 700;
  border-bottom: 2px solid var(--celeste);
  padding-bottom: 4pt; margin: 1.1cm 0 .35cm;
}}
h2 {{
  font-size: 11.5pt; font-weight: 700;
  border-bottom: 1px solid var(--linea);
  padding-bottom: 3pt; margin: .8cm 0 .25cm;
}}
h3 {{ font-size: 10.5pt; font-weight: 700; margin: .55cm 0 .15cm; }}
h1:first-child, h2:first-child {{ margin-top: 0; }}
h1 .num, h2 .num, h3 .num {{ color: var(--azul); margin-right: .35em; }}
h1 .glosa, h2 .glosa {{ color: var(--gris); font-weight: 400; font-size: 9.5pt; }}

p {{ margin: 0 0 .22cm; text-align: justify; }}
.lead {{ color: var(--gris); font-size: 9.5pt; margin-bottom: .3cm; }}

/* ---------- Tablas: filete grueso arriba y abajo, sin verticales ----------- */
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 8.5pt;
  margin: .25cm 0 .35cm;
  border-top: 2px solid var(--azul);
  border-bottom: 2px solid var(--azul);
}}
th {{
  background: var(--azul); color: #fff; font-weight: 700;
  text-align: left; padding: 5pt 6pt; font-size: 8.5pt;
  letter-spacing: .02em;
}}
td {{ padding: 5pt 6pt; border-bottom: 1px solid #d6dbe3; vertical-align: top; }}
tbody tr:nth-child(even) td {{ background: var(--tenue); }}
tbody tr:last-child td {{ border-bottom: none; }}
.num, .mono {{ font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }}
td.num {{ font-family: Arial, Helvetica, sans-serif; }}
.tot td {{ background: #dde5f0 !important; font-weight: 700; color: var(--azul); border-top: 1px solid var(--azul); }}
td.bloque, th.bloque {{ text-align: center; }}
.pie-tabla {{ font-size: 8pt; color: var(--gris); font-style: italic; margin: -.2cm 0 .5cm; }}

/* ---------- Cajas: resultado, nota, pregunta ------------------------------- */
.caja {{
  background: var(--claro);
  border-left: 3px solid var(--celeste);
  padding: .3cm .4cm;
  margin: .3cm 0;
  font-size: 9.5pt;
}}
.caja b {{ color: var(--azul); }}
.note {{ background: #fdf6e8; border-left: 3px solid var(--ambar); padding: .3cm .4cm; margin: .3cm 0; font-size: 9.5pt; }}
.note b {{ color: var(--ambar); }}

/* ---------- Fichas: pregunta, gap, evidencia ------------------------------ */
.q {{
  border: 1px solid var(--linea);
  border-left: 3px solid var(--linea);
  padding: .3cm .4cm;
  margin-bottom: .28cm;
  background: #fff;
  page-break-inside: avoid;
}}
.q.bloq {{ border-left: 3px solid var(--rojo); }}
.q .qh {{ display: grid; grid-template-columns: 2.2em 1fr; gap: .4em; align-items: baseline; }}
.q .qn {{ font-weight: 700; color: var(--azul); }}
.q .qt {{ font-weight: 700; color: var(--texto); }}
.q .qb {{ display: grid; grid-template-columns: 1fr 1fr; gap: .5cm; margin-top: .18cm; padding-left: 2.6em; }}
.q .lbl {{ font-size: 7.5pt; text-transform: uppercase; letter-spacing: .06em; color: var(--gris); font-weight: 700; }}
.q .txt {{ font-size: 9pt; }}
.q .riesgo .txt {{ color: var(--ambar); }}
.q .src {{ font-size: 8pt; color: var(--gris); font-style: italic; margin-top: 2pt; }}

.tag {{
  display: inline-block; font-size: 7.5pt; font-weight: 700;
  text-transform: uppercase; letter-spacing: .05em;
  padding: 1pt 6pt; border-radius: 2px; margin-right: 3pt;
}}
.t-bloq {{ background: #f7e3e0; color: var(--rojo); border: 1px solid #e3b8b2; }}
.t-gap {{ background: var(--claro); color: var(--azul); border: 1px solid #c9d6e8; }}
.t-si {{ background: #e5f2e9; color: var(--verde); border: 1px solid #b7d8c3; }}
.t-no {{ background: #f1f3f7; color: var(--gris); border: 1px solid var(--linea); }}

/* ---------- Sello de no apto / pie de página ------------------------------ */
.pie-pagina {{
  border-top: 1px solid var(--celeste);
  margin-top: .7cm; padding-top: 4pt;
  font-size: 8pt; color: var(--gris);
  display: grid; grid-template-columns: 1fr auto 1fr;
}}
.pie-pagina .der {{ text-align: right; }}

/* ---------- Impresión: hoja limpia, sin el gris de fondo ------------------- */
@media print {{
  @page {{ size: A4; margin: 0; }}
  body {{ background: #fff; }}
  .hoja {{ box-shadow: none; margin: 0; page-break-after: always; }}
}}
"""


if __name__ == "__main__":
    print(hoja_de_estilo())
