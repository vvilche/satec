#!/usr/bin/env python3
"""Set de licitación SSCC — ContourGlobal Chile.

FORMATO: las Bases de Licitación SSCC de Santa Isabel Rev 0 (fases, entregables,
criterios de aceptación, evaluación, condiciones administrativas).
CONTENIDO: los tres frentes abiertos reales de ContourGlobal, leídos de sus
propias cartas al Coordinador.

    Frente 1  PMU → PDC    equipos instalados, sin canal. Reprogramado dic-2026.
    Frente 2  Control de Tensión  CEN devolvió observaciones; perdieron al consultor.
    Frente 3  EDAG / ROCOF  reprogramado nov-dic 2026.

El argumento NO es "compre medidores": es que los equipos ya están y lo que falta
es la última milla. SATEC y Orion aparecen donde aportan, no como el centro.

Fuentes: teardown ContourGlobal (13.915 cartas al 28-oct-2026) + las cartas
citadas + costos_hardware.json + cotizacion.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

UF_HOY = 41237.01
UF_USD = 40.0

CTX = {
    "documento": "Licitación de Servicios Complementarios",
    "subtitulo": "Cierre de los tres frentes abiertos",
    "codigo": "CT-CG-SSCC-LIC-001",
    "revision": "A",
    "fecha": "30 de octubre de 2026",
    "mandante": "ContourGlobal Chile",
    "bases": "Estructura de Bases de Licitación SSCC (formato de referencia, Rev 0)",
    "oferente": "CONECTA Ingeniería S.A.",
    "activos": "PFV Nuevo Quillagua I y II (NUP 4364 / 4637) · PFV + BESS Víctor Jara (NUP 2139e2)",
    "centro_control": "ENORCHILE S.A.",
}

# --------------------------------------------------------------------------- #
# 1. Los tres frentes. Datos duros de las cartas, con su correlativo.
# --------------------------------------------------------------------------- #
FRENTES = [
    {
        "id": "Frente 1",
        "nombre": "PMU → PDC: la última milla",
        "estado": "Equipos instalados, sin canal operativo. Reprogramado a diciembre 2026.",
        "evidencia": "DE02883-26 (19-mar-2026) declara las PMU «instaladas físicamente en terreno» "
                     "y promete operación en mayo 2026. DE07291-26 (28-ago-2026) atribuye el atraso a "
                     "la migración de enlaces ENEA ejecutada por Movistar y reprograma a diciembre "
                     "2026. DE05315-26 (21-ago-2026) es circular por incumplimiento.",
        "causa": "Integración y terceros: enlace ENEA/Movistar y configuración con el Centro de Control Enor.",
        "no_es": "No es falta de equipos. Los cuatro puntos de monitoreo ya están en terreno.",
        "conecta_aporta": "Configuración y puesta en servicio del canal PMU→PDC, con Orion como pasarela "
                          "y Kronos como referencia temporal común. Si el enlace es el problema, se "
                          "resuelve el enlace; si el problema es el PDC, se configura el PDC.",
        "hito": "Canal operativo y fasores llegando al Coordinador",
        "plazo": "120 días corridos desde el kickoff",
        "riesgo": "La migración ENEA depende de Movistar y de Enor: es un tercero fuera del control "
                  "del oferente. Se declara como dependencia, no como excusa.",
    },
    {
        "id": "Frente 2",
        "nombre": "Control de Tensión: rehacer lo observado",
        "estado": "CEN devolvió observaciones el 23-sep-2026 (plazo 15-oct). Sin fecha: evaluando "
                  "ofertas de un nuevo consultor.",
        "evidencia": "DE08679-26 (15-oct-2026): «el consultor que participó en la ejecución de las "
                     "pruebas originalmente presentadas ya no se encuentra disponible... ha sido "
                     "necesario iniciar un nuevo proceso de contratación especializado... nos "
                     "encontramos en la etapa final de evaluación de las ofertas recibidas».",
        "causa": "Perdieron al proveedor técnico original y hay que rehacer las pruebas.",
        "no_es": "No es falta de medidores: la planta tiene ION 8650 y SICAM P855 por paño.",
        "conecta_aporta": "Rehacer las pruebas de control de tensión con criterio de aceptación "
                          "declarado desde el protocolo, para que la segunda presentación no vuelva "
                          "con observaciones. Es la segunda vez que se presenta: la evidencia tiene "
                          "que ser inequívoca.",
        "hito": "Informe de Control de Tensión sin observaciones",
        "plazo": "90 días corridos desde el kickoff",
        "riesgo": "Las ventanas de ensayo compiten con generación. Se separan los ensayos nocturnos, "
                  "que no cuestan producción.",
    },
    {
        "id": "Frente 3",
        "nombre": "EDAG / ROCOF: el plan de defensa",
        "estado": "Reprogramado a nov-dic 2026. Contratista actual: Sistemas Electrónicos "
                  "Ingeniería y Servicios S.A.",
        "evidencia": "DE05854-26 (02-sep-2026) el CEN pide antecedentes técnicos de relés con función "
                     "ROCOF para el esquema PDCE Zona Norte. DE07975-26 (21-sep, Quillagua) y "
                     "DE07976-26 (17-sep, GR Chañar) responden pidiendo 3 semanas. DE08725-26 "
                     "(16-oct-2026) es el seguimiento posterior.",
        "causa": "Documentación técnica de relés y coordinación del esquema de desconexión.",
        "no_es": "No es un estudio de papel: exige verificar el ajuste real de los relés en terreno.",
        "conecta_aporta": "Inventario y verificación de las funciones ROCOF efectivamente habilitadas, "
                          "con lectura por protocolo desde la red de protecciones, más la coordinación "
                          "del esquema con el Coordinador.",
        "hito": "Expediente EDAG/ROCOF aceptado",
        "plazo": "75 días corridos desde el kickoff",
        "riesgo": "Requiere acceso a la red de protecciones y a los ajustes vigentes de cada relé.",
    },
]

# --------------------------------------------------------------------------- #
# 2. El argumento que abre la reunión: el precedente "No Verificable"
# --------------------------------------------------------------------------- #
PRECEDENTE = {
    "carta": "DE01640-26 y DE05352-26",
    "cita": "«Pese a no contar con las señales necesarias para evaluar el desempeño en la prestación, "
            "la CRCA quedará habilitada para prestar el SC de CPF... En dicho caso, la evaluación de "
            "estas instrucciones será \"No Verificable\".»",
    "lectura": "El Coordinador habilitó el servicio sin poder evaluarlo. Eso no es una victoria: es "
               "un servicio que se cobra bajo una condición que se puede revertir en cuanto haya "
               "señales para evaluarlo. Quillagua I estuvo en esa condición hasta el 13-ago-2026 para "
               "CPF/CTF y el CSF recién se habilitó el 15-oct-2026.",
    "conclusion": "Mientras el canal no exista, el servicio se presta a ciegas y la exposición es del "
                  "cliente. Cerrar el canal no mejora un indicador: convierte un ingreso condicional "
                  "en un ingreso estable.",
}

# --------------------------------------------------------------------------- #
# 3. Inventario real de medición — leído de los planos, no supuesto
# --------------------------------------------------------------------------- #
INVENTARIO = [
    ("PFV Nuevo Quillagua I", "chl0035a-...-unil-105-l001-4/-5AB",
     "ION 8650 + SEL 735 Adv. (facturación) · controlador GE C30",
     "Sin PMU ni SICAM en el DUF"),
    ("PFV Nuevo Quillagua II", "NUP 4637 · ...-unil-205-L001-5 / L002-5",
     "SIEMENS SICAM 7KG95D1",
     "Nota impresa en el plano: «medición interna sin envío de información al CEN»"),
    ("PFV + BESS Víctor Jara", "NUP 2139e2 · ...-UNIL-101-R7",
     "ION 8650 + SIEMENS SICAM P855 por paño · PPC · RTU/SCADA",
     "Único de los tres con PMU declarada en simbología"),
]

# --------------------------------------------------------------------------- #
# 4. Arquitectura — SATEC y Orion donde aportan, no como centro
# --------------------------------------------------------------------------- #
ARQUITECTURA = [
    {
        "capa": "1 · Lo que ya existe (no se vende)",
        "funcion": "El punto de partida. Se inventaría en el diagnóstico y se reutiliza.",
        "equipos": [
            {"tag": "PMU existente", "modelo": "PMU instalada en las 3 plantas", "marca": "Existente",
             "funcion": "Los cuatro puntos de monitoreo ya están físicamente en terreno (DE02883-26). "
                        "No se cotiza reemplazo."},
            {"tag": "MED-FAC", "modelo": "ION 8650 · SEL 735 · SICAM P855 / 7KG95D1", "marca": "Existente",
             "funcion": "Medición de facturación y de control. El SICAM de Quillagua II es explícitamente "
                        "interno, sin envío al CEN."},
            {"tag": "CC ENOR", "modelo": "Centro de Control Enorchile", "marca": "Existente",
             "funcion": "El destino de las señales y el otro extremo del enlace que hay que cerrar."},
        ],
    },
    {
        "capa": "2 · Lo que falta y se implementa",
        "funcion": "La última milla: transporte, sincronismo y concentración.",
        "equipos": [
            {"tag": "RTU-PDC-01A/B", "modelo": "NovaTech Orion LX+", "marca": "NovaTech",
             "funcion": "Pasarela hacia el PDC, redundante. Publica DNP3/IEC 104 y lee los IED por "
                        "protocolo sin gastar I/O. Es la pieza que convierte «equipo instalado» en "
                        "«dato en el Coordinador»."},
            {"tag": "GPS-01/02", "modelo": "NovaTech Kronos 3R", "marca": "NovaTech",
             "funcion": "PTP IEEE 1588 + IRIG-B. Sin referencia común entre planta y Centro de Control "
                        "no hay sincrofasor válido ni prueba reproducible."},
            {"tag": "PDC-01", "modelo": "Concentrador C37.118.2", "marca": "Abierto",
             "funcion": "SATEC no fabrica PDC. El vínculo C37.118.2 es estándar abierto: el cliente "
                        "puede cambiarlo sin tocar un solo equipo instalado."},
            {"tag": "MED-VER-01", "modelo": "SATEC PM180", "marca": "SATEC",
             "funcion": "Solo donde haga falta una referencia de medición para validar los ensayos de "
                        "tensión y frecuencia. No reemplaza el ION ni el SICAM: se suma para verificar."},
        ],
    },
    {
        "capa": "3 · Lo que CONECTA ejecuta",
        "funcion": "El trabajo que nadie está pudiendo terminar.",
        "equipos": [
            {"tag": "VER-01", "modelo": "CONECTA · Ingeniería de integración y verificación", "marca": "CONECTA",
             "funcion": "Protocolos, gestión con Movistar/Enor, rehacer pruebas de tensión, inventario "
                        "ROCOF y expediente CEN. Es un servicio, no un equipo."},
        ],
    },
    {
        "capa": "4 · Resultado — SSCC que se cobran sin condición",
        "funcion": "De «No Verificable» a evaluable.",
        "equipos": [
            {"tag": "SSCC-CPF", "modelo": "CPF / CTF", "marca": "—",
             "funcion": "Habilitado y evaluable: el Coordinador puede medir el desempeño."},
            {"tag": "SSCC-CSF", "modelo": "CSF + AGC", "marca": "—",
             "funcion": "Sostiene el certificado de disponibilidad (99,95 %)."},
            {"tag": "SSCC-CT", "modelo": "Control de Tensión", "marca": "—",
             "funcion": "Sin observaciones pendientes."},
            {"tag": "EDAG-ROCOF", "modelo": "EDAG / ROCOF", "marca": "—",
             "funcion": "Expediente aceptado por el Coordinador."},
        ],
    },
]

EQUIPOS = [
    ("RTU-PDC-01A/B", "NovaTech Orion LX+", "NovaTech", 2, 11115, 8, "MEDIDO",
     "costos_hardware.json línea RTU, n=8."),
    ("GPS-01/02", "NovaTech Kronos 3R", "NovaTech", 2, 1875, 45, "MEDIDO",
     "costos_hardware.json línea PMU 'GPS Kronos', n=45."),
    ("PDC-01", "Licencia PDC", "—", 1, 2320, 16, "MEDIDO",
     "costos_hardware.json línea PDC, n=16."),
    ("PDC-01", "Servidor PDC", "—", 1, 9076, 6, "MEDIDO", "costos_hardware.json línea PDC, n=6."),
    ("MED-VER-01", "SATEC PM180", "SATEC", 1, 3000, None, "REFERENCIA",
     "Sin tarifa del distribuidor. Precio de referencia de la skill satec-products, no medido."),
    ("SW-OT-01/02", "Switch industrial Hermes", "NovaTech", 2, 3243, 22, "MEDIDO",
     "costos_hardware.json línea PMU, n=22."),
]


def servicios():
    """Filas del cotizador: una cifra, un solo origen."""
    src = data_path("cotizacion.json")
    if not os.path.exists(src):
        return []
    return [{"nombre": f["nombre"], "base": f["base"], "hh": f["hh"],
             "venta_uf": f["venta_uf"], "fiable": f["fiable"], "metodo": f["metodo"]}
            for f in json.load(open(src))["filas"]]


# (entregable, criterio de aceptación, contenido mínimo, frente)
ENTREGABLES = [
    ("1", "Diagnóstico de integración", "Aprobado por el Mandante",
     "Punto exacto donde se corta el enlace PMU→PDC, actores, contrato ENEA y plan de cierre.", "Frente 1"),
    ("2", "Protocolos de prueba", "Aceptados para ejecución",
     "Control de tensión y ROCOF con criterios de aceptación y de aborto declarados antes de ensayar.", "F2 · F3"),
    ("3", "Canal PMU → PDC operativo", "Fasores recibidos por el Coordinador",
     "Orion y Kronos configurados, evidencia de recepción en el PDC y en el Centro de Control.", "Frente 1"),
    ("4", "Ensayos de Control de Tensión", "Sin observaciones del Coordinador",
     "Registros de campo, validación cruzada y respuesta punto por punto a las observaciones de sep-2026.", "Frente 2"),
    ("5", "Expediente EDAG / ROCOF", "Aceptado por el Coordinador",
     "Inventario de funciones ROCOF efectivamente habilitadas y coordinación del PDCE Zona Norte.", "Frente 3"),
    ("6", "Soporte al Coordinador", "Hasta el límite ofertado",
     "Dos ciclos de observaciones incluidos en el precio base, como piden las Bases.", "Transversal"),
]

RIESGOS = [
    ("El enlace ENEA depende de Movistar y Enor", "Alto", "Puede volver a mover el plazo",
     "El diagnóstico fija el responsable y la fecha por escrito antes de comprometer el canal."),
    ("Perder otra vez al consultor de tensión", "Alto", "Repite la situación de oct-2026",
     "El equipo de tensión se asigna con nombre y respaldo desde la oferta, no se subcontrata a "
     "un tercero sin compromiso."),
    ("Acceso a la red de protecciones", "Medio", "Bloquea el expediente ROCOF",
     "Se pide VPN y rango de direcciones en el kickoff: el inventario se hace desde oficina."),
    ("Ventanas de ensayo vs generación", "Medio", "Afecta el plazo",
     "Ensayos nocturnos donde el servicio lo permita: no cuestan producción."),
    ("PMU de Víctor Jara sin trámite propio", "Bajo", "Puede aparecer un gap no declarado",
     "Se verifica en el diagnóstico: en el corpus no hay carta de PMU a nombre de GR Chañar."),
]

DATA = {
    "ctx": CTX,
    "uf": {"uf_hoy": UF_HOY, "uf_usd": UF_USD},
    "frentes": FRENTES,
    "precedente": PRECEDENTE,
    "inventario": [{"instalacion": i, "plano": p, "equipos": e, "observacion": o}
                   for (i, p, e, o) in INVENTARIO],
    "arquitectura": ARQUITECTURA,
    "equipos": [{"tag": t, "modelo": m, "marca": ma, "cant": c, "usd": u, "n": n,
                 "fuente": f, "nota": nota} for (t, m, ma, c, u, n, f, nota) in EQUIPOS],
    "servicios": servicios(),
    "entregables": [{"n": n, "entregable": e, "aceptacion": a, "contenido": c, "frente": fr}
                    for (n, e, a, c, fr) in ENTREGABLES],
    "riesgos": [{"riesgo": r, "impacto": i, "efecto": ef, "mitigacion": m}
                for (r, i, ef, m) in RIESGOS],
    "fuentes": [
        "teardown_contourglobal_sscc.html rev.3 — 13.915 cartas CEN al 28-oct-2026",
        "Cartas: DE02883-26, DE07291-26, DE05315-26, DE08679-26, DE01640-26, DE05352-26, DE06725-26",
        "costos_hardware.json — BOMs reales sep-2026 (costo de partida)",
        "cotizacion.json — cotizador CONECTA",
        "Bases_Licitacion_SSCC_Santa_Isabel_Rev0 — usadas como FORMATO",
        "skills satec-products, novatech-products, scada-tecnica-conecta",
    ],
}

out = data_path("licitacion_sscc.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)

n_eq = sum(e["cant"] for e in DATA["equipos"])
costo = sum(e["cant"] * e["usd"] for e in DATA["equipos"])
hh = sum(s["hh"] for s in DATA["servicios"])
print("OK ->", out)
print(f"frentes {len(FRENTES)} · entregables {len(ENTREGABLES)} · equipos {n_eq}")
print(f"costo hardware USD {costo:,.0f} = UF {costo/UF_USD:,.1f}")
print(f"HH servicio {hh:,.1f} · {sum(s['venta_uf'] for s in DATA['servicios']):,.1f} UF venta")
