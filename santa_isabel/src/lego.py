#!/usr/bin/env python3
"""Catálogo LEGO de Servicios Complementarios — piezas y sets.

Cada PIEZA es una unidad de trabajo que se puede contratar sola. Cada SET es una
combinación que se vende junta porque comparten diagnóstico y ventana de ensayo.

REGLA DE HONESTIDAD: cada pieza declara su base de evidencia con un sello.
    MEDIDO     hay carta del Coordinador o registro del balance que lo respalda,
               y se cita el correlativo o el archivo
    DEL_CLIENTE hay expediente del Mandante (bases, informes) que lo respalda
    SUPUESTO   es criterio de CONECTA, no dato verificable

Nada entra sin sello. Si una pieza no tiene respaldo, no existe en el catálogo.

Fuentes medidas:
  - cartas_cen_full_20261029.json: 13.915 cartas, 2.619 SSCC, 206 empresas
  - cpf_no_verificable_sep2026.json: 48 unidades No Verificable (20 el mes completo)
  - padron_dolor_sscc.json: 238 empresas con dolor clasificado
  - Bases Licitación SSCC Santa Isabel Rev 0 (formato y alcance de servicio)

Uso: python lego.py → data/lego_sscc.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

# --------------------------------------------------------------------------- #
# PIEZAS. Campos:
#   id, nombre, familia, servicio
#   exige      qué pide el Coordinador (o la norma), en una frase
#   evidencia  qué cierra la pieza: el entregable que la da por buena
#   equipo     qué se necesita para ejecutarla
#   falla      el modo de falla real y repetido
#   base       sello + cifra medida + fuente
#   bloquea    qué otro servicio queda inhabilitado si esta pieza no existe
# --------------------------------------------------------------------------- #
PIEZAS = [
    # ---------- familia 1: instrumentación y dato -------------------------
    {
        "id": "P01", "nombre": "Punto de medida con resolución de 1 s",
        "familia": "Instrumentación y dato", "servicio": "Todos",
        "exige": "Registro de tensión, frecuencia y potencia activa/reactiva con "
                 "resolución de 1 segundo y estampa de tiempo UTC.",
        "evidencia": "Serie de 1 s validada contra el reloj del Coordinador, con "
                     "cobertura ≥95 % del periodo.",
        "equipo": "Medidor Clase A con registro P/f (SATEC PM180 o equivalente). "
                  "No sirve el medidor de facturación.",
        "falla": "El medidor de facturación (ION, SICAM, SEL) no genera el registro "
                 "de 1 s. La planta tiene medidor, y aun así no puede demostrar nada.",
        "base": "MEDIDO. 2.619 cartas SSCC; el registro P/f aparece en el art. 1-9 "
                "NTSSCC. Caso: el plano de Quillagua II declara el SICAM "
                "«sólo para medición interna, sin envío de información al CEN».",
        "bloquea": "CPF, CSF, CTF, control de tensión y desempeño: todo queda "
                   "«No Verificable» sin este dato.",
    },
    {
        "id": "P02", "nombre": "Canal PMU → PDC operativo",
        "familia": "Instrumentación y dato", "servicio": "PMU / WAM",
        "exige": "Los sincrofasores de los puntos instruidos tienen que llegar al "
                 "concentrador y al Coordinador.",
        "evidencia": "Fasores recibidos en el PDC y en el Centro de Control, "
                     "con marca de tiempo común.",
        "equipo": "PMU + enlace de comunicaciones + configuración del PDC. "
                  "El PDC no lo fabrica SATEC: es de terceros o del Coordinador.",
        "falla": "La PMU está INSTALADA en terreno y el enlace no funciona. El "
                 "activo existe, el servicio no.",
        "base": "MEDIDO. DE02883-26 declara las PMU «instaladas físicamente en "
                "terreno»; DE07291-26 atribuye el atraso a la migración de enlaces "
                "ENEA y reprograma a diciembre 2026; DE05315-26 es circular por "
                "incumplimiento. 131 empresas con dolor PMU en el padrón.",
        "bloquea": "WAM y cualquier exigencia fasorial del art. 3-8.",
    },
    {
        "id": "P03", "nombre": "Sincronismo (PTP / IRIG-B) de planta a Coordinador",
        "familia": "Instrumentación y dato", "servicio": "Todos",
        "exige": "Marca de tiempo común entre la planta y el Coordinador para que "
                 "un ensayo sea reproducible.",
        "evidencia": "Deriva medida entre relojes por debajo de la tolerancia del "
                     "protocolo, documentada.",
        "equipo": "Reloj GPS con PTP IEEE 1588 e IRIG-B (NovaTech Kronos o "
                  "equivalente), con salida a todos los IED.",
        "falla": "Se ensaya con el reloj del PC o con NTP de planta. El Coordinador "
                 "observa el registro porque no es reproducible.",
        "base": "SUPUESTO técnico: el sincronismo es requisito de todo protocolo "
                "fasorial (C37.118) y de la verificación de lazo cerrado. No hay "
                "carta que lo cite explícitamente; se declara como criterio.",
        "bloquea": "PMU, AGC y pruebas de respuesta dinámica.",
    },
    {
        "id": "P04", "nombre": "Inventario de TT/CC y clase de exactitud",
        "familia": "Instrumentación y dato", "servicio": "Todos",
        "exige": "Los transformadores de medida del punto de conexión tienen que "
                 "sostener la clase de exactitud que el servicio exige.",
        "evidencia": "Inventario plano por plano con razón, clase y carga, "
                     "verificado en terreno.",
        "equipo": "No requiere compra si los TT/CC existentes sirven; si no, "
                  "instalación y esto cambia el alcance.",
        "falla": "Se oferta sin mirar el TC y aparece la sorpresa en el ensayo: "
                 "clase 0,5 o 5 A donde se necesitaba 0,2.",
        "base": "SUPUESTO de dimensionamiento. En el expediente de Santa Isabel "
                "el plano ACSLD-201 declara TC/TP clase 0,2 · 1600/1 A.",
        "bloquea": "Validez de cualquier medición de facturación o de servicio.",
    },
    # ---------- familia 2: servicios de frecuencia -------------------------
    {
        "id": "P05", "nombre": "Control Primario de Frecuencia (CPF)",
        "familia": "Servicios de frecuencia", "servicio": "CPF",
        "exige": "Respuesta automática ante desviación de frecuencia, con estatismo "
                 "y banda muerta declarados y demostrables.",
        "evidencia": "Registro de la respuesta en frecuencia con resolución de "
                     "4 decimales de Hz por ciclo.",
        "equipo": "Registro P/f de alta resolución (P01) y ajuste del gobernador "
                  "o del control del inversor.",
        "falla": "El desempeño se fija en 0 % porque no hay señales para evaluarlo, "
                 "y el Coordinador lo registra hora por hora.",
        "base": "MEDIDO. 264 cartas nombran CPF. En el balance definitivo de "
                "septiembre 2026 hay 48 unidades con CPF «No Verificable», de las "
                "cuales 20 durante las 720 h del mes.",
        "bloquea": "La remuneración por CPF completa del periodo.",
    },
    {
        "id": "P06", "nombre": "Control Secundario y AGC",
        "familia": "Servicios de frecuencia", "servicio": "CSF/AGC",
        "exige": "Integración al AGC: consigna, seguimiento, rampas, límites, "
                 "disponibilidad y calidad de señal.",
        "evidencia": "Prueba en lazo cerrado con registro de consigna y respuesta "
                     "sincronizados.",
        "equipo": "RTU o pasarela con DNP3 al SITR y registro de consigna "
                  "(NovaTech Orion o equivalente) + sincronismo.",
        "falla": "El lazo cerrado no es demostrable porque la consigna y la "
                 "respuesta no comparten marca de tiempo.",
        "base": "MEDIDO. 134 cartas nombran CSF/AGC. Requiere además certificado de "
                "disponibilidad (99,95 %) que tiene vencimiento propio.",
        "bloquea": "Habilitación del servicio y su certificado de disponibilidad.",
    },
    {
        "id": "P07", "nombre": "Control Terciario de Frecuencia (CTF)",
        "familia": "Servicios de frecuencia", "servicio": "CTF",
        "exige": "Reserva de contención y su disponibilidad declarada.",
        "evidencia": "Informe de verificación de CTF aceptado.",
        "equipo": "El mismo canal y registro que CSF, con la reserva declarada "
                  "por banda.",
        "falla": "Se declara reserva que no se puede demostrar por banda horaria.",
        "base": "MEDIDO. 287 cartas nombran CTF: es el segundo tema técnico más "
                "frecuente después de control de tensión.",
        "bloquea": "Remuneración de la reserva terciaria.",
    },
    {
        "id": "P08", "nombre": "Protocolos de verificación (redacción y aprobación)",
        "familia": "Servicios de frecuencia", "servicio": "Todos",
        "exige": "Protocolo aprobado por el Coordinador ANTES de ejecutar el ensayo.",
        "evidencia": "Carta de aprobación de protocolo, con las observaciones "
                     "cerradas.",
        "equipo": "No requiere hardware: es trabajo de ingeniería y redacción "
                  "con criterio de aceptación declarado.",
        "falla": "Se ensaya con un protocolo observado. El ensayo se repite completo "
                 "y la ventana se pierde.",
        "base": "MEDIDO. 500 cartas del corpus son sobre protocolos de verificación: "
                "es la fase más documentada del proceso.",
        "bloquea": "Cualquier ensayo posterior.",
    },
    # ---------- familia 3: control de tensión ------------------------------
    {
        "id": "P09", "nombre": "Control de tensión y potencia reactiva",
        "familia": "Control de tensión", "servicio": "Control de tensión",
        "exige": "Capacidad P-Q en los puntos y tensiones exigidos, con curvas y "
                 "justificación de límites.",
        "evidencia": "Curvas P-Q medidas y coincidentes con el modelo, más el "
                     "informe aceptado sin observaciones.",
        "equipo": "Medición de Q en el punto de conexión (P01) y el estudio de "
                  "capacidad P-Q.",
        "falla": "El informe vuelve con observaciones y hay que rehacer las pruebas "
                 "con otro proveedor. Es el frente que más se atasca.",
        "base": "MEDIDO. 462 cartas nombran control de tensión: es el tema técnico "
                "Nº1 del corpus, con 105 empresas. DE08679-26 muestra a un "
                "coordinado perdiendo al consultor que hizo las pruebas originales.",
        "bloquea": "Remuneración por control de tensión.",
    },
    {
        "id": "P10", "nombre": "Qnight: reactiva sin recurso primario",
        "familia": "Control de tensión", "servicio": "Control de tensión",
        "exige": "Demostrar la prestación de reactiva en ausencia del recurso "
                 "primario, incluidos consumos auxiliares y límites térmicos.",
        "evidencia": "Registro nocturno de Q con el recurso detenido.",
        "equipo": "Medidor alimentado del lado sin recurso (auxiliares o banco), "
                  "capaz de registrar de noche.",
        "falla": "La medición está del lado de generación y no ve nada de noche: "
                 "la franja se factura a ciegas o no se factura.",
        "base": "MEDIDO. El Gap 8 del expediente de Santa Isabel pide justamente "
                "esto; en el corpus la reactiva aparece en las 462 cartas de "
                "control de tensión.",
        "bloquea": "La componente nocturna del servicio de tensión.",
    },
    {
        "id": "P11", "nombre": "Estudio SCR / X_R y estabilidad",
        "familia": "Control de tensión", "servicio": "Estabilidad",
        "exige": "Calcular el SCR y X_R en el punto de evaluación y fijar el mínimo "
                 "compatible con operación estable.",
        "evidencia": "Estudio reproducible con archivos nativos y validación del "
                     "ángulo observado.",
        "equipo": "Equivalente de red + PMU para contrastar el ángulo real "
                  "(no se mide el SCR: se calcula y se valida).",
        "falla": "Se entrega un estudio que no se puede reproducir, o que no "
                 "explica la inestabilidad observada en terreno.",
        "base": "DEL_CLIENTE. Sale de las Bases de Santa Isabel (entregable 6). "
                "NO aparece en las 2.619 cartas SSCC: es requisito de expediente, "
                "no un trámite por carta.",
        "bloquea": "El techo de servicio que la planta puede vender.",
    },
    # ---------- familia 4: normativa y modelos ----------------------------
    {
        "id": "P12", "nombre": "Anexo Técnico IBR — art. 7-5 (aplicación o exención)",
        "familia": "Normativa y modelos", "servicio": "IBR",
        "exige": "Determinar si aplica el art. 7-5 del Anexo Técnico IBR y preparar "
                 "cumplimiento o solicitud de exención fundada.",
        "evidencia": "Expediente completo: aplicabilidad, respaldo del fabricante y "
                     "respuesta del Coordinador.",
        "equipo": "Declaración del OEM + medición de la respuesta real para "
                  "contrastar el modelo.",
        "falla": "Se responde sin el respaldo del fabricante y el Coordinador "
                 "vuelve a pedir antecedentes.",
        "base": "MEDIDO. 25 cartas nombran el art. 7-5 y 13 mencionan IBR. Es el "
                "trámite normativo con más actividad real después de los servicios.",
        "bloquea": "La aceptación del modelo del inversor.",
    },
    {
        "id": "P13", "nombre": "Artículo 3-8 NTSyCS",
        "familia": "Normativa y modelos", "servicio": "Respuesta dinámica",
        "exige": "Matriz de cumplimiento del art. 3-8 y evidencia de respuesta "
                 "ante perturbaciones.",
        "evidencia": "Matriz con evidencia de perturbación real, no simulación.",
        "equipo": "PMU en el punto de conexión para capturar perturbaciones.",
        "falla": "Se llena la matriz con simulación. Sin registro real, no sostiene "
                 "una revisión.",
        "base": "DEL_CLIENTE. El art. 3-8 NO aparece en ninguna de las 2.619 cartas "
                "SSCC: es requisito de expediente del Mandante, no un trámite que "
                "el Coordinador esté tramitando por carta con estas empresas.",
        "bloquea": "La habilitación de servicios dinámicos.",
    },
    {
        "id": "P14", "nombre": "Modelos RMS y EMT validados",
        "familia": "Normativa y modelos", "servicio": "Todos",
        "exige": "Modelos del fabricante coherentes con el comportamiento medido.",
        "evidencia": "Validación modelo contra registro de ensayo, con desviación "
                     "cuantificada.",
        "equipo": "Modelos del OEM + registros de la PMU. CONECTA no es el "
                  "fabricante: coordina y verifica.",
        "falla": "El modelo dice una cosa y la planta hace otra. Cuando se pregunta, "
                 "nadie tiene el modelo validado.",
        "base": "MEDIDO. 2 cartas mencionan modelos explícitamente; el resto del "
                "peso viene de que los gaps 10 y 14 del expediente dependen de él.",
        "bloquea": "Art. 3-8, IBR y el estudio SCR/X_R.",
    },
    # ---------- familia 5: integración y comunicaciones -------------------
    {
        "id": "P15", "nombre": "Integración SCADA / RTU con el Coordinador",
        "familia": "Integración y comunicaciones", "servicio": "Todos",
        "exige": "Señales de tiempo real publicadas al SITR, con calidad y "
                 "disponibilidad declaradas.",
        "evidencia": "Señales recibidas en el Coordinador, con disponibilidad "
                     "medida en el periodo.",
        "equipo": "RTU o pasarela redundante + enlace + configuración del Centro "
                  "de Control.",
        "falla": "La integración depende de terceros (telco, Centro de Control) y "
                 "nadie es dueño del cierre.",
        "base": "MEDIDO. 98 cartas son por atraso o reprogramación, y 53 empresas "
                "aparecen en ellas: el atraso no es excepcional, es el patrón.",
        "bloquea": "Todos los servicios.",
    },
    {
        "id": "P16", "nombre": "EDAG / ROCOF y esquemas de deslastre",
        "familia": "Integración y comunicaciones", "servicio": "EDAG",
        "exige": "Antecedentes técnicos de relés con función ROCOF y coordinación "
                 "del esquema de defensa.",
        "evidencia": "Inventario de funciones realmente habilitadas + coordinación "
                     "aceptada.",
        "equipo": "Acceso a la red de protecciones y lectura de ajustes por "
                  "protocolo. No requiere comprar relés si ya existen.",
        "falla": "Se responde con la hoja del fabricante en vez del ajuste real "
                 "cargado en el relé.",
        "base": "MEDIDO. 51 cartas. DE05854-26 pide antecedentes; DE07975-26 y "
                "DE07976-26 son las respuestas de los coordinados.",
        "bloquea": "El plan de defensa del sistema.",
    },
]

# --------------------------------------------------------------------------- #
# SETS: combinaciones que se venden juntas porque comparten diagnóstico y ventana
# --------------------------------------------------------------------------- #
SETS = [
    {
        "id": "S1", "nombre": "Arranque SSCC",
        "para": "Instalación que nunca verificó nada y quiere saber dónde está.",
        "piezas": ["P04", "P01", "P08"],
        "comparte": "Un solo levantamiento y un solo inventario de planos.",
        "salida": "Diagnóstico con brechas priorizadas y ruta de cierre.",
    },
    {
        "id": "S2", "nombre": "Desbloqueo No Verificable",
        "para": "Unidad que figura con desempeño 0 % porque no hay señales.",
        "piezas": ["P01", "P02", "P15"],
        "comparte": "El mismo canal resuelve las tres: registro, enlace y publicación.",
        "salida": "De «No Verificable» a evaluable. Es el set con más urgencia.",
        "base": "MEDIDO: 20 unidades con las 720 h del mes sin verificar (balance "
                "sept-2026).",
    },
    {
        "id": "S3", "nombre": "Frecuencia completa",
        "para": "Planta que quiere prestar CPF, CSF y CTF.",
        "piezas": ["P05", "P06", "P07", "P01", "P03"],
        "comparte": "Los tres servicios usan el mismo registro y el mismo reloj.",
        "salida": "Los tres servicios habilitados con certificado de disponibilidad.",
    },
    {
        "id": "S4", "nombre": "Tensión y reactiva",
        "para": "Planta renovable con informe observado o con la franja nocturna sin facturar.",
        "piezas": ["P09", "P10", "P01"],
        "comparte": "Una campaña de medición sirve para el informe diurno y el Qnight.",
        "salida": "Informe sin observaciones y prestación nocturna demostrable.",
    },
    {
        "id": "S5", "nombre": "Expediente normativo",
        "para": "Planta que necesita cerrar IBR, art. 3-8, modelos y estabilidad.",
        "piezas": ["P12", "P13", "P14", "P11", "P02"],
        "comparte": "Todo depende del modelo validado contra registro real.",
        "salida": "Expediente completo sin volver a pedir antecedentes.",
    },
    {
        "id": "S7", "nombre": "Plan de defensa (EDAG / ROCOF)",
        "para": "Planta requerida por el esquema de deslastre del sistema.",
        "piezas": ["P16", "P15"],
        "comparte": "El acceso a la red de protecciones sirve para inventario y "
                    "para coordinación.",
        "salida": "Expediente EDAG/ROCOF aceptado.",
        "base": "MEDIDO: 51 cartas del corpus; DE05854-26 pide los antecedentes.",
    },
    {
        "id": "S6", "nombre": "Venta de SSCC (set completo)",
        "para": "Cliente que quiere cobrar todos los servicios a los que puede optar.",
        "piezas": ["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08",
                   "P09", "P10", "P15"],
        "comparte": "Una sola arquitectura, una sola campaña de ensayos, un solo "
                    "expediente.",
        "salida": "Todos los servicios habilitados y verificables.",
    },
]

DATA = {"piezas": PIEZAS, "sets": SETS}

out = data_path("lego_sscc.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)
print("OK ->", out)
print(f"{len(PIEZAS)} piezas · {len(SETS)} sets")

familias = {}
for p in PIEZAS:
    familias.setdefault(p["familia"], []).append(p)
for fam, ps in familias.items():
    print(f"\n  {fam} ({len(ps)})")
    for p in ps:
        print(f"    {p['id']}  {p['nombre']}")

ids = {p["id"] for p in PIEZAS}
for s in SETS:
    faltan = [x for x in s["piezas"] if x not in ids]
    if faltan:
        print(f"  ERROR set {s['id']} referencia piezas inexistentes: {faltan}")
