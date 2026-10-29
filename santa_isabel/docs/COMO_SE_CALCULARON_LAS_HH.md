# Cómo se calcularon las HH — Santa Isabel

Este archivo responde una sola pregunta: **de dónde sale cada hora** de la ingeniería que se
está ofertando, y con qué ejemplo. Todo se regenera con `python ingenieria.py` y se audita con
`python verificar_ingenieria.py` (87 chequeos, exit 0).

---

## 1. De dónde salieron los datos

La fuente NO es el tarifario de mediana por línea (`prellenado_config_v2.json`). El tarifario
guarda un solo número por línea ("PMU = 324 h") y no dice en qué se van las horas. Para esta
oferta hacía falta el desglose por fase, así que se fue a la fuente original:

**La hoja `Calculo HH` de los BOMs reales de CONECTA.** Cada BOM de `3 Calculo de Oferta` tiene
esa hoja, con las 10 fases de la plantilla y las tareas dentro de cada fase, ya valorizadas:

```
PLANIFICACIÓN        Kick-off, coordinación de reuniones, acreditaciones, carta Gantt
LEVANTAMIENTO        traslado, visita a sitio, informe de levantamiento
INGENIERÍA BÁSICA    filosofía de solución, arquitectura de solución
INGENIERÍA DE DETALLE planos vendor, modificación de planos cliente, protocolos FAT/SAT
IMPLEMENTACIÓN       compras, configuración de PMU/GPS, armado de gabinete
PRUEBAS FAT          pre-FAT, configuración de la plataforma
MONTAJE              traslado, montaje, cableado, vinculación TC/TP
PRUEBAS              SAT local, SAT con tercero o Coordinador
CAPACITACIÓN         preparación y capacitación remota
CIERRE TÉCNICO       as-built, carpeta TOP, reunión de cierre
```

Se extrajo con `extraer_hh_fases.py`, leyendo celdas (determinístico, sin LLM):
columna B = nombre de la tarea o de la fase, columna AS = "Total HH por actividad".

---

## 2. Qué BOMs entraron y cuáles no

**Incluidos (6 implementaciones completas de un sitio):**

| OT | BOM | HH |
|---|---|---|
| 5223 Barrick — PMUs SE Punta Colorada | `260303 - Barrick - Licitación PMUs Punta Colorada Rev 0.xlsm` | 284,0 |
| 5221 Guacolda — Implementación PMU | `250823 - Guacolda PMUs Rev (Vizimax) 4.xlsm` | 663,0 |
| 5209 COMASA — Implementación PMU | `250918 COMASA PMU TER Lautaro Rev 1.xlsm` | 424,0 |
| 5222 Enlight — integración de PMU | `260205 - Implementacion de PMU para Enlight Rev 1.xlsm` | 298,5 |
| 5217 Arauco — PMU SE Cholguan | `250838 - Cholguan Rev 2.xlsm` | 218,0 |
| 5194 AES — EDAG Arenales | `250609 - EDAG Arenales Rev 1.xlsm` | 775,0 |

**Excluidos, con motivo:**

| OT | BOM | Motivo |
|---|---|---|
| 5223 Barrick | `Cableado desde patio Rev 0` | Adicional: solo cableado (63 h) |
| 5217 Arauco | `Arauco Linea 3 Gab existente` | Variante "gabinete existente": sin montaje |
| 5217 Arauco | `Nueva Aldea Rev 2` y `Rev C` | Duplicado del mismo alcance (254 h cada uno) |
| 5217 Arauco | `Planilla de Valorización Rev B` | Planilla vacía (0 h) |
| 5194-01 AES | Suministro de tarjetas IO | Adicional: suministro de módulos (48 h) |

Por qué importa: si entra un adicional de 63 h junto a una implementación de 663 h, la mediana
se va al suelo y la oferta queda corta. La muestra tiene que ser del mismo tipo de pega.

---

## 3. La aritmética, con un ejemplo

Se toma la **mediana fase por fase**, no el promedio del total, porque el promedio se lo llevan
los extremos (EDAG Arenales tiene 3 armarios en 3 subestaciones distintas; Cholguan no tiene montaje).

Ejemplo — **MONTAJE**, con las 5 OTs que lo tienen:

```
Punta Colorada   81,0 h   (traslado 4,5 + antena GPS 4,5 + armario 18 + cableado 18
                           + vinculación TC/TP 18 + comunicaciones 18)
Guacolda        270,0 h   (incluye canalización en trinchera y 3 PMU + switch + GPS)
COMASA          162,0 h
Enlight         108,0 h
EDAG Arenales   189,0 h
────────────────────────
mediana         162,0 h   rango 81–270
```

Ese es el número que aparece en la tabla. Y el rango se publica a propósito: Montaje puede valer
la mitad o el doble según si el gabinete ya está instalado y si la canalización existe.

Sumando las 10 medianas: **435,2 HH medidas**.

---

## 4. HH por rol

La plantilla del BOM desagrega cada tarea en 20 columnas (AP, D, T, Ing. Norm./SCADA/Prot./Com./
Control en S-A-B, JP, GP × oficina/terreno). Para la propuesta se agrega a los roles del
organigrama. El mapeo fase → rol está declarado en `ingenieria.py` (`ROL_DE_FASE`) y es
**criterio propio**, salvo planificación:

| Rol | HH | De dónde |
|---|---|---|
| Ingeniero de proyecto | 221,7 | Levantamiento, detalle, implementación, FAT, SAT, capacitación, cierre |
| Técnico eléctrico | 162,0 | Montaje (la casuística también lo pone en terreno) |
| Jefe de proyecto / PM | 33,5 | Planificación: la casuística por rol de la línea PMU (n=117) da 33 h de PO/PM de 324 h |
| Ingeniero senior | 18,0 | Ingeniería básica: filosofía y arquitectura de solución |

La suma de los roles es exactamente la suma de las fases (435,2). No hay horas creadas ni
duplicadas.

---

## 5. Las 5 tareas que ningún BOM cubre

Una implementación PMU no trae diagnóstico SSCC, protocolos normativos, matriz del art. 3-8 ni
análisis de curvas P-Q. Esas horas se agregan aparte, cada una con su ancla:

| Tarea | HH | Ancla | Fidelidad |
|---|---|---|---|
| Diagnóstico SSCC con expediente (4 SSCC + 5 gaps) | 64,0 | Línea "Otros" del tarifario (n=102, mediana 64 h) | MEDIDO (ancla de línea) |
| Protocolos CPF, CSF, tensión, Qnight, AGC y ED | 54,0 | La casuística dedica 54 h a protocolos FAT+SAT de PMU | DERIVADO (1×) |
| Matriz art. 3-8 e IBR (art. 7.5) con respaldo OEM | 40,0 | **Sin casuística** — 5 jornadas de ingeniero senior | SUPUESTO |
| Análisis de registros: curvas P-Q y Qnight | 80,0 | **Sin casuística** — 10 jornadas de ingeniero senior | SUPUESTO |
| Integración AGC/SCADA/ED | 131,0 | Línea SCADA del tarifario (n=23, mediana 131 h) | MEDIDO (ancla de línea) |

Subtotal: **369,0 HH**.

Total de ingeniería: 435,2 + 369,0 = **804,2 HH**, más 64 HH de logística en terreno.

---

## 6. Equipos

El criterio es una PMU por punto de conexión, con medición de referencia. El precio sale de
`costos_hardware.json` (mediana de los BOMs) y no del precio de la skill; donde el tarifario y
los BOMs 2026 discrepan, se dejó el del tarifario y se advirtió en la ficha:

| Equipo | Cant. | USD | Muestra |
|---|---|---|---|
| PMU Vizimax PMU502 | 1 | 3.710 | n=114 |
| GPS Kronos 2R | 1 | 1.875 | n=45 (los BOMs 2026 lo cotizan en 2.023–2.031) |
| Medidor clase 0,2S (SATEC PM180 o equivalente) | 1 | 3.000 | **sin n** — referencia de skill |
| RTU Orion LX+ | 1 | 11.115 | n=8 |
| Switch industrial | 1 | 3.243 | n=22 (los BOMs 2026: 4.000–4.339) |
| Gabinete Rittal 800×800×2000 | 1 | 2.850 | n=70 |
| Importación | 1 | 742 | n=166 |
| Maleta Omicron CMC-356 (**arriendo**) | 1 | 2.386 | derivado del BOM Guacolda: 5 días × 7,5 UF/día |

Costo total: **US$28.921 ≈ 723 UF** (UF/USD 40, regla CONECTA).

---

## 7. Cómo retomar

```bash
cd /Users/victorvilche/Downloads/matriz_santa_isabel
PY=/Users/victorvilche/.hermes/hermes-agent/venv/bin/python

$PY extraer_hh_fases.py 5223 5217 5209 5221 5194 5222   # crudo de los BOMs
$PY ingenieria.py                                        # HH por fase, roles, equipos
$PY gen_ingenieria.py                                    # HTML
$PY verificar_ingenieria.py                              # 87 chequeos
```
