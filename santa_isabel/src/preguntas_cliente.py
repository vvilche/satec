#!/usr/bin/env python3
"""Versión para el cliente del set de preguntas.

Regla de separación:

    data/preguntas.json          ANALISIS INTERNO  — con por_que, si_no y el nombre
                                 del incumbente. No sale de CONECTA.
    data/preguntas_cliente.json  LO QUE SE ENVÍA   — solo la pregunta y su gap.

Este script toma el interno y produce el del cliente. Las preguntas que exponen
análisis propio se reformulan aquí, con su original a la vista para poder
auditar que no cambió el sentido técnico de lo que se pregunta.

Salida: data/preguntas_cliente.json
Uso:    python preguntas_cliente.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

# --------------------------------------------------------------------------- #
# Reformulaciones: lo que se le dice al Mandante, sin exponer el análisis.
# La clave es el número de pregunta; el valor reemplaza SOLO el enunciado.
# --------------------------------------------------------------------------- #
REFORMULAR = {
    # Se le decía al Mandante que su fecha ya pasó; eso no corresponde.
    "A1": "¿Cuál es la fecha y hora de cierre vigente del proceso, y dónde fue "
          "comunicada?",

    # Se nombraba al incumbente y a su casa matriz. Al Mandante se le pregunta
    # por el antecedente técnico, no por quién lo hizo.
    "A2": "¿Existe un antecedente técnico previo de esta planta —estudios de flujo "
          "de carga, capacidad reactiva o informes de partida y detención— que se "
          "pueda entregar como insumo?",

    # 'nuestra oferta' presupone que ya hay oferta.
    "A3": "¿El estudio SCR/XR (Entregable 6) será adjudicado directamente a un "
          "tercero, o debe quedar incorporado en la oferta como subcontrato?",

    # 'la arrendamos nosotros' habla del proveedor en tercera persona.
    "E5": "¿El Mandante dispone de una maleta de ensayo (Omicron o equivalente) para "
          "los ensayos en terreno, o el oferente debe incluir su arriendo?",

    # '¿cobran multa?' suena a que se le está buscando el borde al contrato.
    "F2": "¿Qué régimen de multas, retenciones o garantías por atraso establece el "
          "contrato, y con qué límite?",
}


def main():
    interno = json.load(open(data_path("preguntas.json")))
    bloques = []
    reformuladas = []

    for b in interno["bloques"]:
        preguntas = []
        for p in b["preguntas"]:
            nueva = REFORMULAR.get(p["n"])
            preguntas.append({
                "n": p["n"],
                "q": nueva or p["q"],
                # lo único que se conserva del análisis, porque ayuda al Mandante
                # a saber a qué tema del proceso responde cada punto
                "gap": p["gap"],
                "bloqueante": p["bloqueante"],
            })
            if nueva:
                reformuladas.append({"n": p["n"], "interno": p["q"], "cliente": nueva})
        bloques.append({"id": b["id"], "nombre": b["nombre"], "lead": b["lead"],
                        "preguntas": preguntas})

    total = sum(len(b["preguntas"]) for b in bloques)
    bloqueantes = sum(1 for b in bloques for p in b["preguntas"] if p["bloqueante"])
    DATA = {
        "bloques": bloques,
        "resumen": {
            "total": total,
            "bloqueantes": bloqueantes,
            "no_bloqueantes": total - bloqueantes,
            "bloques": len(bloques),
        },
        "reformuladas": reformuladas,
        "criterio": "Versión para enviar al Mandante: sin el análisis interno ni el "
                    "efecto de una respuesta negativa. Las preguntas que exponían ese "
                    "análisis están reformuladas; su texto original queda en "
                    "data/preguntas.json.",
    }
    out = data_path("preguntas_cliente.json")
    json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)

    print("OK ->", out)
    print(f"{total} preguntas · {bloqueantes} bloqueantes · {len(bloques)} bloques")
    print(f"{len(reformuladas)} reformuladas para el cliente:")
    for r in reformuladas:
        print(f"  {r['n']}: {r['cliente'][:70]}")


if __name__ == "__main__":
    main()
