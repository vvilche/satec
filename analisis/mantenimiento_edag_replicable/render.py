#!/usr/bin/env python3
"""Genera servicio_mantenimiento.html desde dato_mantenimiento.json. No calcula: solo pagina."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "dato_mantenimiento.json")))


def num(x, n=1):
    s = f"{x:,.{n}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


CSS = """
:root{--bg:#0e1116;--panel:#151a21;--line:#232b36;--txt:#d7dee7;--dim:#8b97a6;
--accent:#4da3ff;--ok:#39a06a;--warn:#c8871a;--bad:#c0392b;--mono:ui-monospace,Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:1150px;margin:0 auto;padding:40px 28px 80px}
h1{font-size:25px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
h2{font-size:16px;margin:44px 0 14px;font-weight:600;letter-spacing:.03em;text-transform:uppercase;
color:var(--dim);border-bottom:1px solid var(--line);padding-bottom:8px}
.sub{color:var(--dim);font-size:13.5px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-bottom:14px}
.grid{display:grid;gap:14px}.g3{grid-template-columns:repeat(3,1fr)}
.kpi .v{font-size:27px;font-weight:650;font-family:var(--mono);letter-spacing:-.02em}
.kpi .l{font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em;margin-bottom:6px}
.kpi .n{font-size:12.5px;color:#7d8896;margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;font-weight:600;color:var(--dim);font-size:11.5px;text-transform:uppercase;
letter-spacing:.05em;border-bottom:1px solid var(--line);padding:9px 10px}
td{padding:9px 10px;border-bottom:1px solid #1b222b;vertical-align:top}
td.n{text-align:right;font-family:var(--mono);white-space:nowrap}
tr:hover td{background:#181e26}
.tot td{border-top:2px solid var(--line);border-bottom:none;font-weight:650}
.tag{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.07em;padding:2px 6px;border-radius:4px;color:#fff}
.src{color:#5c6674;font-size:11.5px;font-family:var(--mono)}
ul{margin:8px 0 0;padding-left:20px}li{margin:5px 0}
.hi{color:var(--accent)}.bad{color:var(--bad)}.ok{color:var(--ok)}.warn{color:var(--warn)}
.pill{font-family:var(--mono);font-size:12px;background:#1d2531;border:1px solid var(--line);
padding:2px 8px;border-radius:20px;color:#a9b6c5}
.foot{margin-top:52px;padding-top:14px;border-top:1px solid var(--line);font-size:12px;color:#5c6674}
.rot{font-size:11.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em;margin:14px 0 6px}
.txt{margin-top:12px;font-size:13.5px;color:#bfc9d4}
td.d{font-size:12.5px;color:#bfc9d4}
"""

P = []
A = P.append
A("<!doctype html><html lang='es'><head><meta charset='utf-8'>")
A("<title>Servicio de mantenimiento EDAG/PDCE — estructura replicable</title>")
A(f"<style>{CSS}</style></head><body><div class='wrap'>")

A("<h1>Servicio de mantenimiento EDAG/PDCE</h1>")
A("<div class='sub'>Estructura replicable, construida con costo propio. "
  "El precio no se toma de ningún competidor: sale de HH propias × UF/h de la línea EDAG, "
  "con el margen mediano del casuístico.</div>")

# KPIs
A("<h2>El número</h2><div class='grid g3'>")
A(f"<div class='card kpi'><div class='l'>Costo propio anual</div><div class='v'>{num(D['total_anio_costo_uf'])}</div>"
  f"<div class='n'>UF · {num(sum(i['hh'] for i in D['items']))} HH</div></div>")
A(f"<div class='card kpi'><div class='l'>Precio anual</div><div class='v'>{num(D['total_anio_venta_uf'])}</div>"
  f"<div class='n'>UF · margen {num(D['margen_pct'])} % · {num(D['mes_por_sitio_uf'],2)} UF/mes por sitio</div></div>")
A(f"<div class='card kpi'><div class='l'>Cinco años</div><div class='v'>{num(D['cinco_anios_venta_uf'])}</div>"
  f"<div class='n'>UF · contraste: 1.270 UF/año del paquete del competidor</div></div>")
A("</div>")

# Estructura de 5 items
A("<h2>La estructura del servicio: cinco ítems, ninguno sin precio</h2>")
A("<div class='card'><table><tr><th>Ítem</th><th>Alcance</th><th>HH/año</th>"
  "<th>Costo UF</th><th>Venta UF</th><th>Base</th></tr>")
for i in D["items"]:
    base = i["base"]
    cls = "warn" if base == "SUPUESTO" else ""
    A(f"<tr><td><b>{i['item']}</b></td><td style='color:#bfc9d4;font-size:12.8px'>{i['alcance']}</td>"
      f"<td class='n'>{num(i['hh'])}</td><td class='n'>{num(i['costo_uf'])}</td>"
      f"<td class='n'>{num(i['venta_uf'])}</td><td><span class='src {cls}'>{base}</span></td></tr>")
A(f"<tr class='tot'><td colspan='2'>Total anual</td><td class='n'>{num(sum(i['hh'] for i in D['items']))}</td>"
  f"<td class='n'>{num(D['total_anio_costo_uf'])}</td><td class='n'>{num(D['total_anio_venta_uf'])}</td><td></td></tr>")
A("</table></div>")

# SLA
A("<h2>Niveles de servicio</h2>")
A("<div class='card'><table><tr><th>Sev.</th><th>Ejemplo</th><th>Atención remota</th><th>En sitio / recuperación</th></tr>")
for s in D["sla"]:
    A(f"<tr><td><b>{s[0]}</b></td><td style='font-size:12.8px;color:#bfc9d4'>{s[1]}</td>"
      f"<td class='n'>{s[2]}</td><td class='n'>{s[3]}</td></tr>")
A("</table>")
A(f"<div class='src'>Informes: por intervención ≤{D['informes']['por_intervencion_dh']} días hábiles, "
  f"mensual, anual.</div></div>")

# Metodología leída de los diagramas
M = D["metodologia"]
A("<h2>La metodología, leída de los diagramas</h2>")
A(f"<div class='card'><div style='font-size:13.5px;color:#bfc9d4'>{M['por_que_importa']}</div>"
  f"<div class='src'>{M['fuente']}</div></div>")

PILL = " · ".join  # carriles y etapas se muestran como píldoras
for clave, tit in (("preventivo", "Preventivo: ciclo cerrado con doble control de calidad"),
                   ("correctivo", "Correctivo: la bifurcación remoto/terreno es una decisión")):
    f = M[clave]
    A(f"<div class='card'><h3 style='margin:0 0 10px;font-size:15px'>{tit}</h3>")
    for rot, vals in (("Carriles", f["carriles"]), ("Entradas", f.get("entradas")),
                      ("Flujo", f["flujo"]), ("Ciclo hasta el cierre", f.get("ciclo_tras_aprobacion"))):
        if vals:
            A(f"<div class='rot'>{rot}</div><div>" + PILL(f"<span class='pill'>{v}</span>" for v in vals) + "</div>")
    A("<table style='margin-top:14px'><tr><th>Decisión</th><th>Rama NO</th><th>Rama SÍ</th></tr>")
    for dec in f["decisiones"]:
        A(f"<tr><td><b>{dec['pregunta']}</b></td>"
          f"<td class='d'>{dec.get('NO','—')}</td><td class='d'>{dec.get('SI','—')}</td></tr>")
    A("</table>")
    A(f"<div class='txt'>{f['lectura']}</div>")
    if "hallazgo" in f:
        A(f"<div class='txt bad'><b>{f['hallazgo']}</b></div>")
    A("</div>")

di = M["diagrama_implementacion"]
A("<div class='card'><h3 style='margin:0 0 10px;font-size:15px'>Implementación: el orden manda</h3>")
A("<div>" + PILL(f"<span class='pill'>{p}</span>" for p in di["flujo"]) + "</div>")
A(f"<div class='txt'>{di['lectura']}</div>")
A(f"<div class='txt hi'><b>Para los 90 días:</b> {di['implicancia_para_90_dias']}</div>")
A(f"<div class='src'>{di['fuente']}</div></div>")

# Lo que replicamos y lo que mejoramos
A("<h2>Qué replicamos y dónde superamos la estructura del competidor</h2>")
A("<div class='card'><ul>")
A("<li><b>Replicado:</b> cinco ítems explícitos, escala de severidades P1-P4, informes en tres plazos, "
  "declaración de obsolescencia a 10 años. Es una estructura correcta y no hay razón para inventar otra.</li>")
A("<li><b>Mejora 1 — repuestos.</b> El competidor promete «plan de repuestos críticos y declaración de "
  "obsolescencia por al menos 10 años» en el párrafo de alcance, y en la tabla de precios deja los repuestos "
  "<span class='bad'>«A cotizar»</span>. Nosotros entregamos el plan dentro del servicio y cotizamos el stock "
  "por separado, con precio y plazo declarados.</li>")
A("<li><b>Mejora 2 — ciberseguridad.</b> Aparece en el alcance del competidor pero <span class='bad'>no tiene línea "
  "en la tabla de precios</span>: no se sabe si está incluida en el ítem remoto o se cobra aparte. Nosotros la "
  "cotizamos como ítem propio, con HH declarada.</li>")
A("<li><b>Mejora 3 — correctivo a demanda.</b> El competidor lo cobra por evento y sin bolsa: si hay diez "
  "eventos al año, son diez eventos cobrados aparte y el presupuesto anual no se sostiene. Nosotros declaramos "
  "una bolsa de horas y decimos qué pasa cuando se agota.</li>")
A("<li><b>Mejora 4 — presencia real en sitio.</b> El anexo de mantenimiento que el mismo proveedor usa en "
  "Acciona excluye el correctivo en sitio («no se encuentra incluido, será cotizado en forma independiente») y "
  "da urgencias de fin de semana <span class='bad'>solo por teléfono</span>. Nosotros comprometemos arribo con "
  "personal residente en Chile.</li>")
A("</ul></div>")

# Supuestos
A("<h2>Supuestos declarados <span class='pill'>no tapar</span></h2>")
A("<div class='card'>")
A(f"<div>{D['supuestos']['_nota']}</div><ul>")
A(f"<li>Correctivo: {D['supuestos']['correctivo_eventos_anio']} eventos/año × "
  f"{D['supuestos']['correctivo_h_por_evento']} h = {D['supuestos']['correctivo_eventos_anio']*D['supuestos']['correctivo_h_por_evento']} HH.</li>")
A(f"<li>Ciberseguridad: {D['supuestos']['ciberseg_parches_anio']} ventanas de parcheo × "
  f"{D['supuestos']['ciberseg_h_por_ventana']} h = {D['supuestos']['ciberseg_parches_anio']*D['supuestos']['ciberseg_h_por_ventana']} HH.</li>")
A("<li>El retainer de guardia (8.760 h ÷ 12 sitios × 15 %) sigue siendo el supuesto más frágil del modelo: "
  "con menos sitios en cartera, sube.</li>")
A("</ul>")
A(f"<div class='src'>Tasas desde {D['fuente_tasas']} · línea EDAG · "
  f"{num(D['uf_h_costo'],2)} UF/h costo · margen {num(D['margen_pct'])} %</div></div>")

A(f"<div class='foot'>Cifras desde dato_mantenimiento.json. Regla del proyecto: costo propio ÷ (1 − margen de la "
  f"línea); el precio del competidor solo se usa para contrastar, nunca para fijar el nuestro.</div>")
A("</div></body></html>")

out = os.path.join(HERE, "servicio_mantenimiento.html")
open(out, "w").write("\n".join(P))
print("escrito:", out, os.path.getsize(out), "bytes")
