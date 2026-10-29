#!/usr/bin/env python3
"""Cotización SSCC Central Santa Isabel — cálculos determinísticos.
Cada entregable se ancla a una línea de casuística real (prellenado_config_v2.json)
o se marca ESTIMADO con su supuesto explícito. Nada de números inventados."""
import json, os

CON = os.path.expanduser('~/CONECTA_Proyecto/CONECTA_Conocimiento/')
cfg = json.load(open(CON + 'prellenado_config_v2.json'))
UF_HOY = 41237.01   # mindicador.cl, 29-oct-2026

HH = cfg['hh_por_linea']
ROL = cfg['hh_por_rol']
UFF = cfg['uf_por_hh_por_linea']
MARG = cfg['margenes_por_linea']
PRECIO = cfg['precio_servicio_por_linea']

# ---------------------------------------------------------------------------
# Los 8 entregables. ancla = línea de casuística, o None si es ESTIMADO.
# factor = cuántas veces la línea completa se necesita (1.0 = una pega completa).
# ---------------------------------------------------------------------------
ENTREGABLES = [
    {"n": 1, "nombre": "Diagnóstico SSCC",
     "base": "Capacidades, brechas, datos, modelos y ruta de cierre",
     "ancla": "Otros", "factor": 1.0,
     "nota": "Levantamiento con el expediente ya en mano. La línea 'Otros' (n=102) es la que agrupa las pegas cortas de ingeniería de diagnóstico."},

    {"n": 2, "nombre": "Protocolos de prueba",
     "base": "Protocolos CPF, CSF, tensión, Qnight, AGC y ED",
     "ancla": "Otros", "factor": 1.5,
     "nota": "1,5× la línea Otros: son seis protocolos distintos, cada uno con su formato de entrega. Supuesto explícito."},

    {"n": 3, "nombre": "Integración AGC / SCADA / ED",
     "base": "Configuración de señales y acompañamiento de pruebas",
     "ancla": "SCADA", "factor": 1.0,
     "nota": "Línea SCADA (n=23, 131 h). No incluye escribir en el ED del CEN ni en el PPC: eso es del Mandante/OEM."},

    {"n": 4, "nombre": "Ensayos en terreno",
     "base": "Registros de campo, bitácoras y evidencias",
     "ancla": "EDAG", "factor": 0.75,
     "nota": "0,75× EDAG (n=12, 536,5 h). EDAG es ensayos de desempeño con movilización; acá son 4 SSCC, no el EDAG completo. Supuesto explícito."},

    {"n": 5, "nombre": "Informe SSCC",
     "base": "Resultados, parámetros, curvas y conclusiones",
     "ancla": "Otros", "factor": 1.0,
     "nota": "Línea Otros (n=102). Incluye análisis de registros y curvas P-Q."},

    {"n": 6, "nombre": "Estudio SCR/XR y modelos",
     "base": "Escenarios, modelos, sensibilidad y mínimo estable",
     "ancla": None, "factor": None,
     "fuera_de_alcance": True,
     "estimado_hh": 700,
     "nota": "FUERA DEL ALCANCE CONECTA. Se cotiza aparte: que el Mandante lo adjudique directo a USACH. Se deja listado para que el Mandante vea que el alcance está completo, pero sin precio propio en esta oferta."},

    {"n": 7, "nombre": "Matriz art. 3-8 e IBR",
     "base": "Cumplimiento o exención con respaldo OEM",
     "ancla": "Otros", "factor": 1.0,
     "nota": "Línea Otros (n=102). Es trabajo documental; el respaldo del fabricante no lo hace CONECTA."},

    {"n": 8, "nombre": "Soporte CEN — 2 ciclos",
     "base": "Respuestas y versiones corregidas",
     "ancla": "Otros", "factor": 1.0,
     "nota": "Línea Otros (n=102). Cubre los dos ciclos de observaciones que las Bases exigen dentro del precio base."},
]

def calc_anclado(lin, factor):
    h = HH[lin]['mediana'] * factor
    uf_h = UFF[lin]['venta']
    uf_h_costo = UFF[lin]['costo']
    return {
        'hh': round(h, 1),
        'uf_h': uf_h,
        'venta_uf': round(h * uf_h, 1),
        'costo_uf': round(h * uf_h_costo, 1),
        'n': HH[lin]['n'],
        'margen_ref': MARG.get(lin, {}).get('mediana'),
    }

filas = []
tot_venta = tot_costo = tot_hh = 0.0
for e in ENTREGABLES:
    if e.get('fuera_de_alcance'):
        filas.append({**e, 'hh': 0, 'uf_h': 0, 'venta_uf': 0, 'costo_uf': 0, 'n': 0,
                      'margen_ref': None, 'metodo': 'Fuera de alcance — se cotiza aparte',
                      'fiable': 'FUERA', 'venta_clp': 0, 'num': e['n']})
        continue
    if e['ancla']:
        c = calc_anclado(e['ancla'], e['factor'])
        metodo = f"Anclado a {e['ancla']} (n={c['n']}) × {e['factor']}"
        fiable = "MEDIDO" if c['n'] >= 20 else "EXTRAÍDO (n bajo)"
    else:
        h = e['estimado_hh']
        c = {'hh': h, 'uf_h': UFF['Repro']['venta'], 'venta_uf': round(h * UFF['Repro']['venta'], 1),
             'costo_uf': round(h * UFF['Repro']['costo'], 1), 'n': 0, 'margen_ref': None}
        metodo = "ESTIMADO — sin línea de casuística"
        fiable = "SUPUESTO"
    tot_venta += c['venta_uf']; tot_costo += c['costo_uf']; tot_hh += c['hh']
    filas.append({**e, **c, 'metodo': metodo, 'fiable': fiable,
                  'venta_clp': round(c['venta_uf'] * UF_HOY),
                  'num': e['n']})

# --- logística: se carga al E4 (ensayos en terreno). PMU Norte, n=37, es la referencia de zona.
LOG = cfg['logistica_por_linea_zona']
log_na = None
for lin, zonas in LOG.items():
    if 'Norte' in zonas and zonas['Norte']['n_muestra'] >= 20:
        log_na = {'linea': lin, **zonas['Norte']}
        break

# Costo de logística: se valoriza con la UF/h de la línea de referencia sobre las HH implícitas.
# Las cantidades (vuelos, montajes, instalaciones, transportes) son MEDIDAS; el costo unitario
# no está en la casuística, así que se declara como estimación por equipo-día.
LOG_ITEMS = []
if log_na:
    UF_H_TEC = UFF['PMU']['costo']          # UF/h de la línea que originó la muestra
    H_POR_EVENTO = 8                        # jornada por evento (vuelo no factura HH; montaje e instalación sí)
    for etiqueta, campo in (("Vuelos", "n_vuelos"), ("Montajes", "n_montajes"),
                            ("Instalaciones", "n_instalaciones"), ("Transportes", "n_transportes")):
        q = log_na[campo]
        if not q: continue
        hh = q * H_POR_EVENTO
        LOG_ITEMS.append({'etiqueta': etiqueta, 'cantidad': q, 'hh': hh,
                          'costo_uf': round(hh * UF_H_TEC, 1)})
    if log_na['prevencionista']:
        LOG_ITEMS.append({'etiqueta': 'Prevencionista (jornadas)', 'cantidad': log_na['prevencionista'],
                          'hh': log_na['prevencionista'] * H_POR_EVENTO,
                          'costo_uf': round(log_na['prevencionista'] * H_POR_EVENTO * UF_H_TEC, 1)})
log_costo = round(sum(i['costo_uf'] for i in LOG_ITEMS), 1)
log_hh = round(sum(i['hh'] for i in LOG_ITEMS), 1)

# --- precio al 40% de margen: venta = costo / (1 - 0,40)
MARGEN_OBJ = 0.40
costo_total = tot_costo + log_costo
venta_objetivo = round(costo_total / (1 - MARGEN_OBJ), 1)

# --- HARDWARE: CONECTA es integrador, así que los equipos van dentro del alcance y del precio.
# Fuente: costos_hardware.json (BOMs reales por ZIP+XML). Se usa el valor MEDIDO, no el de la skill.
HWD = json.load(open(CON + 'costos_hardware.json'))['lineas']
def hw(linea, item):
    v = HWD[linea][item]
    return {'item': item, 'usd': v['usd'], 'n': v['n'], 'linea': linea}

HW = [
    # El medidor no está en costos_hardware.json (no hay casuística SSCC). Se declara aparte.
    {"item": "Medidor SATEC PM180 (0,2S, f alta resolución)", "usd": 3000, "n": None,
     "linea": "—", "nota": "Sin casuística SSCC en costos_hardware.json: precio de referencia de la skill, no medido."},
    hw('RTU', 'RTU Orion LX+'),
    hw('PMU', 'GPS Kronos'),          # n=45, el más robusto de los Kronos
    hw('PMU', 'Gabinete Rittal'),
    hw('PMU', 'Switch industrial'),
    hw('PMU', 'Importacion'),
]

# --- margen: los equipos llevan el margen de su línea, el servicio el 40% de directorio
MARGEN_OBJ = 0.40
MARGEN_HW = MARG['RTU']['mediana'] / 100.0   # 44,4 % — la línea que aporta más ítems al BOM

hw_costo_usd = sum(h['usd'] for h in HW)
UF_USD = 40.0                                 # regla CONECTA del tarifario
hw_costo_uf = round(hw_costo_usd / UF_USD, 1)
hw_venta_uf = round(hw_costo_uf / (1 - MARGEN_HW), 1)
hw_margen_uf = round(hw_venta_uf - hw_costo_uf, 1)

for h in HW:
    h['costo_uf'] = round(h['usd'] / UF_USD, 1)

# --- servicio: venta al 40% sobre su propio costo
costo_total = tot_costo + log_costo
venta_servicio = round(costo_total / (1 - MARGEN_OBJ), 1)

# --- TOTAL integrador = servicio + hardware
TOTAL_UF = round(venta_servicio + hw_venta_uf, 1)
TOTAL_COSTO_UF = round(costo_total + hw_costo_uf, 1)
TOTAL_MARGEN_UF = round(TOTAL_UF - TOTAL_COSTO_UF, 1)

DATA = {
    'filas': filas,
    'logistica': {'items': LOG_ITEMS, 'costo_uf': log_costo, 'hh': log_hh,
                  'referencia': f"PMU zona Norte, n={log_na['n_muestra']}" if log_na else None},
    'totales': {
        'hh': round(tot_hh + log_hh, 1),
        'hh_servicio': round(tot_hh, 1),
        'hh_logistica': log_hh,
        'costo_servicio_uf': round(costo_total, 1),
        'venta_servicio_uf': venta_servicio,
        'margen_servicio_pct': MARGEN_OBJ * 100,
    },
    'hardware': {
        'items': HW,
        'costo_usd': hw_costo_usd,
        'costo_uf': hw_costo_uf,
        'venta_uf': hw_venta_uf,
        'margen_uf': hw_margen_uf,
        'margen_pct': round(MARGEN_HW * 100, 1),
        'uf_usd': UF_USD,
        'venta_clp': round(hw_venta_uf * UF_HOY),
    },
    'total_integrador': {
        'uf': TOTAL_UF,
        'costo_uf': TOTAL_COSTO_UF,
        'margen_uf': TOTAL_MARGEN_UF,
        'margen_pct': round(TOTAL_MARGEN_UF / TOTAL_UF * 100, 1) if TOTAL_UF else 0,
        'clp': round(TOTAL_UF * UF_HOY),
        'uf_hoy': UF_HOY,
    },
    'fuente_hh': f"prellenado_config_v2.json — {cfg['fuente']}",
    'fuente_hw': "costos_hardware.json — BOMs reales por ZIP+XML, sept 2026",
    'advertencia_tarifa': cfg['nota'],
    'fuera_de_alcance': [f['num'] for f in filas if f['fiable'] == 'FUERA'],
}

from paths import data as data_path
out = data_path('cotizacion.json')
json.dump(DATA, open(out, 'w'), ensure_ascii=False, indent=1)
print(f"OK -> {out}")
t = DATA['totales']
print(f"\n=== SERVICIO CONECTA (margen {t['margen_servicio_pct']:.0f}%) ===")
print(f"HH servicio:   {t['hh_servicio']:>9.1f}")
print(f"HH logística:  {t['hh_logistica']:>9.1f}")
print(f"HH TOTAL:      {t['hh']:>9.1f}")
print(f"Costo:         {t['costo_servicio_uf']:>9.1f} UF")
print(f"VENTA servicio:{t['venta_servicio_uf']:>9.1f} UF")
h = DATA['hardware']
print(f"\n=== HARDWARE (integrador: va en el alcance) ===")
for i in h['items']:
    n = f"n={i['n']}" if i['n'] else "sin n"
    print(f"  {i['item'][:42]:42} US${i['usd']:>8,}  {i['costo_uf']:>7.1f} UF  [{n}]")
print(f"  {'TOTAL COSTO':42} US${h['costo_usd']:>8,}  {h['costo_uf']:>7.1f} UF")
print(f"  VENTA hardware ({h['margen_pct']}%): {h['venta_uf']:>7.1f} UF = CLP ${h['venta_clp']:,}")
ti = DATA['total_integrador']
print(f"\n=== TOTAL INTEGRADOR ===")
print(f"Costo:  {ti['costo_uf']:>9.1f} UF")
print(f"VENTA:  {ti['uf']:>9.1f} UF  = CLP ${ti['clp']:,}")
print(f"Margen: {ti['margen_uf']:>9.1f} UF  ({ti['margen_pct']}%)")
print(f"\n=== LOGÍSTICA ({DATA['logistica']['referencia']}) ===")
for i in DATA['logistica']['items']:
    print(f"  {i['etiqueta']:28} x{i['cantidad']}  {i['hh']:5.0f} h  {i['costo_uf']:6.1f} UF")
print(f"\nFuera de alcance: E{DATA['fuera_de_alcance']}")
print("\n--- por entregable ---")
for f in filas:
    marca = "FUERA DE ALCANCE" if f['fiable'] == 'FUERA' else f"{f['hh']:7.1f} h  {f['venta_uf']:7.1f} UF"
    print(f"  E{f['num']} {f['nombre'][:32]:32} {marca:26} [{f['fiable']}]")
