#!/usr/bin/env python3
"""Academia SSCC — contenido educativo por pieza, con su evidencia.

Producto SEPARADO del catálogo: la academia se vende sola. Cada módulo enseña una
pieza y responde tres preguntas en este orden:
    1. qué exige        (la regla)
    2. qué evidencia lo cierra    (el entregable que lo da por bueno)
    3. qué falla siempre          (el modo de falla real, con caso)

Todo lo que se afirma lleva su fuente. Si no hay fuente, no se afirma.

Uso: python academia.py → data/academia_sscc.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import data as data_path

# --------------------------------------------------------------------------- #
# CURSOS. Se venden por separado; el 101 es la puerta de entrada.
# --------------------------------------------------------------------------- #
CURSOS = [
    {
        "id": "101",
        "nombre": "SSCC 101 — Qué son y por qué se pierde el ingreso",
        "publico": "Gerencia, comercial y abogados de la generadora",
        "duracion": "90 minutos",
        "objetivo": "Entender por qué una planta que opera bien puede estar "
                    "cobrando cero por Servicios Complementarios.",
        "modulos": [
            {"titulo": "El servicio se cobra por lo que se puede DEMOSTRAR",
             "idea": "El Coordinador no paga por capacidad declarada: paga por "
                     "desempeño medido. Sin señales para calcularlo, el desempeño "
                     "se fija en 0 %.",
             "evidencia": "«Pese a no contar con las señales necesarias para evaluar "
                          "el desempeño en la prestación, la CRCA quedará habilitada "
                          "para prestar el SC de CPF... la evaluación de estas "
                          "instrucciones será \"No Verificable\".» — DE01640-26.",
             "senal": "El cliente cree que está prestando el servicio porque el "
                      "equipo está instalado."},
            {"titulo": "No es un caso aislado: es sistémico",
             "idea": "En el balance definitivo de septiembre 2026 hay 48 unidades con "
                     "CPF No Verificable; 20 de ellas durante las 720 horas del mes.",
             "evidencia": "Balance SSCC sep-2026 (PLABACOM/CEN), hoja CPF_FD.",
             "senal": "El cliente piensa que su problema es único."},
            {"titulo": "Las dos capas que se confunden",
             "idea": "Medición de facturación y registrador de potencia/frecuencia de "
                     "1 s son cosas distintas. Tener medidor no implica poder "
                     "demostrar el servicio.",
             "evidencia": "El plano de Quillagua II declara el SICAM 7KG95D1 «sólo "
                          "para medición interna, sin envío de información al CEN».",
             "senal": "El cliente dice «ya tenemos medidores»."},
            {"titulo": "El problema casi nunca es el equipo",
             "idea": "Los tres frentes abiertos de un mismo cliente eran integración, "
                     "ventanas y terceros. Los equipos estaban en terreno.",
             "evidencia": "DE02883-26 declara las PMU instaladas; DE07291-26 atribuye "
                          "el atraso a la migración de enlaces.",
             "senal": "El cliente pide cotizar equipos cuando le falta integración."},
        ],
        "cierre": "El participante puede nombrar, para su propia planta, los tres "
                  "servicios que podría cobrar y qué le falta para demostrarlos.",
    },
    {
        "id": "201",
        "nombre": "SSCC 201 — Proceso y expediente: cómo se verifica de verdad",
        "publico": "Jefaturas técnicas, regulación y operaciones",
        "duracion": "3 horas",
        "objetivo": "Recorrer el ciclo completo del trámite en el orden en que ocurre.",
        "modulos": [
            {"titulo": "Fase 1 · Protocolos: se aprueban ANTES de ensayar",
             "idea": "El protocolo debe estar aprobado antes de ejecutar. Ensayar con "
                     "un protocolo observado obliga a repetir el ensayo completo y la "
                     "ventana se pierde.",
             "evidencia": "500 de las 2.619 cartas SSCC son sobre protocolos de "
                          "verificación: es la fase más documentada del proceso.",
             "senal": "El cliente ensayó primero y pidió aprobación después."},
            {"titulo": "Fase 2 · Ensayos y registro",
             "idea": "Lo que se ensaya sin registro válido no existe para el expediente.",
             "evidencia": "271 cartas sobre informes de verificación y de pruebas.",
             "senal": "Hay bitácora pero no serie de datos validada."},
            {"titulo": "Fase 3 · Resultado: aprobado u observado",
             "idea": "El resultado del proceso es un acto formal, con carta. No es un "
                     "correo del operador.",
             "evidencia": "897 cartas sobre resultado del proceso, de 130 empresas.",
             "senal": "El cliente cree que «quedó» cuando todavía está observado."},
            {"titulo": "Fase 4 · Desempeño: el indicador sí tiene memoria",
             "idea": "Las observaciones de desempeño son mensuales y quedan registradas "
                     "hora por hora.",
             "evidencia": "304 cartas de desempeño e indicadores, de 64 empresas.",
             "senal": "El cliente no sabe que su desempeño se publica."},
        ],
        "cierre": "El participante puede ubicar a su planta en una de las cuatro fases "
                  "y saber qué falta para pasar a la siguiente.",
    },
    {
        "id": "301",
        "nombre": "SSCC 301 — Frecuencia: CPF, CSF/AGC y CTF",
        "publico": "Ingeniería de control y operación",
        "duracion": "6 horas",
        "objetivo": "Entender qué se mide en frecuencia, con qué resolución y por qué "
                    "el lazo cerrado es el punto crítico.",
        "modulos": [
            {"titulo": "CPF: sin resolución no hay prueba",
             "idea": "Demostrar control primario exige resolver el evento en frecuencia "
                     "con 4 decimales por ciclo. Un medidor de 0,2S corriente no lo "
                     "distingue y la prueba se cae aunque la máquina esté bien.",
             "evidencia": "264 cartas nombran CPF; el registro P/f de 1 s viene del "
                          "art. 1-9 NTSSCC.",
             "senal": "El cliente trae un informe de frecuencia hecho con el medidor "
                      "de facturación."},
            {"titulo": "CSF/AGC: el lazo cerrado necesita reloj común",
             "idea": "Consigna y respuesta sin marca de tiempo común no son "
                     "reproducibles, y el Coordinador observa el registro.",
             "evidencia": "134 cartas nombran CSF/AGC. El certificado de disponibilidad "
                          "(99,95 %) tiene vencimiento propio.",
             "senal": "El cliente declara disponibilidad sin haber medido la "
                      "disponibilidad."},
            {"titulo": "CTF: la reserva se declara por banda",
             "idea": "El control terciario es el segundo tema técnico más frecuente "
                     "del corpus, y exige reserva demostrable por banda horaria.",
             "evidencia": "287 cartas de 84 empresas.",
             "senal": "Se declara reserva en las bandas donde no hay disponibilidad."},
        ],
        "cierre": "El participante sabe qué medidor necesita para cada servicio de "
                  "frecuencia y qué registro debe conservar.",
    },
    {
        "id": "302",
        "nombre": "SSCC 302 — Control de tensión y reactiva (incluido Qnight)",
        "publico": "Ingeniería eléctrica y estudios",
        "duracion": "6 horas",
        "objetivo": "Cerrar el tema con más actividad del sistema y el que más se atasca.",
        "modulos": [
            {"titulo": "Es el tema Nº1 del corpus, no la frecuencia",
             "idea": "Control de tensión aparece en 462 cartas de 105 empresas: más que "
                     "cualquier servicio de frecuencia. La prioridad comercial está ahí.",
             "evidencia": "Clasificación de las 2.619 cartas SSCC: control de tensión "
                          "son 462 cartas de 105 empresas.",
             "senal": "El cliente solo habla de frecuencia."},
            {"titulo": "La segunda presentación es más cara",
             "idea": "Cuando el informe vuelve observado, hay que rehacer las pruebas. "
                     "Y si se perdió al consultor original, se pierde el criterio.",
             "evidencia": "DE08679-26: «el consultor que participó en la ejecución de "
                          "las pruebas originalmente presentadas ya no se encuentra "
                          "disponible».",
             "senal": "El cliente cambia de proveedor a mitad de trámite."},
            {"titulo": "Qnight: la franja que no se factura",
             "idea": "Demostrar reactiva sin recurso primario exige medir del lado "
                     "alimentado. Si la medición está en generación, la noche queda "
                     "a ciegas.",
             "evidencia": "Gap 8 del expediente: «evaluar prestación nocturna de "
                          "potencia reactiva sin recurso primario».",
             "senal": "El cliente asume que la reactiva nocturna no se paga."},
        ],
        "cierre": "El participante puede construir la curva P-Q de su planta con datos "
                  "medidos y sabe si puede demostrar la prestación nocturna.",
    },
    {
        "id": "303",
        "nombre": "SSCC 303 — Integración: PMU, comunicaciones y EDAG/ROCOF",
        "publico": "Automatización, TI/OT y protecciones",
        "duracion": "4 horas",
        "objetivo": "Ver por qué el activo instalado no genera ingreso hasta que el dato "
                    "llega.",
        "modulos": [
            {"titulo": "PMU instalada no es PMU operativa",
             "idea": "El canal al PDC es el que falta. 131 empresas del padrón tienen "
                     "dolor de PMU.",
             "evidencia": "DE02883-26 / DE07291-26 / DE05315-26 (circular por "
                          "incumplimiento). El padrón tiene 131 empresas con dolor PMU.",
             "senal": "El cliente muestra la PMU instalada como prueba de avance."},
            {"titulo": "El atraso no es excepción, es el patrón",
             "idea": "98 cartas son de atraso o reprogramación, de 53 empresas.",
             "evidencia": "Clasificación del corpus: 98 cartas de atraso o "
                          "reprogramación, de 53 empresas.",
             "senal": "El cliente cree que su atraso es mala suerte."},
            {"titulo": "EDAG/ROCOF: se responde con el ajuste real, no con la hoja",
             "idea": "El expediente pide los antecedentes del relé. La hoja del "
                     "fabricante no es el ajuste cargado.",
             "evidencia": "DE05854-26 pide; DE07975-26 y DE07976-26 responden.",
             "senal": "El cliente manda el catálogo del relé."},
        ],
        "cierre": "El participante puede listar qué enlace le falta y quién lo debe "
                  "cerrar.",
    },
    {
        "id": "304",
        "nombre": "SSCC 304 — Normativa y modelos: IBR, art. 3-8 y SCR/X_R",
        "publico": "Regulación, estudios eléctricos y OEM",
        "duracion": "4 horas",
        "objetivo": "Distinguir lo que el Coordinador tramita por carta de lo que es "
                    "requisito de expediente.",
        "modulos": [
            {"titulo": "Anexo Técnico IBR: art. 7-5 es un trámite activo",
             "idea": "25 cartas nombran el art. 7-5 y 13 mencionan IBR. Se pide "
                     "aplicabilidad o exención, con respaldo del fabricante.",
             "evidencia": "Clasificación del corpus: 25 cartas nombran el art. 7-5 y "
                          "13 mencionan IBR, como «Respuesta aplicación Art. 7-5 AT IBR».",
             "senal": "El cliente responde sin el OEM."},
            {"titulo": "Art. 3-8: no aparece en las cartas, y eso enseña algo",
             "idea": "Ninguna de las 2.619 cartas SSCC menciona el art. 3-8. Es "
                     "requisito de expediente del mandante, no un trámite que el "
                     "Coordinador esté tramitando por carta con estas empresas.",
             "evidencia": "Búsqueda sobre las 2.619 cartas: 0 resultados. El requisito "
                          "sí existe: es el gap 10 del expediente de Santa Isabel.",
             "senal": "Se asume que si no hay carta, no hay exigencia."},
            {"titulo": "El modelo se valida contra el registro, no contra el datasheet",
             "idea": "Si el modelo no reproduce el comportamiento medido, no sirve para "
                     "el expediente.",
             "evidencia": "Los gaps de art. 3-8 e IBR dependen del modelo validado.",
             "senal": "El cliente entrega modelos sin validación."},
        ],
        "cierre": "El participante sabe qué es trámite por carta, qué es requisito de "
                  "expediente y qué necesita del fabricante.",
    },
    {
        "id": "401",
        "nombre": "SSCC 401 — Economía: cuánto se pierde y cuánto se puede cobrar",
        "publico": "Gerencia, finanzas y comercial",
        "duracion": "3 horas",
        "objetivo": "Separar lo que se mide de lo que se estima, y no inventar precisión.",
        "modulos": [
            {"titulo": "El desempeño en 0 % no es una multa: es no cobrar",
             "idea": "Si el indicador es 0, la remuneración del periodo por ese servicio "
                     "también lo es. La pérdida se mide contra el periodo sin señales, "
                     "no contra el año completo.",
             "evidencia": "20 unidades con CPF No Verificable las 720 h de sep-2026.",
             "senal": "Se presenta una cifra anual como si fuera dato."},
            {"titulo": "Costo de desgaste: el precio oficial existe y es bajo",
             "idea": "RE CNE 443/2020 fija el costo de desgaste en US$/MWh por "
                     "tecnología. Fotovoltaica, eólica y BESS: 2 US$/MWh. Es el más "
                     "bajo de la tabla y hay que decirlo.",
             "evidencia": "RE CNE 443/2020, artículo transitorio: tabla oficial de "
                          "costo de desgaste por tecnología, en US$/MWh.",
             "senal": "Se usa un supuesto propio en vez de la tabla oficial."},
            {"titulo": "Ojo con la unidad: US$/MW no es US$/MWh",
             "idea": "Las bases de subasta distinguen disponibilidad (US$/MW) de "
                     "activación (US$/MW por evento). Mezclar unidades infla la cifra "
                     "por un factor enorme.",
             "evidencia": "Bases de subasta SSCC; minuta de remuneración del CEN.",
             "senal": "La cifra presentada no sobrevive a la primera pregunta técnica."},
            {"titulo": "Hay casos donde no hay ingreso que calcular",
             "idea": "Al medir septiembre 2026, dos configuraciones no aparecían en la "
                     "hoja de subastas y además estaban No Verificable: no hay "
                     "remuneración de ningún tipo. Presentarlo como una cifra anual "
                     "estimada es inventar precisión.",
             "evidencia": "Cruce sobre la hoja SUBASTAS del balance sep-2026.",
             "senal": "Se promete al cliente un monto recuperable que no existe."},
        ],
        "cierre": "El participante puede construir el rango de pérdida de su planta con "
                  "sello MEDIDO / EXTRAÍDO / SUPUESTO, y decir qué le falta para cerrarlo.",
    },
]

# --------------------------------------------------------------------------- #
# FORMATOS: cómo se vende la academia sin darle forma de consultoría
# --------------------------------------------------------------------------- #
FORMATOS = [
    {"id": "web", "nombre": "Curso en línea asincrónico",
     "para": "Muchos participantes, sin agenda común",
     "entrega": "Video por módulo + ficha descargable + autoevaluación"},
    {"id": "sala", "nombre": "Sesión en sala (cliente o remota)",
     "para": "Equipos técnicos de una misma empresa",
     "entrega": "Clase en vivo + taller aplicado a SU planta"},
    {"id": "diagnostico", "nombre": "Sesión diagnóstica",
     "para": "Gerencia que necesita decidir este trimestre",
     "entrega": "Curso 101 + lectura del caso del cliente en vivo"},
    {"id": "licencia", "nombre": "Licencia interna",
     "para": "Holding con varias SPV y rotación de personal",
     "entrega": "Contenido para su propia plataforma, actualizado por CONECTA"},
]

DATA = {
    "cursos": CURSOS,
    "formatos": FORMATOS,
    "regla": "Cada módulo declara la evidencia que lo respalda. Un módulo sin fuente "
             "no entra al curso.",
}

out = data_path("academia_sscc.json")
json.dump(DATA, open(out, "w"), ensure_ascii=False, indent=1)
print("OK ->", out)
total_mod = 0
for c in CURSOS:
    total_mod += len(c["modulos"])
    print(f"  {c['id']}  {c['nombre'][:58]:58} {len(c['modulos'])} módulos  {c['duracion']}")
print(f"\n{len(CURSOS)} cursos · {total_mod} módulos · {len(FORMATOS)} formatos")
