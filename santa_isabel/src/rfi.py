#!/usr/bin/env python3
"""Solicitud genérica de información (RFI) — verificación de Servicios Complementarios.

Sirve para cualquier instalación de generación o almacenamiento sujeta a
verificación de SSCC ante el Coordinador. NO nombra a Santa Isabel: sale de ese
expediente, pero cada pregunta se reescribió como caso general.

Fuente de la cobertura: corpus de 2.356 cartas SSCC (`cartas_sscc_cen.json`,
349 empresas). Los temas con más peso en ese corpus son control de tensión
(396 menciones), BESS (277), solar (110) y eólico (64); por eso el servicio se
elige con una marca y el cuestionario cubre los cuatro Servicios Complementarios
completos, no solo los de una planta solar.

Salida: data/rfi_sscc.json
Uso:    python rfi.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

CTX = {
    "documento": "Solicitud de información técnica",
    "sigla": "RFI",
    "tipo": "CONSULTA TÉCNICA",
    "codigo": "CT-RFI-SSCC-001",
    "revision": "A",
    "fecha": "30 de octubre de 2026",
    "prestador": "CONECTA Ingeniería S.A.",
}

# --------------------------------------------------------------------------- #
# Los cuatro Servicios Complementarios. Cada bloque declara qué se pregunta y
# por qué, siempre en términos generales: aplica a cualquier tecnología.
# --------------------------------------------------------------------------- #
BLOQUES = [
    {
        "id": "A",
        "nombre": "Datos generales de la instalación",
        "lead": "Lo primero es identificar la instalación y el servicio que se va a verificar. "
                "Sin esto no se puede dimensionar el trabajo ni separar lo que depende del "
                "propietario de lo que depende del fabricante o del Coordinador.",
        "preguntas": [
            {"n": "A1", "q": "¿Cuál es el nombre, la ubicación y la potencia de la instalación "
                             "(nominal y en el punto de conexión)?",
             "ref": "Identificación", "prioritaria": True},
            {"n": "A2", "q": "¿Qué servicios complementarios debe prestar la instalación y en qué "
                             "estado de verificación se encuentra cada uno?",
             "ref": "Alcance", "prioritaria": True},
            {"n": "A3", "q": "¿La verificación es inicial, una nueva prestación, una actualización "
                             "de parámetros o una reinspección por observaciones?",
             "ref": "Alcance", "prioritaria": True},
            {"n": "A4", "q": "¿Quién es el interlocutor técnico del propietario y quién firma la "
                             "aceptación de cada entregable?",
             "ref": "Proceso", "prioritaria": False},
            {"n": "A5", "q": "¿Existe un plazo fijado por el Coordinador para completar la "
                             "verificación? ¿Hay un proceso ya iniciado?",
             "ref": "Plazo", "prioritaria": True},
        ],
    },
    {
        "id": "B",
        "nombre": "Control primario y secundario de frecuencia (CPF y CSF-AGC)",
        "lead": "Los dos servicios de frecuencia. Lo que se necesita saber es con qué se controla "
                "la potencia activa, cómo se instruye la consigna y con qué se registra.",
        "preguntas": [
            {"n": "B1", "q": "¿La instalación cuenta con controlador de planta (PPC) o el control de "
                             "potencia activa se hace por otro medio? ¿Qué variables gobierna?",
             "ref": "CPF / CSF", "prioritaria": True},
            {"n": "B2", "q": "¿Cuál es el lazo de comunicación con el Centro de Control y con el "
                             "Coordinador: qué protocolo y qué medio físico se usan para la consigna?",
             "ref": "CPF / CSF", "prioritaria": True},
            {"n": "B3", "q": "¿Qué estadística de registro existe de la consigna y de la respuesta: "
                             "periodo de muestreo, resolución temporal y dónde se almacena?",
             "ref": "CPF / CSF", "prioritaria": True},
            {"n": "B4", "q": "¿Se han realizado ensayos previos de estatismo, banda muerta o tiempo "
                             "de establecimiento? ¿Se conservan los registros?",
             "ref": "CPF / CSF", "prioritaria": False},
            {"n": "B5", "q": "¿Qué límites de rampa, zonas de exclusión y potencias mínimas técnicas "
                             "están declarados y aceptados por el Coordinador?",
             "ref": "CPF / CSF", "prioritaria": False},
        ],
    },
    {
        "id": "C",
        "nombre": "Control de tensión y potencia reactiva",
        "lead": "Es el servicio con más cartas en el corpus del Coordinador. El punto clave es "
                "distinguir la capacidad reactiva que la instalación tiene de la que puede "
                "demostrar.",
        "preguntas": [
            {"n": "C1", "q": "¿Qué equipos aportan o absorben potencia reactiva (inversores, banco de "
                             "condensadores, compensadores, almacenamiento en baterías, transformador con "
                             "cambiador de tomas) y con qué rango cada uno?",
             "ref": "Control de tensión", "prioritaria": True},
            {"n": "C2", "q": "¿Existe un estudio de capacidad P-Q o de flujo de carga de la instalación? "
                             "¿Se puede entregar, y en qué formato?",
             "ref": "Control de tensión", "prioritaria": True},
            {"n": "C3", "q": "¿Se ha verificado la capacidad reactiva en operación nocturna o sin recurso "
                             "primario? ¿Con qué medición y en qué fecha?",
             "ref": "Control de tensión", "prioritaria": True},
            {"n": "C4", "q": "¿Los consumos auxiliares y las limitaciones térmicas de los equipos están "
                             "documentados y disponibles?",
             "ref": "Control de tensión", "prioritaria": False},
            {"n": "C5", "q": "¿Cuál es el punto de conexión y qué clase de exactitud tienen los "
                             "transformadores de medida instalados (TC y TP)?",
             "ref": "Medición", "prioritaria": True},
            {"n": "C6", "q": "Si la instalación incluye almacenamiento en baterías: ¿opera en carga y "
                             "descarga con el mismo rango de potencia reactiva? ¿Cuál es la ventana de "
                             "disponibilidad del recurso?",
             "ref": "Almacenamiento", "prioritaria": False},
        ],
    },
    {
        "id": "D",
        "nombre": "Requisitos normativos y modelos",
        "lead": "Artículo 3-8 de la norma técnica, exigencias de recursos de generación no "
                "convencionales y modelos de simulación. Acá la dependencia es del fabricante, "
                "no del propietario.",
        "preguntas": [
            {"n": "D1", "q": "¿El fabricante ha entregado los modelos de simulación de sus equipos "
                             "(RMS y electromagnéticos transitorios)? ¿En qué programa y qué versión?",
             "ref": "Modelos", "prioritaria": True},
            {"n": "D2", "q": "¿Quién es el fabricante de los equipos de generación o de conversión y "
                             "existe un contacto técnico vigente para acompañar la verificación?",
             "ref": "Modelos / OEM", "prioritaria": True},
            {"n": "D3", "q": "¿Se ha evaluado la aplicabilidad de las exigencias del Anexo Técnico de "
                             "recursos no convencionales, o hay una exención ya presentada?",
             "ref": "Normativa", "prioritaria": False},
            {"n": "D4", "q": "¿Existe un análisis previo de cumplimiento del artículo de respuesta "
                             "dinámica? ¿Quién lo elaboró y con qué respaldo del fabricante?",
             "ref": "Normativa", "prioritaria": False},
            {"n": "D5", "q": "¿El Coordinador ha observado algún requisito de modelación, respuesta "
                             "ante perturbaciones o información que aún no se haya subsanado?",
             "ref": "Normativa", "prioritaria": True},
        ],
    },
    {
        "id": "E",
        "nombre": "Ensayos, ventanas y acceso",
        "lead": "La puerta crítica del proyecto es externa: sin ventana de prueba y sin acceso a la "
                "instalación, ningún ensayo se ejecuta. Conviene saberlo antes de comprometer plazo.",
        "preguntas": [
            {"n": "E1", "q": "¿Qué ventanas de prueba pueden comprometerse y quién las autoriza? "
                             "¿Cuántos días de acceso a la instalación hay disponibles?",
             "ref": "Plazo", "prioritaria": True},
            {"n": "E2", "q": "¿Qué restricciones de acceso existen: acreditaciones, inducciones, "
                             "prevención de riesgos, escolta? ¿Cuánto demora el trámite?",
             "ref": "Acceso", "prioritaria": False},
            {"n": "E3", "q": "¿Puede operarse la instalación en los regímenes que exigen los ensayos "
                             "(nocturno, a potencia mínima, a plena carga)?",
             "ref": "Ensayos", "prioritaria": True},
            {"n": "E4", "q": "¿El propietario entrega los diagramas unilineales, la arquitectura de "
                             "control y comunicaciones y los listados de señales al estado real de la "
                             "instalación?",
             "ref": "Documentación", "prioritaria": False},
            {"n": "E5", "q": "¿Hay equipamiento de ensayo disponible en la instalación (maleta de "
                             "inyección, analizador de redes, medidor de referencia) o debe aportarlo "
                             "el proveedor?",
             "ref": "Ensayos", "prioritaria": False},
        ],
    },
    {
        "id": "F",
        "nombre": "Expediente, entregables y contrato",
        "lead": "Lo que no es técnico pero deja una oferta inadmisible o un cierre imposible si "
                "falta a tiempo.",
        "preguntas": [
            {"n": "F1", "q": "¿Qué entregables se exigen y quién los acepta: solo el propietario o "
                             "también el Coordinador?",
             "ref": "Entregables", "prioritaria": True},
            {"n": "F2", "q": "¿Cuántos ciclos de observaciones del Coordinador deben quedar cubiertos "
                             "en el precio?",
             "ref": "Entregables", "prioritaria": True},
            {"n": "F3", "q": "¿Qué documentos contractuales se exigen: garantías, seguros, declaración "
                             "de subcontratos con porcentaje?",
             "ref": "Contrato", "prioritaria": True},
            {"n": "F4", "q": "¿Qué régimen de multas, retenciones o garantías por atraso establece el "
                             "contrato, y con qué límite?",
             "ref": "Contrato", "prioritaria": False},
            {"n": "F5", "q": "¿Se exige soporte posterior a la entrega (mantenimiento, repetición de "
                             "pruebas, actualización de modelos)? ¿Por cuánto tiempo?",
             "ref": "Contrato", "prioritaria": False},
        ],
    },
]

TOTAL = sum(len(b["preguntas"]) for b in BLOQUES)
PRIORITARIAS = sum(1 for b in BLOQUES for p in b["preguntas"] if p["prioritaria"])

DATA = {
    "ctx": CTX,
    "bloques": BLOQUES,
    "resumen": {
        "total": TOTAL,
        "prioritarias": PRIORITARIAS,
        "resto": TOTAL - PRIORITARIAS,
        "bloques": len(BLOQUES),
        "servicios": ["CPF", "CSF-AGC", "Control de tensión y reactiva", "Modelos e IBR"],
    },
    "base": "Corpus de 2.356 cartas SSCC del Coordinador (349 empresas). "
            "Temas con más peso: control de tensión 396 menciones, BESS 277, solar 110, eólico 64.",
}

out = data_path("rfi_sscc.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)
print("OK ->", out)
print(f"{TOTAL} preguntas · {PRIORITARIAS} prioritarias · {len(BLOQUES)} bloques")
for b in BLOQUES:
    print(f"  {b['id']} {b['nombre']:52} {len(b['preguntas'])}")
