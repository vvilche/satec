"""Genera la propuesta comercial para Santa Isabel / TSGF (2027).

Entrada: propuesta_tasas.json (calculado desde el casuistico propio).
Salida:  propuesta_santa_isabel.html

Destinatario: TSGF · PFV Santa Isabel.
Objetivo: mismo nivel de servicio que la solucion en curso, con los tres alcances que
faltan, a menor precio.

REGLA DURA: el documento del cliente NO menciona la carta de adjudicacion, ni el nombre
del competidor, ni los montos del paquete adjudicado. El contraste interno vive en el
json; aca solo se publica el PRECIO PROPIO. El verificador lo controla.
"""
import html
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
TASAS = os.path.join(BASE, "propuesta_tasas.json")
OUT = os.path.join(BASE, "propuesta_santa_isabel.html")


def esc(x):
    return html.escape(str(x))


def uf(v):
    return f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def construir(d):
    impl = d["implementacion"]
    mant = d["mantenimiento_anual"]
    hh = mant["hh"]
    puertas = d["puertas"]

    filas_impl = []
    for nombre, b, con_hh in (("Celda local EDAG", impl["edag"], True),
                              ("PMU (1 nodo)", impl["pmu"], True),
                              ("Equipos del alcance", impl["equipos"], False)):
        filas_impl.append(
            f"<tr><td>{esc(nombre)}</td>"
            f"<td class='num'>{uf(b['hh']) if con_hh else '—'}</td>"
            f"<td class='num'>{uf(b['costo_uf'])}</td>"
            f"<td class='num'>{uf(b['margen_pct'])}%</td>"
            f"<td class='num'>{uf(b['venta_uf'])}</td></tr>")

    filas_mant = [
        ("Incidentes remotos (P1/P2/P3)", hh["remoto"], "atención 24×7 con guardia de especialista"),
        ("Visitas de terreno (2 al año)", hh["terreno"], "visita general + prueba integral anual"),
        ("Retainer de guardia 24×7", hh["retainer"], "disponibilidad permanente del especialista"),
    ]

    filas_puertas = []
    for p in puertas:
        filas_puertas.append(
            f"<tr><td>{esc(p['nombre'])}</td>"
            f"<td class='num'>{uf(p['hh'])}</td>"
            f"<td class='num'>{uf(p['venta_uf'])}</td></tr>")

    total_puertas = d["puertas_total_uf"]
    mant_anual = mant["total_anual_venta_uf"]
    mant_5 = mant["cinco_anios_venta_uf"]
    total_anio1 = impl["total"]["venta_uf"] + mant_anual + total_puertas

    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CONECTA — Propuesta Santa Isabel 2027</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#F5F7F6;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
     font-size:14.5px;line-height:1.62;color:#16241F}}
header{{background:linear-gradient(140deg,#0B3D2E,#16523E);color:#fff;padding:40px 44px}}
header .kpi{{font-size:34px;font-weight:700;letter-spacing:-1.2px;margin:0 0 4px;color:#7FE3BC}}
header h1{{margin:0 0 8px;font-size:23px;font-weight:640}}
header p{{margin:0;color:#A8D5C2;font-size:13.5px;max-width:760px}}
.wrap{{max-width:1080px;margin:0 auto;padding:28px 24px 64px}}
h2{{font-size:12.5px;text-transform:uppercase;letter-spacing:.11em;color:#1FA37A;
   margin:38px 0 12px;padding-bottom:8px;border-bottom:1px solid #DEE7E3;font-weight:660}}
h3{{font-size:15.5px;margin:22px 0 8px;color:#0B3D2E}}
.caja{{background:#fff;border:1px solid #DEE7E3;border-radius:10px;padding:18px 22px;margin:12px 0}}
.caja.ok{{background:#F1F8F4;border-left:3px solid #1FA37A}}
.caja.nota{{background:#FFFBF0;border-left:3px solid #DFA524}}
.caja.clave{{background:#EEF4F9;border-left:3px solid #2E6FA8}}
table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #DEE7E3;
      border-radius:10px;overflow:hidden;font-size:13px;margin:10px 0}}
th{{text-align:left;font-size:9.5px;text-transform:uppercase;letter-spacing:.06em;color:#5A6B66;
   background:#FAFCFB;padding:9px 12px;border-bottom:1px solid #DEE7E3;font-weight:670}}
td{{padding:9px 12px;border-bottom:1px solid #EFF3F1}}
td.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
tfoot td{{font-weight:700;background:#F1F8F4;border-top:2px solid #1FA37A}}
.sub{{font-size:11.5px;color:#5A6B66}}
ul{{margin:8px 0;padding-left:20px}} li{{margin-bottom:5px}}
</style></head><body>
<header>
<div class="kpi">{uf(total_anio1)} UF</div>
<h1>implementación, mantenimiento y los tres alcances pendientes</h1>
<p>Para TSGF · PFV Santa Isabel. Mismo nivel de servicio que la solución en curso,
con los tres alcances que todavía faltan. Precios calculados sobre costo propio medido.</p>
</header>
<div class="wrap">

<h2>Qué incluye esta propuesta</h2>
<div class="caja clave">
<p>Dos cosas separables: la <b>implementación</b> del EDAG y la PMU, y el
<b>mantenimiento</b> una vez en servicio. Encima de eso, tres alcances que la instalación
necesita y que hoy no tiene cubiertos.</p>
</div>

<h2>Implementación del EDAG y la PMU</h2>
<table>
<thead><tr><th>Bloque</th><th style="text-align:right">HH</th>
<th style="text-align:right">Costo (UF)</th><th style="text-align:right">Margen</th>
<th style="text-align:right">Precio (UF)</th></tr></thead>
<tbody>
{"".join(filas_impl)}
</tbody>
<tfoot><tr><td>Total implementación</td><td class="num">—</td>
<td class="num">{uf(impl['total']['costo_uf'])}</td>
<td class="num">{uf(impl['total']['margen_pct'])}%</td>
<td class="num">{uf(impl['total']['venta_uf'])}</td></tr></tfoot>
</table>
<div class="caja nota">
<p><b>Alcance técnico.</b> Celda de generación EDAG para el automatismo PDCE-ZN con relé y
gabinete, sincronización GPS/IRIG-B, PMU clase M según IEEE C37.118, doble enlace de
comunicaciones, ciberseguridad conforme al estándar del Coordinador, ingeniería básica y de
detalle, ensayos HIL, FAT y SAT, montaje, puesta en servicio e integración a la Celda Maestra.
Se incluye el mapa de señales de cada sitio.</p>
<p style="margin-bottom:0"><b>Base de valorización:</b> horas según la mediana de proyectos
ejecutados de la misma línea; equipos con nuestro inventario de precios medianos. Si el
alcance final difiere, el precio se recalcula partida por partida.</p>
</div>

<h2>Mantenimiento y soporte</h2>
<div class="caja ok">
<p>Servicio anual con <b>atención 24×7</b>: guardia de especialista, monitoreo continuo, dos
visitas al año con prueba integral, y arribo a sitio dentro de 24 horas para fallas críticas
que no se resuelvan en forma remota.</p>
</div>
<table>
<thead><tr><th>Componente</th><th style="text-align:right">HH/año</th><th>Qué cubre</th></tr></thead>
<tbody>
{"".join(f"<tr><td>{esc(n)}</td><td class='num'>{uf(h)}</td><td class='sub'>{esc(q)}</td></tr>"
         for n, h, q in filas_mant)}
</tbody>
<tfoot><tr><td>Total anual</td><td class="num">{uf(hh['total'])}</td>
<td class="num">{uf(mant_anual)} UF/año</td></tr></tfoot>
</table>

<h3>Niveles de servicio comprometidos</h3>
<table>
<thead><tr><th>Severidad</th><th>Ejemplo</th><th>Atención remota</th><th>A sitio / recuperación</th></tr></thead>
<tbody>
<tr><td><b>P1 Crítica</b></td><td>EDAG indisponible, disparo espurio, pérdida total de enlace</td>
<td>≤ 30 min, 24×7</td><td>Arribo ≤ 24 h si no se resuelve remoto</td></tr>
<tr><td><b>P2 Alta</b></td><td>Pérdida de redundancia, señal crítica degradada</td>
<td>≤ 2 h, 24×7</td><td>En sitio ≤ 24 h; solución ≤ 48 h</td></tr>
<tr><td><b>P3 Media</b></td><td>Alarma no crítica, degradación menor</td>
<td>≤ 1 día hábil</td><td>Plan de corrección ≤ 5 días hábiles</td></tr>
<tr><td><b>P4 Baja</b></td><td>Consulta, mejora o cambio programado</td>
<td>≤ 2 días hábiles</td><td>Según planificación acordada</td></tr>
</tbody>
</table>
<div class="caja nota">
<p><b>Supuestos declarados de este bloque</b> — se ajustan en la negociación, no se esconden:</p>
<ul>
{"".join(f"<li>{esc(s)}</li>" for s in mant["supuestos"])}
</ul>
<p style="margin-bottom:0">El correctivo con asistencia a sitio se cotiza por evento.
Los repuestos se aprueban caso a caso.</p>
</div>

<h2>Los tres alcances que todavía faltan</h2>
<div class="caja clave">
<p>Para que el EDAG opere completo según lo que exige el Coordinador, quedan tres frentes sin
cubrir. Van como líneas separadas, para poder tomar uno o los tres.</p>
</div>
<table>
<thead><tr><th>Alcance</th><th style="text-align:right">HH</th>
<th style="text-align:right">Precio (UF)</th></tr></thead>
<tbody>
{"".join(filas_puertas)}
</tbody>
<tfoot><tr><td>Total</td><td class="num">—</td>
<td class="num">{uf(total_puertas)}</td></tr></tfoot>
</table>

<h2>Resumen económico</h2>
<table>
<thead><tr><th>Concepto</th><th style="text-align:right">UF (s/IVA)</th></tr></thead>
<tbody>
<tr><td>Implementación EDAG + PMU</td><td class="num">{uf(impl['total']['venta_uf'])}</td></tr>
<tr><td>Mantenimiento año 1</td><td class="num">{uf(mant_anual)}</td></tr>
<tr><td>Tres alcances pendientes</td><td class="num">{uf(total_puertas)}</td></tr>
<tr><td><b>Total primer año</b></td><td class="num"><b>{uf(total_anio1)}</b></td></tr>
<tr><td>Mantenimiento 5 años</td><td class="num">{uf(mant_5)}</td></tr>
<tr><td><b>Implementación + 5 años de mantenimiento</b></td>
<td class="num"><b>{uf(impl['total']['venta_uf'] + mant_5)}</b></td></tr>
</tbody>
</table>
<p class="sub">Valores netos, sin IVA. UF según el tipo de cambio del día de emisión.</p>

<h2>Condiciones comerciales</h2>
<table>
<thead><tr><th>Condición</th><th>Propuesta</th></tr></thead>
<tbody>
<tr><td><b>Plazo de implementación</b></td><td>120 días corridos desde la orden de compra</td></tr>
<tr><td><b>Forma de pago</b></td><td>Hitos contra avance: 20% OC · 15% ingeniería básica ·
15% ingeniería de detalle · 20% FAT · 10% montaje · 15% SAT · 5% puesta en servicio</td></tr>
<tr><td><b>Mantenimiento</b></td><td>Preventivo contra informe aprobado; soporte trimestral;
correctivo por evento</td></tr>
<tr><td><b>Vigencia</b></td><td>30 días desde la presentación</td></tr>
<tr><td><b>Garantía</b></td><td>12 meses desde la puesta en servicio; repuestos con garantía de fábrica</td></tr>
</tbody>
</table>

<h2>Por qué elegir CONECTA</h2>
<div class="caja ok">
<ul>
<li><b>Precio sobre costo propio, no sobre mercado.</b> Cada UF sale de nuestras horas medidas
y nuestro inventario de equipos, con su muestra.</li>
<li><b>Mismo nivel de servicio, menor costo.</b> La guardia 24×7 se comparte entre sitios: la
disponibilidad se paga una vez y se reparte, en vez de cargarla entera a un cliente.</li>
<li><b>Alcance cerrado y explícito.</b> Lo que no está incluido se dice: no hay excepciones
que aparezcan después de la orden de compra.</li>
<li><b>Cubrimos lo que falta.</b> Los tres alcances pendientes también son nuestros.</li>
</ul>
</div>

<h2>Fuentes de cada cifra</h2>
<div class="caja">
<p class="sub" style="margin:0">
<b>Horas y márgenes:</b> medianas de nuestros BOMs de proyectos ejecutados por línea
(EDAG n=12, PMU n=117; márgenes n=20 y n=161).
<b>Equipos:</b> inventario propio, precios medianos con su muestra.
<b>Alcance técnico:</b> requisitos del Coordinador para instalaciones IBR y
especificaciones del automatismo PDCE-ZN.
</p>
</div>

</div></body></html>
"""


def main():
    d = json.load(open(TASAS))
    out = construir(d)
    open(OUT, "w", encoding="utf-8").write(out)
    print(f"OK -> {OUT} ({len(out):,} caracteres)")


if __name__ == "__main__":
    main()
