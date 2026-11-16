# -*- coding: utf-8 -*-
"""Propuesta técnica genérica de Celda EDAG + mantenimiento, con el estilo de SE Automática.

El estilo (portada con bandas, encabezado de tres casillas, pie con filetes,
tablas con encabezado azul y filas alternas, títulos numerados) no se
reimplementa: se importa del paquete `equipos_patio.estilo` del proyecto
FelipeSaesa, que es la referencia gráfica.

Ninguna cifra se escribe a mano: todas salen de dato_propuesta.json.

    /Users/victorvilche/orca/projects/FelipeSaesa/herramienta/.venv/bin/python construir.py
"""
from __future__ import annotations

import json
import os
import sys

# ---------------------------------------------------------------------------
# El paquete de estilo vive en otro repo: se agrega su herramienta/ al path.
# ---------------------------------------------------------------------------
ESTILO_REPO = "/Users/victorvilche/orca/projects/FelipeSaesa/herramienta"
if ESTILO_REPO not in sys.path:
    sys.path.insert(0, ESTILO_REPO)

from docx import Document                                    # noqa: E402
from docx.shared import Pt, Cm                               # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH                # noqa: E402

from equipos_patio.estilo import documento as DOC            # noqa: E402
from equipos_patio.estilo import tablas as T                 # noqa: E402
from equipos_patio.estilo import paleta as P                 # noqa: E402
from equipos_patio import cifras as C                        # noqa: E402

Q = C.decimal          # 536.5 -> "536,5" · coma decimal, como manda la estética


def por_ciento(valor: float, decimales: int = 1) -> str:
    """34.9 -> "34,9 %"."""
    return ("%%.%df" % decimales % valor).replace(".", ",") + " %"

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "dato_propuesta.json")))
DOC_ = D["documento"]


# ---------------------------------------------------------------------------
# Utilidades de composición
# ---------------------------------------------------------------------------

def parrafo(doc, texto, negrita=False, pt=None, color=None, espacio=7,
            alineacion=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(espacio)
    p.alignment = alineacion
    r = p.add_run(texto)
    r.bold = negrita
    if pt:
        r.font.size = Pt(pt)
    if color:
        r.font.color.rgb = P.rgb(color)
    return p


def vineta(doc, texto, negrita_hasta=None):
    """Punto de lista con la primera frase en negrita."""
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if negrita_hasta and negrita_hasta in texto:
        cabeza, resto = texto.split(negrita_hasta, 1)
        r1 = p.add_run(cabeza + negrita_hasta)
        r1.bold = True
        p.add_run(resto)
    else:
        p.add_run(texto)
    return p


def tabla(doc, encabezados, filas, anchos=None, pt=8.5, color_estado=None):
    """Crea la tabla, la puebla y le aplica el estilo de la memoria.

    `tablas.formatear` espera una tabla con las celdas ya creadas y solo da
    formato: hay que agregar las filas antes.
    """
    t = doc.add_table(rows=1 + len(filas), cols=len(encabezados))
    t.style = "Table Grid"
    T.formatear(t, encabezados, filas, anchos=anchos, pt=pt,
                color_estado=color_estado)
    return t


def pie_de_tabla(doc, numero, titulo):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("Tabla %d. %s" % (numero, titulo))
    r.font.size = Pt(8.5)
    r.font.italic = True
    r.font.color.rgb = P.rgb(P.GRIS)
    return p


# ---------------------------------------------------------------------------
# Documento
# ---------------------------------------------------------------------------

def main() -> str:
    doc = Document()
    DOC.aplicar_estilos(doc)
    DOC.numeracion_titulos(doc)
    seccion = doc.sections[0]
    DOC.configurar_pagina(seccion)

    ctx = DOC.Contexto(
        mandante="Uso interno — documento de referencia",
        proyectista=DOC_["proyectista"],
        proyecto="",
        subestacion=DOC_.get("ubicacion", ""),
        disciplina="Control, protecciones y automatismos",
        equipo="Celda local EDAG del PDCE",
        titulo_documento=DOC_["titulo"],
        tipo_documento=DOC_["tipo_documento"],
        codigo_documento=DOC_["codigo"],
        revision=DOC_["revision"],
        fecha=DOC_["fecha"],
        elaboro=DOC_["elaboro"],
        reviso=DOC_["reviso"],
        aprobo=DOC_["aprobo"],
        historial=[{"revision": DOC_["revision"], "fecha": DOC_["fecha"],
                    "descripcion": "Emisión para revisión interna",
                    "elaboro": DOC_["elaboro"], "reviso": DOC_["reviso"],
                    "aprobo": DOC_["aprobo"]}],
    )

    antecedentes = list(D["antecedentes"])
    DOC.portada(doc, ctx, antecedentes)
    DOC.abrir_cuerpo(doc, ctx)
    DOC.indice(doc)

    # -------------------------------------------------------------- 1
    doc.add_heading("Objeto y alcance", level=1)
    parrafo(doc,
            "Esta propuesta presenta la solución técnica de CONECTA Ingeniería S.A. para la "
            "implementación de la celda local del Esquema de Desconexión Automática de Generación "
            "por Contingencia Extrema (EDAG) del Plan de Defensa contra Contingencias Extremas, y el "
            "servicio de mantenimiento con niveles de servicio que la acompaña durante su operación. "
            "El documento describe el alcance, la metodología y los compromisos de servicio de forma "
            "genérica: el diseño se particulariza en el levantamiento de cada instalación.")
    parrafo(doc,
            "El alcance comprende la celda local —ingeniería, suministro, montaje, pruebas y puesta "
            "en servicio— y el servicio de operación y mantenimiento con niveles de servicio "
            "definidos. No comprende la medición fasorial ni los estudios sistémicos del "
            "Coordinador; ambos se tratan en el capítulo de condiciones, con su nombre y su efecto.")
    parrafo(doc,
            "El plazo contractual no forma parte de este documento: se declara en la propuesta "
            "comercial. El capítulo 7 entrega el cronograma de actividades en semanas relativas a la "
            "emisión de la orden de compra, para que la programación pueda revisarse sobre la "
            "secuencia real de trabajo.")

    # -------------------------------------------------------------- 2
    doc.add_heading("Criterios que gobiernan esta propuesta", level=1)
    parrafo(doc, "%d criterios ordenan todo lo que sigue. No son una declaración de "
              "intenciones: cada uno tiene un efecto verificable en el documento."
              % len(D["principios"]))
    for titulo, texto in D["principios"]:
        vineta(doc, "%s. %s" % (titulo, texto), negrita_hasta=titulo + ".")

    # -------------------------------------------------------------- 3
    doc.add_heading("Descripción de la solución", level=1)
    doc.add_heading("Arquitectura", level=2)
    parrafo(doc, D["arquitectura"]["descripcion"])

    doc.add_heading("Equipamiento principal", level=2)
    filas = [[e["item"], str(e["cant"]), e["func"]] for e in D["arquitectura"]["equipos"]]
    tabla(doc, ["Equipo", "Cant.", "Función en el esquema"], filas, anchos=[5.6, 1.4, 9.0])
    pie_de_tabla(doc, 1, "Equipamiento principal de la celda local")

    doc.add_heading("Interfaz con la Celda Maestra", level=2)
    parrafo(doc,
            "La celda intercambia con la Celda Maestra seis señales, todas críticas o altas para el "
            "esquema. El protocolo es DNP3 sobre TCP/IP y la redundancia se resuelve por segundo "
            "relé y segundo switch, de modo que la pérdida de un equipo no deja sin señal al "
            "esquema.")
    filas = [[s[0], s[1], s[2], s[3], s[4], s[5]] for s in D["arquitectura"]["senales"]]
    tabla(doc, ["ID", "Origen", "Destino", "Señal / dato", "Protocolo", "Criticidad"], filas,
          anchos=[1.2, 2.6, 3.0, 4.6, 2.3, 2.3])
    pie_de_tabla(doc, 2, "Matriz de señales e interfaces con la Celda Maestra")

    # -------------------------------------------------------------- 4
    doc.add_heading("Metodología de trabajo", level=1)
    M = D["metodologia"]
    parrafo(doc, M["intro"])

    doc.add_heading("Mantenimiento preventivo", level=2)
    f = M["preventivo"]
    parrafo(doc, "El flujo se organiza en cinco carriles de responsabilidad, de modo que cada "
              "actividad tenga un responsable identificable y un punto de aprobación:")
    for c in f["carriles"]:
        doc.add_paragraph(c, style="List Bullet")
    parrafo(doc, "La secuencia de actividades es la siguiente:")
    for paso in f["flujo"] + f["ciclo_tras_aprobacion"]:
        doc.add_paragraph(paso, style="List Number")
    tabla(doc, ["Decisión", "Rama NO", "Rama SÍ"],
          [[d["pregunta"], d.get("NO", "—"), d.get("SI", "—")] for d in f["decisiones"]],
          anchos=[5.4, 5.3, 5.3])
    pie_de_tabla(doc, 3, "Puntos de decisión del mantenimiento preventivo")
    parrafo(doc, f["lectura"])
    parrafo(doc, f["recogida"])

    doc.add_heading("Mantenimiento correctivo", level=2)
    f = M["correctivo"]
    parrafo(doc, "El correctivo se gatilla desde dos entradas —la supervisión y operación del "
              "Mandante y el servicio de monitoreo de CONECTA— y se resuelve por un flujo único que "
              "decide, no que deriva:")
    for c in f["flujo"]:
        doc.add_paragraph(c, style="List Bullet")
    tabla(doc, ["Decisión", "Rama NO", "Rama SÍ"],
          [[d["pregunta"], d.get("NO", "—"), d.get("SI", "—")] for d in f["decisiones"]],
          anchos=[5.4, 5.3, 5.3])
    pie_de_tabla(doc, 4, "Puntos de decisión del mantenimiento correctivo")
    parrafo(doc, f["lectura"])

    doc.add_heading("Implementación del sistema", level=2)
    di = M["implementacion"]
    for e in di["flujo"]:
        doc.add_paragraph(e, style="List Bullet")
    parrafo(doc, di["lectura"])

    # -------------------------------------------------------------- 5
    doc.add_heading("Servicio de mantenimiento y niveles de servicio", level=1)
    parrafo(doc,
            "El servicio se compone de cinco partidas. Cada una tiene un alcance explícito y una "
            "contraparte en la tabla de niveles de servicio: nada se presta sin que el Mandante "
            "sepa qué recibe y en qué plazo.")
    filas = [[i["item"], i["alcance"], i["frecuencia"]] for i in D["sla"]["items"]]
    tabla(doc, ["Partida", "Alcance", "Frecuencia"], filas, anchos=[3.6, 9.6, 2.8], pt=8.0)
    pie_de_tabla(doc, 5, "Partidas del servicio de mantenimiento")

    doc.add_heading("Niveles de servicio", level=2)
    filas = [[s["sev"], s["ejemplo"], s["remoto"], s["sitio"], s["incluido"]]
             for s in D["sla"]["escalera"]]
    tabla(doc, ["Sev.", "Ejemplo", "Atención remota", "En sitio / recuperación",
                "¿El viaje está incluido?"], filas,
          anchos=[1.1, 4.6, 2.9, 4.2, 3.2], pt=8.0)
    pie_de_tabla(doc, 6, "Escala de severidades y tiempos comprometidos")
    parrafo(doc, D["sla"]["diferencia"])

    doc.add_heading("Informes", level=2)
    inf = D["sla"]["informes"]
    tabla(doc, ["Informe", "Plazo de entrega", "Contenido"],
          [["Por intervención", inf["por_intervencion"],
            "diagnóstico, acciones y estado final del esquema"],
           ["Mensual", inf["mensual"], inf["contenido_mensual"]],
           ["Anual", inf["anual"], inf["contenido_anual"]]],
          anchos=[3.2, 5.6, 7.2])
    pie_de_tabla(doc, 7, "Informes comprometidos, sus plazos y su contenido")

    # -------------------------------------------------------------- 6
    doc.add_heading("Entregables", level=1)
    parrafo(doc,
            "Cada entregable tiene un código y una etapa asignada. La recepción de cada uno es el "
            "hito que habilita el pago de la etapa correspondiente.")
    filas = [[e[0], e[1], e[2]] for e in D["entregables"]]
    tabla(doc, ["Código", "Entregable", "Etapa"], filas, anchos=[1.6, 9.6, 4.8], pt=8.0)
    pie_de_tabla(doc, 8, "Entregables comprometidos")

    # -------------------------------------------------------------- 7
    doc.add_heading("Cronograma de actividades", level=1)
    parrafo(doc, D["cronograma"]["nota"])
    filas = [[e["etapa"], e["inicio"], e["fin"], Q(e["hh"]), e["hito"]]
             for e in D["cronograma"]["etapas"]]
    filas.append(["Total de horas de ingeniería y ejecución",
                  "", "", Q(D["cronograma"]["hh_total"]), ""])
    t = tabla(doc, ["Etapa", "Inicio", "Fin", "HH", "Hito de cierre"], filas,
              anchos=[5.2, 1.3, 1.3, 1.5, 6.7], pt=8.0)
    T.marcar_total(t, len(filas) - 1)
    pie_de_tabla(doc, 9, "Cronograma en semanas relativas a la orden de compra")
    parrafo(doc, D["cronograma"]["lectura"])

    # -------------------------------------------------------------- 8
    doc.add_heading("Condiciones y materias fuera de alcance", level=1)
    parrafo(doc,
            "Cada materia que queda fuera de esta propuesta se declara con su nombre, su efecto "
            "sobre la operación del esquema y la vía para resolverla. No se usa una cláusula "
            "general de exclusión: una exclusión sin efecto declarado es un problema que aparece "
            "en la etapa de pruebas.")
    filas = [[c["tema"], c["texto"], c["efecto"]] for c in D["condiciones"]]
    tabla(doc, ["Materia", "Lo que se declara", "Efecto si no se resuelve"], filas,
          anchos=[3.4, 6.3, 6.3], pt=7.8)
    pie_de_tabla(doc, 10, "Condiciones y materias fuera de alcance, con su efecto")

    # -------------------------------------------------------------- 9
    doc.add_heading("Base de las cifras de este documento", level=1)
    F = D["fuentes"]
    tabla(doc, ["Dato", "Valor", "Origen"],
          [["Horas de ingeniería y ejecución EDAG", Q(F["hh_edag"]["valor"]) + " HH",
            F["hh_edag"]["base"]],
           ["Costo de hora de la línea EDAG", ("%.2f" % F["uf_h_costo_edag"]).replace(".", ",") + " UF/h",
            "casuístico propio de CONECTA"],
           ["Margen de la línea EDAG", por_ciento(F["margen_edag"]),
            "mediana del casuístico, sobre venta"],
           ["Base del casuístico", "435 BOMs", F["casuistico"]]],
          anchos=[5.6, 3.0, 7.4], pt=8.0)
    pie_de_tabla(doc, 11, "Origen de las cifras usadas en esta propuesta")
    parrafo(doc,
            "El precio no se fija por lo que cobra otro proveedor: se fija por costo propio dividido "
            "por el complemento del margen de la línea. Esa es la regla del proyecto y se cumple en "
            "todas las partidas de esta propuesta.")

    salida = os.path.join(HERE, "CE-EDAG-PT-001_Propuesta_Tecnica_Celda_EDAG.docx")
    doc.save(salida)
    return salida


if __name__ == "__main__":
    ruta = main()
    print("escrito:", ruta, os.path.getsize(ruta), "bytes")
