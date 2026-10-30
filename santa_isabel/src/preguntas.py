#!/usr/bin/env python3
"""Set de preguntas al Mandante — Santa Isabel.

Cada pregunta declara:
  - gap o decisión que cierra;
  - qué pasa si la respuesta es "no" o "no sabemos" (el riesgo, y su efecto en precio/plazo);
  - bloqueante: si sin respuesta no se puede cerrar la oferta.

Salida: data/preguntas.json → out/preguntas.html
Uso: python preguntas.py && python preguntas_html.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

# bloque: agrupa por tema y por momento del proceso
BLOQUES = [
    {
        "id": "A", "nombre": "Alcance y proceso",
        "lead": "Lo primero, porque cambia el resto: si el proceso está en curso o detenido, "
                "y qué parte del alcance es realmente nuestra.",
        "preguntas": [
            {"n": "A1", "q": "¿Cuál es la fecha de cierre vigente de la licitación?",
             "gap": "Cierre", "bloqueante": True,
             "por_que": "Las Bases dicen 16-oct-2026 18:00, siete días después de emitidas, y hoy es 29-oct. "
                        "El PDF es idéntico al original, así que la prórroga no está por escrito.",
             "si_no": "Sin fecha por escrito no se comprometen recursos ni se reserva agenda de terreno.",
             "fuente": "Bases Rev 0, §Programa y plazo"},

            {"n": "A2", "q": "¿Ya adjudicaron o hay un proveedor en proceso? Los documentos del expediente "
                             "(estudio P-Q y informe PPyD) los firma Estudios Eléctricos, dueña de Saturn 2e.",
             "gap": "Estrategia", "bloqueante": True,
             "por_que": "El incumbente ya modeló esta planta en DIgSILENT. Eso cambia el argumento y el precio.",
             "si_no": "Si Saturn 2e está dentro, el diferencial es CSF-AGC, que su producto no cubre.",
             "fuente": "docs 262443 y 344920"},

            {"n": "A3", "q": "¿El estudio SCR/XR (Entregable 6) lo adjudicarán directo a USACH o debe ir "
                             "dentro de nuestra oferta como subcontrato?",
             "gap": "Gap 13", "bloqueante": True,
             "por_que": "Las Bases exigen declarar subcontrato con empresa, actividad y porcentaje.",
             "si_no": "Si va dentro, hay que definir la figura contractual (entidad, spinoff u honorarios) "
                      "y eso es un riesgo de admisibilidad.",
             "fuente": "Bases §Contenido obligatorio; E6 de la matriz"},

            {"n": "A4", "q": "¿Quién es el interlocutor técnico del Mandante y quién firma la aceptación "
                             "de cada entregable?",
             "gap": "Proceso", "bloqueante": False,
             "por_que": "Cada entregable tiene como criterio 'aprobado por Mandante'. Sin nombre, el criterio "
                        "no es verificable.",
             "si_no": "Se asume un solo interlocutor y se declara como supuesto.",
             "fuente": "Bases §Entregables"},

            {"n": "A5", "q": "¿Los 45 días corridos del plazo objetivo corren desde el kickoff o desde la "
                             "adjudicación? ¿Se detienen durante la revisión del CEN?",
             "gap": "Plazo", "bloqueante": True,
             "por_que": "Las Bases dicen 'sujeto a disponibilidad de ventanas de prueba y revisión del CEN', "
                        "sin decir si eso suspende el plazo.",
             "si_no": "El riesgo de multa por atraso queda del lado del proveedor sin causa controlable.",
             "fuente": "Bases §Programa y plazo"},
        ],
    },
    {
        "id": "B", "nombre": "Gap 8 — Qnight y capacidad reactiva",
        "lead": "El estudio P-Q recomienda un banco de ≥13 Mvar + OLTC de 17 pasos + setpoint 1,05 pu. "
                "Si se instaló, el gap se cierra distinto.",
        "preguntas": [
            {"n": "B1", "q": "¿Se instaló el banco de condensadores de ≥13 Mvar que recomienda el estudio P-Q? "
                             "¿Con qué configuración (pasos, OLTC)?",
             "gap": "Gap 8 / Gap 10", "bloqueante": True,
             "por_que": "El documento 262443 (62 págs.) ya calculó el dimensionamiento. Si está instalado, el "
                        "ensayo es de verificación; si no, hay que modelar y proponer medidas.",
             "si_no": "El alcance del Gap 10 se duplica y el entregable 7 cambia de documento a estudio.",
             "fuente": "doc 262443, §dimensionamiento de banco"},

            {"n": "B2", "q": "¿Cuál es la capacidad reactiva real disponible en el punto de conexión de noche, "
                             "con todos los inversores en cero? ¿Se midió alguna vez?",
             "gap": "Gap 8", "bloqueante": False,
             "por_que": "El estudio simula V máx = 1,00049 pu en operación nocturna, pero es simulación, no medición.",
             "si_no": "El ensayo de Qnight se diseña desde cero y necesita ventana nocturna adicional.",
             "fuente": "doc 262443"},

            {"n": "B3", "q": "¿Los consumos auxiliares del parque y las limitaciones térmicas del "
                             "transformador T27 están documentados y pueden entregarse?",
             "gap": "Gap 8", "bloqueante": False,
             "por_que": "Las Bases piden verificar Q nocturna considerando auxiliares y límites térmicos.",
             "si_no": "Se levanta en terreno y suma jornada.",
             "fuente": "Bases §Control de tensión y Qnight"},
        ],
    },
    {
        "id": "C", "nombre": "Gap 9 — CSF-AGC e integración al Despacho Económico",
        "lead": "Es el gap con carta de incumplimiento de plazo (DE05186-26) y el que define la urgencia.",
        "preguntas": [
            {"n": "C1", "q": "¿Cuál es el protocolo y el canal real entre el Centro de Control y el CEN para "
                             "el AGC y el Despacho Económico? ¿ICCP/TASE.2, DNP3, otro?",
             "gap": "Gap 9", "bloqueante": True,
             "por_que": "El expediente NO declara el protocolo. Es el único enlace que queda sin definir en "
                        "la arquitectura de señales.",
             "si_no": "No se puede dimensionar ni cotizar la integración; el entregable 3 queda como hora de "
                      "levantamiento, no como configuración.",
             "fuente": "Arquitectura de señales, enlaces marcados en rojo"},

            {"n": "C2", "q": "¿El Mandante ya tiene habilitado el canal con el CEN o hay que tramitarlo? "
                             "Si hay que tramitarlo, ¿cuánto demora?",
             "gap": "Gap 9", "bloqueante": True,
             "por_que": "Determina si el RTU Orion es necesario o pasa a ítem de reserva.",
             "si_no": "Se cotiza el RTU y el plazo depende de un trámite que no controlamos.",
             "fuente": "Arquitectura de señales; E3 de la matriz"},

            {"n": "C3", "q": "¿Quién modifica la lógica de control del PPC: el OEM, el Mandante o un tercero? "
                             "¿Está disponible el OEM para acompañar los ensayos?",
             "gap": "Gap 9", "bloqueante": True,
             "por_que": "El PPC no se reemplaza: se configura. Pero su lógica es del fabricante y sin él no se "
                        "toca. El informe 344920 dice que se opera desde el PPC.",
             "si_no": "El alcance se declara sin modificación de control y eso condiciona el cumplimiento, que "
                      "las Bases declaran inadmisible.",
             "fuente": "doc 344920; E3 de la matriz"},

            {"n": "C4", "q": "¿Cuál es el estado real de la carta DE05186-26 (incumplimiento de plazos)? "
                             "¿Hay un plazo conminatorio vigente?",
             "gap": "Gap 9", "bloqueante": True,
             "por_que": "Si el CEN ya fijó plazo, el proyecto es urgente y eso cambia prioridad y precio.",
             "si_no": "Se oferta al plazo de Bases sin saber el riesgo real de multa para el Mandante.",
             "fuente": "carta DE05186-26, 04-ago-2026"},

            {"n": "C5", "q": "¿Qué consignas, rampas y límites son los exigidos para esta central "
                             "y en qué rango debe responder el lazo cerrado?",
             "gap": "Gap 9", "bloqueante": False,
             "por_que": "Las Bases piden documentar saturaciones, retardos y restricciones del lazo cerrado.",
             "si_no": "Los criterios de aceptación se proponen nosotros y quedan a observación del CEN.",
             "fuente": "Bases §Control de frecuencia y AGC"},
        ],
    },
    {
        "id": "D", "nombre": "Gap 10 y 14 — Art. 3-8 y Anexo Técnico IBR",
        "lead": "Dependen de documentos del fabricante. Sin ellos no hay expediente completo, "
                "y ese es el riesgo declarado en la matriz.",
        "preguntas": [
            {"n": "D1", "q": "¿El Mandante tiene los modelos validados del fabricante de inversores "
                             "(RMS y EMT) y la carta de respaldo del OEM para el art. 3-8?",
             "gap": "Gap 10 / Gap 14", "bloqueante": True,
             "por_que": "El entregable 7 exige cumplimiento o exención CON respaldo del fabricante.",
             "si_no": "Hay que modelar desde cero y pedir cartas al OEM: semanas que no dependen de nosotros.",
             "fuente": "E7 de la matriz; Bases §Artículo 3-8 y recursos IBR"},

            {"n": "D2", "q": "¿Quién es el OEM de los 26 inversores y del PPC, y hay contacto técnico vigente?",
             "gap": "Gap 10", "bloqueante": True,
             "por_que": "Las Bases exigen coordinar información y declaraciones del fabricante.",
             "si_no": "Se declara como dependencia del Mandante y el plazo queda condicionado.",
             "fuente": "Bases §Interfaces y coordinación"},

            {"n": "D3", "q": "¿Ya presentaron el análisis de aplicabilidad del art. 7.5 del Anexo Técnico IBR, "
                             "o se hace en este contrato?",
             "gap": "Gap 14", "bloqueante": False,
             "por_que": "Si ya existe un pronunciamiento, el entregable se reduce a actualizarlo.",
             "si_no": "Se cotiza completo, con escenarios de sensibilidad.",
             "fuente": "Bases §Artículo 3-8 y recursos IBR"},

            {"n": "D4", "q": "¿La planta tiene el sistema controlador de planta (PPC) con registro propio, o los "
                             "datos que menciona el informe PPyD (SCADA a 1 s) son del SCADA?",
             "gap": "Gap 10", "bloqueante": False,
             "por_que": "El informe 344920 dice 'datos del sistema controlador de planta adquiridos mediante el SCADA'. "
                        "Es ambiguo y cambia de dónde se toman los registros.",
             "si_no": "Se levanta en terreno: se pierde una jornada pero no el alcance.",
             "fuente": "doc 344920"},
        ],
    },
    {
        "id": "E", "nombre": "Ventanas, acceso y terreno",
        "lead": "La puerta crítica del proyecto es externa: sin ventana y sin acceso, ningún ensayo se ejecuta. "
                "Las Bases exigen identificarlas en la oferta.",
        "preguntas": [
            {"n": "E1", "q": "¿Qué ventanas de prueba hay disponibles y quién las autoriza? "
                             "¿Cuántos días de acceso a la planta se pueden comprometer?",
             "gap": "Plazo", "bloqueante": True,
             "por_que": "El programa debe mostrar ruta crítica, holguras y ventanas de intervención.",
             "si_no": "El plazo se ofrece como estimación condicionada y no como compromiso.",
             "fuente": "Bases §Programa y plazo"},

            {"n": "E2", "q": "¿Hay restricciones de acceso: acreditaciones, inducciones, curso de prevención, "
                             "escolta? ¿Cuánto demora el trámite?",
             "gap": "Costo", "bloqueante": False,
             "por_que": "El BOM de Punta Colorada dedica horas explícitas a 'acreditaciones e inducciones'.",
             "si_no": "Se asume el estándar de faena minera y se carga al precio.",
             "fuente": "BOM OT 5223, fase Planificación"},

            {"n": "E3", "q": "¿Se puede operar de noche para el ensayo de Qnight? ¿La planta queda en "
                             "condición de hacerlo durante la ventana?",
             "gap": "Gap 8", "bloqueante": True,
             "por_que": "Qnight se verifica sin recurso primario: exige noche y planta disponible.",
             "si_no": "El ensayo no se puede ejecutar y el entregable 4 queda incompleto.",
             "fuente": "Bases §Control de tensión y Qnight"},

            {"n": "E4", "q": "¿El Mandante entrega los diagramas actualizados al estado real de la planta? "
                             "Los del expediente son de 2019 (rev R1).",
             "gap": "Datos", "bloqueante": False,
             "por_que": "Los datos de placa del unilineal son de 2019; la planta pudo cambiar.",
             "si_no": "Hay que levantar en sitio y validar contra lo construido.",
             "fuente": "plano ACSLD-201, rev R1 — 04.10.2019"},

            {"n": "E5", "q": "¿Hay una maleta de ensayo (Omicron o similar) disponible en el Mandante, "
                             "o la arrendamos nosotros?",
             "gap": "Costo", "bloqueante": False,
             "por_que": "El arriendo está en el BOM como ítem derivado (5 días × 7,5 UF).",
             "si_no": "Se incluye el arriendo, que es un costo real a trasladar.",
             "fuente": "BOM OT 5221 Guacolda"},
        ],
    },
    {
        "id": "F", "nombre": "Requisitos del expediente y del contrato",
        "lead": "Cosas que no son técnicas pero que dejan la oferta inadmisible si faltan.",
        "preguntas": [
            {"n": "F1", "q": "¿Qué documentos contractuales exigen: boleta de garantía, seguros, "
                             "RUT de la empresa, declaración de subcontratos con porcentaje?",
             "gap": "Admisibilidad", "bloqueante": True,
             "por_que": "Las Bases exigen declarar subcontratos con empresa, actividad y porcentaje.",
             "si_no": "La oferta se presenta incompleta y queda inadmisible.",
             "fuente": "Bases §Contenido obligatorio"},

            {"n": "F2", "q": "¿Cobran alguna multa o retención por atraso? ¿Con qué tope?",
             "gap": "Riesgo", "bloqueante": False,
             "por_que": "El riesgo de plazo depende de ventanas y del CEN, que no controlamos.",
             "si_no": "Se reserva contingencia en el precio.",
             "fuente": "Bases §Programa y plazo"},

            {"n": "F3", "q": "¿Requieren garantía de mantenimiento o soporte post-entrega más allá de los "
                             "dos ciclos de observaciones del CEN?",
             "gap": "Alcance", "bloqueante": False,
             "por_que": "Las Bases incluyen dos ciclos en el precio base; lo adicional se cotiza aparte.",
             "si_no": "Se asume 2 ciclos y el resto se cotiza por hora adicional.",
             "fuente": "Bases §Garantía, mantenimiento y soporte"},

            {"n": "F4", "q": "¿La aceptación de cada entregable es solo del Mandante o también requiere "
                             "revisión y aprobación del Coordinador?",
             "gap": "Plazo", "bloqueante": True,
             "por_que": "Las Bases dicen que la aceptación interna no reemplaza la aprobación del Coordinador.",
             "si_no": "El cierre del contrato queda atado a un tercero sin plazo definido.",
             "fuente": "Bases §Pruebas y aceptación"},
        ],
    },
]

# ---------------------------------------------------------------- aritmética
todas = [p for b in BLOQUES for p in b["preguntas"]]
bloqueantes = [p for p in todas if p["bloqueante"]]
por_gap = {}
for p in todas:
    for g in p["gap"].split("/"):
        por_gap.setdefault(g.strip(), []).append(p["n"])

RESUMEN = {
    "total": len(todas),
    "bloqueantes": len(bloqueantes),
    "no_bloqueantes": len(todas) - len(bloqueantes),
    "bloques": len(BLOQUES),
    "por_gap": {k: len(v) for k, v in sorted(por_gap.items())},
}

DATA = {"bloques": BLOQUES, "resumen": RESUMEN}
out = data_path("preguntas.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)

print("OK ->", out)
print(f"{RESUMEN['total']} preguntas · {RESUMEN['bloqueantes']} bloqueantes · {RESUMEN['bloques']} bloques")
for b in BLOQUES:
    print(f"  {b['id']} {b['nombre']:52} {len(b['preguntas'])} preguntas "
          f"({sum(1 for p in b['preguntas'] if p['bloqueante'])} bloqueantes)")
print("\nCobertura por gap:", RESUMEN["por_gap"])
