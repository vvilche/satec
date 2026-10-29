#!/usr/bin/env python3
"""Matriz de cumplimiento — Licitación SSCC Central Santa Isabel.
Cada fila cita su fuente. Lo que no está verificado se marca como tal, no se inventa."""
import json, os

from paths import out as out_path

# --- Datos del expediente (verificados en disco, no supuestos) ---
EXPEDIENTE = [
    {"corr": "DE05186-26", "fecha": "04/08/2026", "tipo": "Enviado",
     "materia": "Incumplimiento de plazos de Verificación del Servicio Complementario de Control Secundario de Frecuencia y de envío de información requerida.",
     "gap": "Gap 9", "relevancia": "Dolor formal: el CEN le imputa mora en CSF"},
    {"corr": "DE06777-26", "fecha": "07/08/2026", "tipo": "Recibido",
     "materia": "Proceso de Verificación del SC de CSF-AGC e incorporación a la herramienta de Despacho Económico (ED), Central FV Santa Isabel.",
     "gap": "Gap 9", "relevancia": "Carta gatillante del proceso CSF-AGC + ED"},
    {"corr": "DE04573-25", "fecha": "25/07/2025", "tipo": "Enviado",
     "materia": "Reitera implementación del EDAG de la Zona Norte del PDCE ZN.",
     "gap": "—", "relevancia": "Antecedente EDAG (servicio distinto al de estas bases)"},
    {"corr": "DE07762-25", "fecha": "08/08/2025", "tipo": "Recibido",
     "materia": "Instruye habilitar protección de sobrefrecuencia en unidades ERV para incorporarse al EDAG Transitorio Fase 0.",
     "gap": "—", "relevancia": "Protección 81O — ya requerida por el Coordinador"},
    {"corr": "DE10862-25", "fecha": "24/10/2025", "tipo": "Recibido",
     "materia": "Respuesta a carta DE05006-25 — Atraso en el proceso de Verificación de Instalaciones de Generación para la Prestación de SSCC.",
     "gap": "—", "relevancia": "Reconoce atraso previo: hay historial de mora"},
    {"corr": "DE00132-25", "fecha": "10/01/2025", "tipo": "Recibido",
     "materia": "Actualización cronograma del proceso de verificación de SSCC en instalaciones existentes de Generación y Almacenamiento.",
     "gap": "—", "relevancia": "Cronograma base del proceso"},
]

# --- Matriz de entregables ---
# estado: CUBIERTO | PARCIAL | NO CUBIERTO | DEPENDE TERCEROS
ENTREGABLES = [
    {"n": 1, "nombre": "Diagnóstico SSCC",
     "doc": "Capacidades, brechas, datos, modelos y ruta de cierre",
     "acept": "Aprobado por Mandante",
     "estado": "CUBIERTO",
     "somos": "Levantamiento del expediente: los 3 planos del CEN leídos por capa de texto (unilineal ACSLD-201 rev. R1), 6 cartas del expediente TSGF, ficha InfoTecnica. El unilineal confirma TC clase 0,2 disponibles y un medidor MFM sin marca declarada. Falta el PPC, que no aparece en ningún plano.",
     "fuente": "Expediente CEN + unilineal ACSLD-201 + matriz_medidores (id 1651)",
     "falta": "Relevamiento en terreno del PPC y de la configuración de los inversores: no están en el expediente. Los planos son de 2019 y pueden no reflejar el estado actual."},

    {"n": 2, "nombre": "Protocolos",
     "doc": "Pruebas CPF, CSF, tensión, Qnight, AGC y ED",
     "acept": "Aceptados para ejecución",
     "estado": "CUBIERTO",
     "somos": "Redacción de los protocolos con el formato que exige el CEN, diferenciado por servicio. CPF: muestreo 1 s, exactitud 0,2 % y ±10 mHz, CSV t,f,p,po, frame de 10 min, nomenclatura IDENTIFICADOR_YYYYMMDD_HHMM y destino __sat2e__. CSF: telemetría AGC con seguimiento de consigna, rampas y calidad de señal. CT: curva P-Q, Q y V. CTF: reserva y despacho económico.",
     "fuente": "Protocolo CEN-GO-DCO-SSCC + Guías de Verificación",
     "falta": "Acordar ventanas y condiciones con el Centro de Control y el CEN. Ojo: cada SSCC tiene su propia vía de entrega; solo CPF usa la carpeta __sat2e__."},

    {"n": 3, "nombre": "Integración",
     "doc": "Configuración AGC, SCADA y despacho económico",
     "acept": "Pruebas funcionales conformes",
     "estado": "PARCIAL",
     "somos": "Gateway NovaTech Orion LX: lee el medidor por Modbus, arma el CSV y lo sube; 40+ protocolos para cerrar CPF+CSF+CTF+CT+SCADA en un equipo. Configuración de señales y acompañamiento de pruebas.",
     "fuente": "Skill sscc-medicion-cen + novatech-products",
     "falta": "El módulo de Despacho Económico es del CEN y el PPC es del OEM. No escribimos en el ED ni modificamos lógica de control del PPC sin el fabricante."},

    {"n": 4, "nombre": "Ensayos",
     "doc": "Registros de campo, bitácoras y evidencias",
     "acept": "Datos completos y válidos",
     "estado": "CUBIERTO",
     "somos": "Ejecución de ensayos con la cadena completa: SATEC PM180/EM235 (medición 0,2S, frecuencia de alta resolución) + Kronos (UTC por GPS, IRIG-B/NTP/PTP) + Orion LX (registro y gateway). La misma cadena sirve para los cuatro SSCC, pero el formato de entrega cambia por servicio: solo CPF produce el CSV t,f,p,po a 1 s hacia __sat2e__; CSF se valida contra la telemetría AGC; CT y CTF contra despacho y curvas P-Q.",
     "fuente": "Skill sscc-medicion-cen",
     "falta": "Requiere ventana de operación y aprobación previa del protocolo. Los TC clase 0,2 ya existen en la planta según el unilineal, así que no se reemplazan."},

    {"n": 5, "nombre": "Informe SSCC",
     "doc": "Resultados, parámetros, curvas y conclusiones",
     "acept": "Sin observaciones internas mayores",
     "estado": "CUBIERTO",
     "somos": "Análisis de resultados, curvas P-Q, parámetros de control (estatismo, banda muerta, rampas, límites) y conclusiones. Precedente directo: PM180 + Expertpower generando reportes regulatorios automáticos para el regulador colombiano (CREG 024/2005).",
     "fuente": "Caso CREG Colombia (matriz SATEC, §5)",
     "falta": "Nada estructural."},

    {"n": 6, "nombre": "Estudio SCR/XR",
     "doc": "Escenarios, modelos, sensibilidad y mínimo estable",
     "acept": "Reproducible y trazable",
     "estado": "PARCIAL",
     "somos": "Modelo de red, cálculo de SCR/XR, sensibilidades y memoria reproducible, ejecutado por la Universidad de Santiago (USACH) como socio técnico de simulación. CONECTA aporta las mediciones de campo y el expediente del CEN.",
     "fuente": "Acuerdo en curso con USACH — nivel de compromiso: por confirmar",
     "falta": "Confirmar tres cosas antes de ofrecer: (1) que USACH tenga licencia DIgSILENT PowerFactory y/o PSCAD y el equipo para esta entrega; (2) la figura contractual — entidad universitaria, spinoff o personas a honorarios — porque las Bases exigen declarar empresa, actividad y porcentaje de subcontrato; (3) quién entrega los modelos del OEM y las topologías."},

    {"n": 7, "nombre": "Matriz Art. 3-8 e IBR",
     "doc": "Cumplimiento o exención con respaldo OEM",
     "acept": "Expediente completo",
     "estado": "PARCIAL",
     "somos": "Armado de la matriz de cumplimiento del art. 3-8 y gestión documental del expediente, incluida la solicitud de exención del 7.5 del Anexo Técnico IBR si aplica.",
     "fuente": "NTSyCS art. 3-8 + Anexo Técnico IBR",
     "falta": "El respaldo técnico y las declaraciones del fabricante de inversores son del OEM. Sin su carta no hay expediente completo."},

    {"n": 8, "nombre": "Soporte CEN",
     "doc": "Respuestas y versiones corregidas",
     "acept": "Hasta límite ofertado",
     "estado": "CUBIERTO",
     "somos": "Atención de observaciones del Coordinador. Las bases exigen 2 ciclos dentro del precio base.",
     "fuente": "Bases, pág. 4 (Garantía, mantenimiento y soporte)",
     "falta": "Cotizar por separado los ciclos adicionales."},
]

GAPS = [
    {"id": "Gap 8", "tema": "Qnight — potencia reactiva sin recurso primario",
     "base": "Determinar capacidad P-Q; verificar Q nocturna, consumos auxiliares y límites térmicos.",
     "estado": "CUBIERTO", "nota": "Medición y curvas P-Q. Riesgo: si el inversor no trae modo STATCOM nocturno habilitado, es suministro adicional que las bases no mencionan."},
    {"id": "Gap 9", "tema": "CSF-AGC e integración al Despacho Económico",
     "base": "DE03429-26 y DE06777-26. Verificar AGC: consignas, seguimiento, rampas, límites, calidad de señales.",
     "estado": "PARCIAL", "nota": "Medición y gateway sí. La integración al ED del CEN y la lógica del PPC dependen del Mandante y del OEM."},
    {"id": "Gap 10", "tema": "Art. 3-8 NTSyCS (oct-2024)",
     "base": "Matriz de cumplimiento y evidencia de respuesta ante perturbaciones; modelos RMS y EMT.",
     "estado": "PARCIAL", "nota": "La matriz se arma. Los modelos RMS/EMT y su validación requieren simulación y datos del OEM."},
    {"id": "Gap 13", "tema": "Mínimo SCR/XR para operación estable",
     "base": "Calcular SCR y XR, sensibilidades, mínimo compatible y medidas operacionales.",
     "estado": "PARCIAL", "nota": "Vía USACH (modelado en PowerFactory/PSCAD). Condicionado a confirmar licencias, equipo y figura contractual antes de ofrecer."},
    {"id": "Gap 14", "tema": "Aplicabilidad art. 7.5 Anexo Técnico IBR",
     "base": "Determinar aplicabilidad y preparar cumplimiento o solicitud de exención.",
     "estado": "PARCIAL", "nota": "El análisis de aplicabilidad es documental (se puede hacer). El respaldo es del fabricante de inversores."},
]

# --- Qué ve Saturn 2e (dato relevante para esta licitación) ---
SATURN = [
    {"sscc": "CPF", "saturn": "SÍ", "via": "CSV t,f,p,po a 1 s → carpeta __sat2e__/IDENTIFICADOR",
     "nota": "Es el único servicio que Saturn 2e procesa: recibe P, Po y f, y estima estatismo, banda muerta y tiempo de establecimiento."},
    {"sscc": "CSF", "saturn": "NO", "via": "Telemetría AGC: consigna, seguimiento, rampas y calidad de señal",
     "nota": "Saturn 2e no tiene entradas de consigna AGC ni lógica de seguimiento. Este es el servicio que el CEN le exige a Santa Isabel (DE06777-26)."},
    {"sscc": "CT", "saturn": "NO", "via": "Curva P-Q, Q y V",
     "nota": "No mide reactiva ni tensión: sus entradas son potencia activa, setpoint y frecuencia."},
    {"sscc": "CTF", "saturn": "NO", "via": "Reserva y despacho económico",
     "nota": "Se verifica contra el despacho, no con un archivo de frecuencia."},
]
# --- Expediente documental completo (8 docs, verificados en la API del CEN) ---
DOCS = [
    {"doc_id": 251424, "nombre": "SWLD-TOTL-CHL-190MWP-E-DWG-ACSLD-201", "tipo": "Unilineal AC",
     "pag": 2, "que": "Transformador de poder, TC/TP con clase, protecciones, barras 23 kV.",
     "usado": "Leído: aporta T27, TC clase 0,2, protecciones 81O/81U."},
    {"doc_id": 262443, "nombre": "EE-ES-2019-1015-R0 Load Flow PQ Capability", "tipo": "Estudio P-Q (DIgSILENT)",
     "pag": 62, "que": "Modelación de red, flujo de carga, capacidad reactiva y dimensionamiento de banco de condensadores para cumplir el art. 3-8.",
     "usado": "Leído: recomienda banco de ≥13 Mvar + OLTC de 17 pasos. Autor: Estudios Eléctricos."},
    {"doc_id": 344920, "nombre": "EE-EN-2021-1338-RA PPyD PF Santa Isabel", "tipo": "Parámetros Partida/Detención",
     "pag": 31, "que": "Datos de inversores, trafos de bloque, curva de capacidad, ensayos de julio-2021 y medidor utilizado.",
     "usado": "Leído: confirma PPC + SCADA a 1 s; medidor de ensayo Janitza UMG 510 ±0,1 %."},
    {"doc_id": 291318, "nombre": "DE00074-22", "tipo": "Carta CEN — aceptación",
     "pag": 2, "que": "El CEN acepta los parámetros de Potencia Máxima de PFV Santa Isabel.",
     "usado": "Leído: proceso cerrado el 06-ene-2022."},
    {"doc_id": 291319, "nombre": "DE00075-22", "tipo": "Carta CEN — aceptación",
     "pag": 2, "que": "El CEN acepta los parámetros de Mínimo Técnico.",
     "usado": "Leído: proceso cerrado el 06-ene-2022."},
    {"doc_id": 377603, "nombre": "DE02791-23", "tipo": "Carta CEN — aceptación",
     "pag": 3, "que": "El CEN acepta los Parámetros de Partida y Detención.",
     "usado": "Leído: proceso cerrado el 20-jun-2023."},
    {"doc_id": 344918, "nombre": "SWLD-TOTL-CHL-190MWP-E-DWG-PMSLD-4202_R15", "tipo": "Plano de margen",
     "pag": 1, "que": "Sólo rótulos de margen y funciones ANSI; sin contenido técnico propio.",
     "usado": "Leído: no aporta datos."},
    {"doc_id": 344919, "nombre": "SWLD-TOTL-CHL-190MWP-E-DWG-PMSLD-4702-L1_R17", "tipo": "Plano de margen",
     "pag": 1, "que": "Sólo rótulos de margen.",
     "usado": "Leído: no aporta datos."},
]

ACTIVO = {
    "nombre": "PFV Santa Isabel (Central FV Santa Isabel)",
    "propietario": "TSGF SpA",
    "info_id": 1651,
    "mw_api": 158.7,
    "mw_plano": "158,75 MWac",
    "region": "Antofagasta (según cruce previo)",
    "tipo": "Solar fotovoltaica",
    "sscc_registrado": "CSF",
    "docs_expediente": 8,
    "epc": "Sterling & Wilson Solar Pvt. Ltd. (Agencia en Chile)",
    "rev_plano": "R1 — 04.10.2019",
    "trafo_principal": "T27 · 141/176,25 MVA · 220±10×1,5 % / 23 kV · ONAN-ONAF · Z=19 % · YNd11",
    "trafo_inversor": "T1-T18 y T20-T26 de 6,8 MVA 23/0,6-0,6 kV + T19 de 3,4 MVA",
    "inversores": "68,750 MWac @ 50 °C por unidad (nombre de placa)",
    "tc_medicion": "3TT/CC 1600/1A CL:0.2 5VA (bobinado N1) · transformador WINDING-1 CL:0.2 10VA",
    "tc_proteccion": "CL:5P20 15VA · TP 23/0,115 kV CL:0.5 30VA",
    "protecciones": "87L · 81O · 81U · 86 · 79 · 59 · 27 · 67N · 67 · 21N · 21 · 25 · 85C · 85A · 50/51 · 52 · 50BF · 50N/51N",
    "planos": ["SWLD-TOTL-CHL-190MWP-E-DWG-ACSLD-201",
               "SWLD-TOTL-CHL-190MWP-E-DWG-PMSLD-4202_R15",
               "SWLD-TOTL-CHL-190MWP-E-DWG-PMSLD-4702-L1_R17"],
    "marca_medidor": "NO especificada. El plano declara un “Multi Function Meter con puerto RS485 (MFM)” sin marca ni clase",
    "ppc": "EXISTE. Doc 344920 (informe PPyD) declara «datos complementarios del sistema controlador "
           "de planta adquiridos mediante el SCADA de la central, tasa de muestreo de 1 segundo». "
           "Los 3 planos no lo dibujan, pero el informe lo documenta.",
}

DATA = {"expediente": EXPEDIENTE, "entregables": ENTREGABLES, "gaps": GAPS, "activo": ACTIVO,
        "saturn": SATURN, "docs": DOCS}

k = {"CUBIERTO": 0, "PARCIAL": 0, "NO CUBIERTO": 0}
for e in ENTREGABLES:
    k[e["estado"]] = k.get(e["estado"], 0) + 1
DATA["kpi"] = {"cubiertos": k.get("CUBIERTO", 0), "parciales": k.get("PARCIAL", 0),
               "no_cubiertos": k.get("NO CUBIERTO", 0), "total": len(ENTREGABLES)}

j = json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/")

HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Matriz de cumplimiento — Licitación SSCC Central Santa Isabel</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b1020;--card:#111a2e;--card2:#131d34;--line:#1e2a47;--ink:#e6edf7;--mut:#8fa2c0;
--ac:#2563eb;--am:#d97706;--ok:#10b981;--gy:#64748b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,system-ui,sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:1240px;margin:0 auto;padding:32px 24px 80px}
h1{font-size:25px;margin:0 0 6px;letter-spacing:-.4px;font-weight:800}
.sub{color:var(--mut);font-size:13.5px;max-width:900px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:24px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:15px 18px}
.kpi .n{font-family:'IBM Plex Mono',monospace;font-size:25px;font-weight:600;color:#fff}
.kpi .l{font-size:10.5px;color:var(--mut);margin-top:2px;text-transform:uppercase;letter-spacing:.5px}
.kpi.ok{border-color:#255c3a}.kpi.ok .n{color:#7ddca8}
.kpi.am{border-color:#5c431f}.kpi.am .n{color:#e0b073}
.kpi.gy{border-color:#334155}.kpi.gy .n{color:#94a3b8}
h2{font-size:15.5px;margin:34px 0 6px;font-weight:700;letter-spacing:-.2px}
h2 span{color:var(--ac);font-weight:500;font-size:12.5px}
.lead{color:var(--mut);font-size:12.5px;margin-bottom:12px;max-width:900px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;margin-bottom:14px}
.eh{padding:14px 18px;display:grid;grid-template-columns:42px 1fr 130px;gap:14px;align-items:center;
border-bottom:1px solid var(--line);background:var(--card2)}
.eh .num{font-family:'IBM Plex Mono',monospace;font-size:20px;font-weight:600;color:var(--ac);text-align:center}
.eh .nm{font-weight:700;font-size:14.5px;color:#fff}
.eh .dc{font-size:11.5px;color:var(--mut);margin-top:2px}
.badge{font-size:10px;font-weight:700;padding:5px 10px;border-radius:100px;text-align:center;
letter-spacing:.4px;text-transform:uppercase;white-space:nowrap}
.b-ok{background:#16301f;border:1px solid #255c3a;color:#7ddca8}
.b-am{background:#2a1f10;border:1px solid #5c431f;color:#e0b073}
.b-no{background:#1e2433;border:1px solid #334155;color:#94a3b8}
.er{padding:14px 18px;display:grid;grid-template-columns:1fr 1fr;gap:20px}
@media(max-width:900px){.er{grid-template-columns:1fr}.eh{grid-template-columns:36px 1fr;row-gap:8px}}
.lbl{font-size:9.5px;text-transform:uppercase;letter-spacing:.6px;color:var(--mut);font-weight:600;margin-bottom:4px}
.txt{font-size:12.5px}
.falt{color:#e0c9a8}
.falt .lbl{color:#b98a4a}
.src{font-size:10.5px;color:#5f7194;font-style:italic;margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:12.5px;background:var(--card);border-radius:14px;overflow:hidden;border:1px solid var(--line)}
th{text-align:left;padding:8px 10px;font-size:9.5px;text-transform:uppercase;letter-spacing:.4px;
color:var(--mut);background:var(--card2);border-bottom:1px solid var(--line);font-weight:600}
td{padding:8px 10px;border-bottom:1px solid rgba(30,42,71,.55);vertical-align:top}
tr:last-child td{border-bottom:none}
.mono{font-family:'IBM Plex Mono',monospace;font-size:11.5px}
.act{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin-bottom:14px}
.f{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}
.f .k{font-size:9.5px;text-transform:uppercase;letter-spacing:.5px;color:var(--mut);font-weight:600}
.f .v{font-size:13px;font-weight:600;color:#fff;margin-top:2px}
.f .v.mono{font-family:'IBM Plex Mono',monospace;font-size:12.5px}
.note{background:#1a1408;border:1px solid #5c431f;border-radius:14px;padding:14px 18px;font-size:12.5px;color:#e0c9a8;margin:18px 0}
.note b{color:var(--am)}
.note.blue{background:#0f1a2e;border-color:#2d4a8a;color:#a8bde0}
.note.blue b{color:#9dc0ff}
.foot{margin-top:36px;border-top:1px solid var(--line);padding-top:15px;color:#5f7194;font-size:11.5px;line-height:1.85}
</style></head><body><div class="wrap">

<h1>Matriz de cumplimiento — Licitación SSCC Central Santa Isabel</h1>
<div class="sub">Cruce de los 8 entregables exigidos en las Bases (Rev 0, 7 págs.) contra la capacidad real de CONECTA,
anclado en el expediente del Coordinador de la central. Cada fila declara qué cubrimos, con qué fuente, y qué falta.</div>

<div class="kpis" id="kpis"></div>

<h2>Ficha del activo <span>— verificado en InfoTecnica y en los planos</span></h2>
<div class="act" id="activo"></div>

<h2>Datos técnicos leídos del unilineal <span>— ACSLD-201, revisión R1</span></h2>
<div class="lead">Extraídos del texto del plano, no interpretados desde una imagen. El unilineal declara el transformador de poder,
los de inversor, los TC con su clase y las funciones de protección.</div>
<div id="tecnicos" style="display:grid;gap:8px;margin-bottom:8px"></div>

<h2>Qué ve Saturn 2e y qué no <span>— decide a quién le sirve el incumbente</span></h2>
<div class="lead">Saturn 2e (Estudios Eléctricos, hoy de Electric Power Engineers) es producto, no plataforma del CEN. Sus entradas
declaradas son potencia activa, consigna y frecuencia: sirve para CPF y para nada más. Sobre las 60+ unidades que el CEN monitorea con él,
el servicio que se verifica en esta planta no está cubierto.</div>
<table id="saturn"><thead><tr><th style="width:64px">SSCC</th><th style="width:74px">Saturn 2e</th><th>Vía de entrega real</th><th>Nota</th></tr></thead><tbody></tbody></table>

<h2>Los 8 entregables exigidos <span>— estado de cobertura</span></h2>
<div class="lead">«Cubierto» = lo ejecutamos íntegramente. «Parcial» = hacemos una parte y el resto depende del Mandante, del OEM o del CEN.
«No cubierto» = no tenemos capacidad propia; hay que excluirlo o sumar un socio.</div>
<div id="entregables"></div>

<h2>Los 5 gaps que el CEN ya observó <span>— Gap 8, 9, 10, 13 y 14</span></h2>
<div class="lead">Estas bases no nacen de un interés genérico: nacen de observaciones concretas del Coordinador sobre Santa Isabel.
El expediente lo confirma carta por carta.</div>
<table id="gaps"><thead><tr><th style="width:74px">Gap</th><th>Tema</th><th>Qué exige la base</th><th style="width:96px">Cobertura</th><th>Nota</th></tr></thead><tbody></tbody></table>

<h2>Expediente del Coordinador <span>— cartas de TSGF SpA</span></h2>
<table id="expediente"><thead><tr><th style="width:92px">Carta</th><th style="width:80px">Fecha</th><th style="width:70px">Tipo</th><th>Materia</th><th style="width:54px">Gap</th></tr></thead><tbody></tbody></table>

<h2>Expediente técnico <span>— los 8 documentos del Coordinador, leídos</span></h2>
<div class="lead">Es la diferencia entre proponer y saber. Cada documento se leyó por capa de texto (no por imagen)
y se declara qué aporta y si se usó en esta matriz.</div>
<table id="docs"><thead><tr><th style="width:78px">Doc</th><th>Documento</th><th style="width:150px">Tipo</th><th style="width:44px">Págs.</th><th>Qué contiene</th><th style="width:230px">Uso en la matriz</th></tr></thead><tbody></tbody></table>

<div class="note"><b>Riesgo que la matriz expone:</b> ya no queda ningún entregable sin cubrir, pero el modelado (Entregable 6 y la parte
de modelos RMS/EMT del Gap 10) descansa en un tercero cuyo compromiso todavía no está cerrado. Las Bases exigen declarar
subcontratos con empresa, actividad y porcentaje — y declaran inadmisible una oferta que «condicione el cumplimiento normativo».
Ofrecer SCR/XR sin la confirmación escrita de USACH es exactamente el riesgo que esas bases penalizan.</div>

<div class="note"><b>Las tres confirmaciones que desbloquean el Entregable 6</b> — todas antes de firmar la oferta:
(1) licencia vigente de DIgSILENT PowerFactory y/o PSCAD y equipo asignado con nombre;
(2) la figura contractual con USACH (entidad, spinoff o personas a honorarios) y su porcentaje del contrato;
(3) quién entrega los modelos del fabricante y las topologías de red.</div>

<div class="note blue"><b>Dos preguntas que valen plata</b> y que conviene resolver por escrito antes de fijar el precio:
(1) ¿el soporte del OEM de inversores y PPC lo gestiona y costea el Mandante?;
(2) ¿el Mandante entrega los modelos validados en DIgSILENT/PowerFactory o PSCAD, o hay que modelar desde cero?
Con «no» en ambas, el alcance se duplica.</div>

<div class="foot" id="foot"></div>
</div>

<script>
const DATA = __DATA__;
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const k = DATA.kpi;

document.getElementById('kpis').innerHTML = [
  {n:k.total, l:'entregables exigidos', c:''},
  {n:k.cubiertos, l:'cubiertos por CONECTA', c:'ok'},
  {n:k.parciales, l:'parciales / dependen de terceros', c:'am'},
  {n:k.no_cubiertos, l:'no cubiertos', c:'gy'},
  {n:DATA.gaps.length, l:'gaps observados por el CEN', c:''},
  {n:DATA.expediente.length, l:'cartas en el expediente', c:''}
].map(x=>`<div class="kpi ${x.c}"><div class="n">${x.n}</div><div class="l">${x.l}</div></div>`).join('');

const A = DATA.activo;
document.getElementById('activo').innerHTML = [
  ['Planta', A.nombre, ''],
  ['Propietario', A.propietario, ''],
  ['ID InfoTecnica', String(A.info_id), 'mono'],
  ['MW (API)', A.mw_api.toLocaleString('es-CL')+' MW', 'mono'],
  ['Potencia en plano', A.mw_plano, 'mono'],
  ['EPC', A.epc, ''],
  ['Región', A.region, ''],
  ['SSCC registrado', A.sscc_registrado, ''],
  ['Docs en expediente', String(A.docs_expediente), 'mono'],
  ['Medidor', A.marca_medidor, ''],
  ['PPC', A.ppc, '']
].map(([k2,v2,c])=>`<div class="f"><div class="k">${k2}</div><div class="v ${c}">${esc(v2)}</div></div>`).join('');

// --- Datos técnicos extraídos de los planos ---
const T = [
  ['Revisión del unilineal', A.rev_plano, 'Los planos son de 2019: verificar contra el estado actual de la planta.'],
  ['Transformador principal', A.trafo_principal, 'T27 — el único punto de conexión a 220 kV.'],
  ['Transformadores de inversor', A.trafo_inversor, '26 unidades en total.'],
  ['Inversores', A.inversores, '26 inversores × 68,75 MWac no suman 158,75; el nombre de placa es por bloque, no por unidad individual.'],
  ['TC de medición', A.tc_medicion, 'La infraestructura clase 0,2 que exige la NTSSCC YA EXISTE: el medidor se agrega sin cambiar TC.'],
  ['TC de protección y TP', A.tc_proteccion, ''],
  ['Protecciones', A.protecciones, 'Incluye 81O/81U, coherente con la carta DE07762-25 del CEN.'],
];
document.getElementById('tecnicos').innerHTML = T.map(([k2,v2,n])=>`
  <div class="card" style="margin:0">
    <div class="er" style="padding:11px 16px;grid-template-columns:210px 1fr">
      <div><div class="lbl">${k2}</div></div>
      <div><div class="txt">${esc(v2)}</div>${n?`<div class="src">${esc(n)}</div>`:''}</div>
    </div>
  </div>`).join('');

const cls = e => e==='CUBIERTO'?'b-ok':(e==='PARCIAL'?'b-am':'b-no');
document.getElementById('entregables').innerHTML = DATA.entregables.map(e=>`
  <div class="card">
    <div class="eh">
      <div class="num">${e.n}</div>
      <div><div class="nm">${esc(e.nombre)}</div><div class="dc">${esc(e.doc)} · aceptación: ${esc(e.acept)}</div></div>
      <div><span class="badge ${cls(e.estado)}">${esc(e.estado)}</span></div>
    </div>
    <div class="er">
      <div><div class="lbl">Qué hace CONECTA</div><div class="txt">${esc(e.somos)}</div>
        <div class="src">Fuente: ${esc(e.fuente)}</div></div>
      <div class="falt"><div class="lbl">Qué falta / depende de terceros</div><div class="txt">${esc(e.falta)}</div></div>
    </div>
  </div>`).join('');

document.querySelector('#gaps tbody').innerHTML = DATA.gaps.map(g=>`
  <tr><td class="mono">${esc(g.id)}</td><td><b>${esc(g.tema)}</b></td><td>${esc(g.base)}</td>
  <td><span class="badge ${cls(g.estado)}">${esc(g.estado)}</span></td><td style="font-size:12px">${esc(g.nota)}</td></tr>`).join('');

const marcaSaturn = s => s==='SÍ' ? '<span class="badge b-ok">SÍ</span>' : '<span class="badge b-no">NO</span>';
document.querySelector('#saturn tbody').innerHTML = DATA.saturn.map(s=>`
  <tr><td><b class="mono">${esc(s.sscc)}</b></td><td>${marcaSaturn(s.saturn)}</td>
  <td>${esc(s.via)}</td><td style="font-size:12px">${esc(s.nota)}</td></tr>`).join('');

document.querySelector('#expediente tbody').innerHTML = DATA.expediente.map(c=>`
  <tr><td class="mono">${esc(c.corr)}</td><td class="mono">${esc(c.fecha)}</td><td>${esc(c.tipo)}</td>
  <td>${esc(c.materia)}<div class="src">${esc(c.relevancia)}</div></td>
  <td class="mono">${esc(c.gap)}</td></tr>`).join('');

document.querySelector('#docs tbody').innerHTML = DATA.docs.map(d=>`
  <tr><td class="mono">${esc(d.doc_id)}</td><td class="mono" style="font-size:11px">${esc(d.nombre)}</td>
  <td>${esc(d.tipo)}</td><td class="mono" style="text-align:right">${esc(d.pag)}</td>
  <td style="font-size:12px">${esc(d.que)}</td><td style="font-size:12px">${esc(d.usado)}</td></tr>`).join('');

document.getElementById('foot').innerHTML =
 `Fuentes: Bases de Licitación SSCC Central Santa Isabel Rev 0 (7 págs., leídas íntegras) · corpus de 2.356 cartas SSCC del CEN · `+
 `ficha InfoTecnica de la central (id 1651) · <b>los 3 planos del expediente, leídos por capa de texto</b> `+
 `(ACSLD-201 con 29.836 caracteres extraídos; PMS-4202 y PMS-4702 sólo contienen rótulos de margen) · `+
 `skills sscc-medicion-cen y novatech-products · matriz SATEC.<br>`+
 `El unilineal es de 2019 (rev. R1). La planta pudo cambiar desde entonces: los datos de placa se citan como están en el plano, `+
 `no como estado verificado hoy.<br>`+
 `Uso interno CONECTA.`;
</script></body></html>"""

dest = out_path("matriz.html")
open(dest, "w").write(HTML.replace("__DATA__", j))
print("OK ->", dest)
print("entregables:", DATA["kpi"])
print("gaps:", len(GAPS), "| cartas:", len(EXPEDIENTE))
