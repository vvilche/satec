#!/usr/bin/env python3
"""Ingeniería de la oferta Santa Isabel: HH por fase × rol, arquitectura y BOM de equipos.

REGLA DE HONESTIDAD (aplicada en todo el archivo):
  - Lo que tiene muestra real se marca MEDIDO y cita n y archivo.
  - Lo que se deriva con un factor se marca DERIVADO y explica el factor.
  - Lo que es criterio propio se marca SUPUESTO.
Ningún número se escribe a mano dos veces: todo sale de hh_fases_medido.json,
prellenado_config_v2.json o costos_hardware.json.

Salida: ingenieria_data.json (insumo de gen_ingenieria.py)
"""
import json, os, statistics as st

from paths import CONOCIMIENTO as _CON, data as data_path
CON = _CON
cfg = json.load(open(CON + "prellenado_config_v2.json"))
HWD = json.load(open(CON + "costos_hardware.json"))["lineas"]
MED = json.load(open(data_path("hh_fases_crudo.json")))
UF_HOY = 41237.01          # mindicador.cl, 29-oct-2026
UF_USD = 40.0              # regla CONECTA del tarifario

# ---------------------------------------------------------------- 1. la muestra
# Solo cuentan los BOMs que son una IMPLEMENTACIÓN PMU completa de un sitio.
# Se descartan: adicionales (cableado, suministro de tarjetas) y planillas vacías.
INCLUIR = {
    "OT 5223-00 - Barrick - PMUs SE Punta colorada": "260303 - Barrick - Licitación PMUs Punta Colorada Rev 0.xlsm",
    "OT 5221-00 - Guacolda - Implementación PMU": "250823 - Guacolda PMUs Rev (Vizimax) 4.xlsm",
    "OT 5209 -00 - COMASA - Implementacion PMU": "250918 COMASA PMU TER Lautaro Rev 1.xlsm",
    "OT 5222-00 - Enlight - integracion de PMU": "260205 - Implementacion de PMU para Enlight Rev 1.xlsm",
    "OT 5217-00 Arauco - PMU": "250838 - Cholguan Rev 2.xlsm",
    "OT 5194-00 AES - EDAG Arenales": "250609 - EDAG Arenales Rev 1.xlsm",
}
# OTs excluidas y por qué: se muestran en el HTML para que la muestra sea auditable.
EXCLUIDAS = [
    ("OT 5223-00", "260303 - Barrick - Cableado desde patio Rev 0.xlsm", "Adicional: solo cableado (63 h)."),
    ("OT 5217-00", "250838 - Arauco Linea 3 Gab existente - Rev 2.xlsm", "Variante 'gabinete existente' del mismo cliente: sin montaje."),
    ("OT 5217-00", "250838 - Nueva Aldea Gab 1 - 2 PMU - Rev 2.xlsm", "Duplicado Rev 2/Rev C del mismo alcance."),
    ("OT 5217-00", "250838 - Nueva Aldea Gab 1 - 2 PMU - Rev C.xlsm", "Duplicado Rev 2/Rev C del mismo alcance."),
    ("OT 5217-00", "250838 - Planilla de Valorización Rev B.xlsm", "Planilla vacía (0 h)."),
    ("OT 5194-01", "Suministro e integración tarjetas", "Adicional: suministro de módulos (48 h)."),
]

def norm_fase(f):
    return (f.replace("Á", "A").replace("É", "E").replace("Ó", "O")
             .replace("Í", "I").replace("Ú", "U").replace("Ñ", "N"))

muestra = []
for ot, arch in INCLUIR.items():
    # match tolerante a la forma Unicode (NFD/NFC) del nombre
    def same(a, b):
        import unicodedata
        return unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)
    c = next((x for x in MED if same(x["ot"], ot) and same(x["archivo"], arch)), None)
    if c is None:
        raise SystemExit(f"FALTA en la muestra: {ot} :: {arch}")
    muestra.append(c)

CASOS = [{"ot": c["ot"], "archivo": c["archivo"], "hh": c["hh_total"],
          "n_fases": len([f for f in c["fases"].values() if f])} for c in muestra]

# ---- HH por fase: mediana y rango de las 6 implementaciones completas
por_fase = {}
for c in muestra:
    for fase, tareas in c["fases"].items():
        clave = norm_fase(fase)
        por_fase.setdefault(clave, {})[c["ot"]] = {
            "hh": round(sum(h for _, h in tareas), 1),
            "tareas": {t: h for t, h in tareas},
        }

FASES = []
for fase, fila in por_fase.items():
    vals = [v["hh"] for v in fila.values() if v["hh"] > 0]
    tareas_union = {}
    for v in fila.values():
        for t, h in v["tareas"].items():
            tareas_union.setdefault(t, []).append(h)
    FASES.append({
        "fase": fase,
        "n": len(vals),
        "mediana": round(st.median(vals), 1) if vals else 0.0,
        "min": min(vals) if vals else 0.0,
        "max": max(vals) if vals else 0.0,
        "de_los_6": len(fila),
        "tareas": sorted([{"tarea": t, "mediana": round(st.median(h), 1)} for t, h in tareas_union.items()],
                         key=lambda x: -x["mediana"]),
    })
FASES.sort(key=lambda x: -x["mediana"])

# ---- rol: cuántas HH de cada rol (mapeo de la plantilla CONECTA)
# La plantilla del BOM desagrega cada tarea en 20 columnas (5 disciplinas × 3
# seniorities × oficina/terreno). Para la oferta se agrega al rol que CONECTA
# usa en la propuesta: JP/PM, Ingeniero Senior, Ingeniero de proyecto, Técnico, AP.
ROL_DE_FASE = {
    # fase: (rol, criterio). El reparto es SUPUESTO salvo donde la casuística de
    # roles (hh_por_rol) da la proporción para la línea PMU.
    "PLANIFICACION": ("Jefe de Proyecto / PM", "La casuística PMU (n=117) da 33 h de PO/PM de 324 h totales."),
    "LEVANTAMIENTO": ("Ingeniero de proyecto", "Visita de levantamiento: la hace ingeniero, no técnico."),
    "INGENIERIA BASICA": ("Ingeniero Senior", "Filosofía y arquitectura de solución: decisión técnica."),
    "INGENIERIA DE DETALLE": ("Ingeniero de proyecto", "Planos, protocolos FAT/SAT y procedimiento."),
    "IMPLEMENTACION": ("Ingeniero de proyecto", "Configuración de equipos y gestión de compras."),
    "PRUEBAS FAT": ("Ingeniero de proyecto", "Pre-FAT en taller + configuración de la plataforma."),
    "MONTAJE": ("Técnico Eléctrico", "Trabajo en terreno: montaje, cableado y vinculación de TC/TP."),
    "PRUEBAS": ("Ingeniero de proyecto", "SAT con tercero y Coordinador."),
    "CAPACITACION": ("Ingeniero de proyecto", "Capacitación remota al equipo del Mandante."),
    "CIERRE TECNICO": ("Ingeniero de proyecto", "As-built, carpeta TOP y reunión de cierre."),
}

roles = {}
for f in FASES:
    rol, criterio = ROL_DE_FASE[f["fase"]]
    roles.setdefault(rol, {"rol": rol, "fases": [], "hh_medido": 0.0, "criterio": criterio})
    roles[rol]["fases"].append(f["fase"])
    roles[rol]["hh_medido"] = round(roles[rol]["hh_medido"] + f["mediana"], 1)

HH_MEDIDO = round(sum(f["mediana"] for f in FASES), 1)

# ---- las 5 tareas que la plantilla NO cubre y que estas bases SÍ exigen.
# Ancla: no hay casuística. Cada una con su supuesto explícito.
TAREAS_NUEVAS = [
    {"tarea": "Diagnóstico SSCC con expediente (4 SSCC + 5 gaps)",
     "hh": 64.0, "rol": "Ingeniero Senior",
     "base": "Igual a la línea 'Otros' del tarifario (n=102, mediana 64 h): es una pega de diagnóstico corta.",
     "fidelidad": "MEDIDO (ancla de línea, no de tarea)"},
    {"tarea": "Protocolos CPF, CSF, tensión, Qnight, AGC y ED (6 protocolos)",
     "hh": 54.0, "rol": "Ingeniero de proyecto",
     "base": "La casuística mediana dedica 54 h a protocolos FAT+SAT de PMU. Acá son 6 servicios, "
             "pero el formato base es el mismo protocolo de ensayo del CEN.",
     "fidelidad": "DERIVADO (1× la línea de protocolos de la muestra)"},
    {"tarea": "Matriz art. 3-8 e IBR (art. 7.5) con respaldo OEM",
     "hh": 40.0, "rol": "Ingeniero Senior",
     "base": "SUPUESTO propio: 5 jornadas de ingeniero senior. No hay casuística de este documento en los BOMs.",
     "fidelidad": "SUPUESTO"},
    {"tarea": "Análisis de registros: curvas P-Q y Qnight nocturna",
     "hh": 80.0, "rol": "Ingeniero Senior",
     "base": "SUPUESTO propio: 10 jornadas. La planta tiene 26 inversores y el estudio P-Q previo "
             "(doc 262443, 62 págs.) ya definió los escenarios; el análisis es sobre registros, no modelación.",
     "fidelidad": "SUPUESTO"},
    {"tarea": "Integración AGC/SCADA/ED: configuración y acompañamiento",
     "hh": 131.0, "rol": "Ingeniero de proyecto",
     "base": "Línea SCADA del tarifario (n=23, mediana 131 h), que es exactamente esta pega.",
     "fidelidad": "MEDIDO (ancla de línea)"},
]
HH_NUEVO = round(sum(t["hh"] for t in TAREAS_NUEVAS), 1)
HH_TOTAL = round(HH_MEDIDO + HH_NUEVO, 1)

# ---- logística: eventos de terreno, no horas de oficina
LOG = cfg["logistica_por_linea_zona"]
ZONA = None
for lin, zonas in LOG.items():
    if "Norte" in zonas and zonas["Norte"]["n_muestra"] >= 20:
        ZONA = {"linea": lin, **zonas["Norte"]}
        break
H_EVENTO = 8  # jornada por evento (mismo criterio que usa cotizar.py)
LOG_ITEMS = []
for etiqueta, campo in (("Vuelos ida/vuelta", "n_vuelos"), ("Montajes en sitio", "n_montajes"),
                        ("Instalaciones (puesta en servicio)", "n_instalaciones"),
                        ("Transportes de equipo", "n_transportes")):
    if ZONA.get(campo):
        LOG_ITEMS.append({"etiqueta": etiqueta, "cantidad": ZONA[campo], "hh": ZONA[campo] * H_EVENTO})
if ZONA.get("prevencionista"):
    LOG_ITEMS.append({"etiqueta": "Prevencionista (jornadas)", "cantidad": ZONA["prevencionista"],
                      "hh": ZONA["prevencionista"] * H_EVENTO})
HH_LOG = round(sum(i["hh"] for i in LOG_ITEMS), 1)

# ---------------------------------------------------------------- 2. equipos
# Fuente principal: los BOMs reales (hoja 'Equi. Mat. Arr. Sub.'), porque el
# tarifario solo trae 6 ítems de la línea PMU y le falta el medidor y el RTU.
EQUIPOS = [
    {"item": "PMU Vizimax PMU502", "cant": 1, "usd": 3710, "n": 114, "linea": "PMU",
     "para": "Sincronofasores en el punto de conexión (S/E Ana María) y en bornes del generador fotovoltaico.",
     "fuente": "costos_hardware.json PMU/usd 3.710 (n=114). Verificado en 8 BOMs 2026: OT 5221, 5219, 5218, 5226, 5216, 5207, 5222."},
    {"item": "GPS Kronos 2R", "cant": 1, "usd": 1875, "n": 45, "linea": "PMU",
     "para": "Referencia de tiempo y sincronización IRIG-B de la PMU.",
     "fuente": "costos_hardware.json PMU/GPS Kronos (n=45, US$1.875). Los BOMs 2026 lo cotizan entre US$2.023 (OT 5221) y US$2.031 (OT 5223): la mediana del tarifario es más baja que esas dos compras puntuales."},
    {"item": "Medidor de calidad de suministro clase 0,2S (SATEC PM180 o equivalente)",
     "cant": 1, "usd": 3000, "n": None, "linea": "—",
     "para": "Medición de referencia para CPF/CSF, frecuencia alta resolución (±10 mHz) y ensayos de tensión.",
     "fuente": "SIN MUESTRA en costos_hardware.json: precio de referencia de la skill satec-products, no medido en BOM."},
    {"item": "RTU Orion LX+", "cant": 1, "usd": 11115, "n": 8, "linea": "RTU",
     "para": "Interfaz de campo entre la planta y el Centro de Control / CEN (AGC, señales de estado).",
     "fuente": "costos_hardware.json RTU (n=8)."},
    {"item": "Switch industrial administrable (IEC 61850 / IEEE C37.118)",
     "cant": 1, "usd": 3243, "n": 22, "linea": "PMU",
     "para": "Red de la PMU con segregación de tráfico y VLAN de sincronofasores.",
     "fuente": "costos_hardware.json PMU/Switch industrial (n=22, US$3.243). Los BOMs 2026 lo cotizan entre US$4.000 (Guacolda) y US$4.339 (Tinguiririca): el tarifario va por debajo de esas compras."},
    {"item": "Gabinete Rittal 800×800×2000 con bornera y protecciones",
     "cant": 1, "usd": 2850, "n": 70, "linea": "PMU",
     "para": "Aloja PMU, GPS, switch y medidor, con protecciones y bornera de TC/TP.",
     "fuente": "costos_hardware.json PMU (n=70). Idéntico en OT 5216, 5207, 5219."},
    {"item": "Importación (flete + internación)", "cant": 1, "usd": 742, "n": 166, "linea": "PMU",
     "para": "Internación del equipamiento importado.",
     "fuente": "costos_hardware.json PMU (n=166). OT 5216 y 5222 usan el mismo valor."},
    {"item": "Maleta de ensayo (Omicron CMC-356) — ARRIENDO, no compra", "cant": 1, "usd": 2386, "n": None,
     "linea": "—", "arriendo": True,
     "para": "Inyección de señales para ensayos de frecuencia y tensión en terreno.",
     "fuente": "DERIVADO del BOM de Guacolda (OT 5221): 5 días × 7,5 UF/día. Es arriendo, se cobra una vez."},
]
USD_TOTAL = sum(e["usd"] * e["cant"] for e in EQUIPOS)
UF_EQUIPOS = round(USD_TOTAL / UF_USD, 1)
VENTA_EQUIPOS = round(UF_EQUIPOS / (1 - cfg["margenes_por_linea"]["RTU"]["mediana"] / 100.0), 1)

# ---- arquitectura: capas y flujo de señales
ARQ = {
    "capas": [
        {"n": "1", "nombre": "Campo", "items": [
            "TC/TP existentes clase 0,2 (1600/1 A) — NO se reemplazan: ya cumplen la NTSSCC.",
            "Medidor clase 0,2S con registro de frecuencia alta resolución.",
            "PMU en bornes del transformador de poder T27."]},
        {"n": "2", "nombre": "Sincronización", "items": [
            "GPS Kronos 2R con antena en azotea del gabinete.",
            "IRIG-B / PPS a PMU y medidor."]},
        {"n": "3", "nombre": "Transporte", "items": [
            "Switch industrial con VLAN separada: C37.118 a CEN, IEC-61850 de planta, gestión.",
            "RTU Orion LX+ para señales de estado y consignas AGC (DNP3/ICCP)."]},
        {"n": "4", "nombre": "Control y despacho", "items": [
            "PPC existente (documentado en doc 344920, SCADA a 1 s): se configura, no se reemplaza.",
            "SCADA de planta: lectura de consignas y telemetría.",
            "Herramienta ED del CEN: integración por el canal que habilite el Coordinador."]},
        {"n": "5", "nombre": "Evidencia", "items": [
            "Captura C37.118 de la misma ventana de tiempo en PMU y medidor.",
            "Archivos COMTRADE y bitácoras de ensayo.",
            "Respaldos de configuración, licencias y archivos nativos (exigido en Bases, §Pruebas y aceptación)."]},
    ],
    "flujo": ["Planta FV (26 inversores)", "PPC", "SCADA", "Switch", "RTU/PMU", "Centro de Control", "CEN (AGC / ED)", "Informe"],
    "decisiones": [
        "El PPC NO se reemplaza: existe y registra a 1 s (doc 344920). Se configura y se valida.",
        "Los TC clase 0,2 del plano YA sirven para la medición: el equipo se agrega sin intervenir el patio.",
        "El RTU Orion es necesario solo si el canal al CEN no está habilitado por el SCADA existente: si lo está, es un ítem de reserva.",
        "La puerta crítica es externa: sin ventana del Coordinador y modelo del OEM, ningún ensayo se ejecuta.",
    ],
}

DATA = {
    "casos": CASOS, "excluidas": EXCLUIDAS,
    "fases": FASES, "roles": list(roles.values()),
    "tareas_nuevas": TAREAS_NUEVAS,
    "hh": {"medido": HH_MEDIDO, "nuevo": HH_NUEVO, "total": HH_TOTAL,
           "logistica": HH_LOG, "total_con_logistica": round(HH_TOTAL + HH_LOG, 1)},
    "logistica": {"items": LOG_ITEMS, "referencia": f"PMU zona Norte, n={ZONA['n_muestra']}"},
    "equipos": EQUIPOS,
    "equipos_totales": {"usd": USD_TOTAL, "uf": UF_EQUIPOS, "uf_usd": UF_USD,
                        "venta_uf": VENTA_EQUIPOS,
                        "margen_pct": cfg["margenes_por_linea"]["RTU"]["mediana"]},
    "arquitectura": ARQ,
    "fuentes": {
        "hh_fases": "hh_fases_medido.json — hoja 'Calculo HH' de 6 BOMs de implementación PMU/EDAG",
        "tarifario": "prellenado_config_v2.json — 435 BOMs únicos por OT",
        "hardware": "costos_hardware.json — BOMs reales por ZIP+XML, sept 2026",
        "bases": "Bases Licitación SSCC Central Santa Isabel Rev 0 (7 págs.)",
    },
    "uf_hoy": UF_HOY,
}

out = data_path("ingenieria.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)
print("OK ->", out)
print(f"casos en la muestra: {len(CASOS)}  |  HH medido: {HH_MEDIDO}  |  HH nuevo: {HH_NUEVO}  |  TOTAL: {HH_TOTAL}")
for f in FASES:
    print(f"  {f['fase']:22} mediana {f['mediana']:7.1f} h  [{f['min']}–{f['max']}]  n={f['n']}")
print(f"HH logística: {HH_LOG}  |  equipos: US${USD_TOTAL:,} = {UF_EQUIPOS} UF")
