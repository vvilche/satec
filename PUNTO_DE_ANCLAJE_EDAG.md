# PUNTO DE ANCLAJE — Satec / Santa Isabel · oferta EDAG, propuesta CONECTA y campaña

**Última actualización:** 02-nov-2026, 19:50
**Repo:** `~/orca/projects/Satec`, rama `main`, último commit `2ab5825`
**Estado:** **nada de esta sesión está commiteado.** `analisis/` está sin trackear.

Este archivo es el punto de entrada. Reemplaza como entrada a `PUNTO_DE_PARADA_CAMPANA_EDAG.md`,
que sigue vigente en lo que no contradiga esto.

---

## 1. Lo que hay que saber en 30 segundos

1. **TSGF (TotalEnergies) NO ha adjudicado nada.** Lo que existe es un *awarding request* interno
   de SAP del 21-oct-2026: se pidió autorizar la plata, no está liberada. No hay contrato ni OC.
   **El usuario confirmó esto expresamente: "la gente de total energy solo pidió la plata, aún no la liberan".**
   No decir "se adjudicó" en ningún documento.
2. **El monto que se pidió autorizar son 2.284,80 UF**, que es la celda sola con IVA (1.920 × 1,19).
   La oferta de SEIS son 2.271 UF neto (celda 1.920 + PMU 351), más 76 UF de ELPROS opcional.
   **La PMU y la licencia ELPROS quedaron fuera de lo autorizado.**
3. **La tarifa la pagamos todos los chilenos.** Dicho por el usuario, y confirmado por la norma:
   la inversión se recupera vía reconocimiento tarifario (ver §6). El precio no es plata del cliente:
   es plata de todos, reconocida después. Eso reordena el argumento comercial.
4. **CONECTA puede ofrecer 90 días corridos**, 50 menos que los 140 del competidor. Decisión del
   usuario, no hay cronograma que lo respalde todavía.

---

## 2. Artefactos de esta sesión (todos verificados)

```
analisis/oferta_santa_isabel_260926/          dashboards PT · PC · tablero
  dato_oferta.json      11 descuadres + 5 hallazgos + cruce SEIS
  render.py · dashboard.html (35 KB)

analisis/mantenimiento_edag_replicable/       estructura de servicio de mantenimiento
  dato_mantenimiento.json   5 ítems · 301,6 UF/año · metodología de los 4 diagramas
  render.py · servicio_mantenimiento.html (16 KB)

analisis/mejoras_vs_seis/                     análisis de mejoras vs el competidor
  dato_mejoras.json     9 mejoras · 3 desventajas · alcance por partida · afinado Acciona
  render.py · analisis_mejoras.html (27 KB)

analisis/propuesta_tecnica_edag/              PROPUESTA TÉCNICA (entregable principal)
  dato_propuesta.json   alcance, SLA, entregables, cronograma, condiciones
  construir.py          usa el estilo de FelipeSaesa (equipos_patio.estilo)
  CE-EDAG-PT-001_Propuesta_Tecnica_Celda_EDAG.docx  · 9 páginas
```

Anteriores, vigentes y usados como fuente:

```
santa_isabel/analisis/edag_postmortem/    adjudicación, 9 hallazgos, precios
santa_isabel/analisis/campania_edag/      17 errores del paquete SEIS, 6 exclusiones
santa_isabel/analisis/propuesta_2027/     tasas desde casuístico propio (HH, UF/h, margen)
```

**Documento del competidor:** `santa_isabel/analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf`
(22 págs. Carta TSGF al CEN 27-oct-2026 + propuesta SEIS 096-26 + Anexo II de mantenimiento).

**Paquete Acciona (público, del CEN):** `~/Downloads/11.-_Anexo_Carta_ACC.ECH.142.26/`
— carta ACC.ECH.142.26, BOQ comparativo con el precio de SEIS desglosado y anexo de mantenimiento.

---

## 3. Los números que importan

### Mantenimiento: la diferencia que el usuario quiere destacar

| | Competencia | CONECTA |
|---|---|---|
| Anual | **1.270 UF** | **301,6 UF** |
| 5 años | **6.350 UF** | **1.508 UF** |
| Correctivo | 111 UF **por evento** | bolsa anual |
| Viaje por falla | se cobra aparte | **incluido** |

Desglose de la competencia: A preventivo 578 + B monitoreo 692 = 1.270. C correctivo 111 es por
evento y **no** está en ese total.

### Dónde el competidor SÍ tiene más alcance (las cuatro brechas reales)

1. **Garantía.** 10 años equipos, 24 meses servicios, fallas del proveedor sin cargo.
   **CONECTA no declara ninguna garantía.** Es la brecha más grande y no cuesta cubrirla:
   es la garantía de fábrica del proveedor del IED.
2. **Servicios adaptativos durante la garantía** (cambios de lógica, parámetros, firmware).
3. **Plataforma de monitoreo ADM** con nombre, licencia y soporte incluidos.
4. **Verificación con la celda maestra dentro de la visita preventiva N2.**

### El BOQ de Acciona (3.160 UF por parque, público)

- **53,2 % del contrato es el enlace MPLS** (2 × 24 meses × 35 UF).
- **18 % es trabajo en terreno** (montaje 287 + FAT 46 + SAT 240); SAT vale **5,2 veces** el FAT.
- **7 ítems se cotizan a 0 UF** y se declaran incluidos: técnica de presentación que funciona.

---

## 4. La propuesta técnica — estado y decisiones tomadas

`CE-EDAG-PT-001_Propuesta_Tecnica_Celda_EDAG.docx`, 9 páginas, **genérica, sin cliente**.

**Decisiones del usuario, en orden:**

1. **Sin cliente.** "es una propuesta genérica para revisar". Se sacó TotalEnergies, Santa Isabel,
   TSGF, Antofagasta, Engie, "Zona Norte" y el código `SI-EDAG`. Portada dice
   "Uso interno — documento de referencia".
2. **Alcance: EDAG + mantenimiento con SLA.** Ni PMU ni exclusiones como partidas.
3. **El plazo NO va en el documento técnico.** Se declara en la comercial. El cronograma va en
   semanas relativas (S1–S21).
4. **Sin rastro de SEIS.** "saca todo lo referente a seis esta es una propuesta de conecta".
   La metodología **se quedó**, pero reescrita como propia: cinco carriles, 2+3 decisiones,
   8 etapas de implementación. Cero menciones al competidor.

**Contenido:** 5 criterios propios · arquitectura + matriz de 6 señales DNP3 · metodología
(preventivo, correctivo, implementación) · SLA de 5 partidas + escala P1–P4 con columna
"¿el viaje está incluido?" · 12 entregables · cronograma de 11 etapas y 536,5 HH · 10 condiciones
con su efecto declarado · base de las cifras (0,70 UF/h, margen 34,9 %, 435 BOMs).

**Cómo se regenera:**

```bash
cd ~/orca/projects/Satec/analisis/propuesta_tecnica_edag
/Users/victorvilche/orca/projects/FelipeSaesa/herramienta/.venv/bin/python construir.py
```

El estilo se importa de `~/orca/projects/FelipeSaesa/herramienta/equipos_patio/estilo`
(portada con bandas, encabezado de tres casillas, tablas con encabezado azul, título numerado).
**Ojo:** requiere el venv de FelipeSaesa (Python 3.12 con python-docx), no el de Hermes.

---

## 5. La tarifa — hallazgo de la última parte de la sesión

**Pregunta del usuario:** ¿este servicio lo paga el Coordinador en la tarifa?

**Respuesta: el que contrata y paga primero es el coordinado, pero la inversión se le reconoce por
tarifa. Y la tarifa la pagan todos los chilenos** (palabras del usuario, que es el punto).

**La norma encontrada en el corpus:**

```
NTSSCC (Norma Técnica de Servicios Complementarios, CNE)
  Artículo 2-28 · Instrucción de instalación directa y obligatoria de Nueva Infraestructura
  "Si el Coordinador instruye la instalación directa y obligatoria de Nueva Infraestructura para
   la prestación de Servicios Complementarios, las inversiones asociadas a esta, con sus costos
   anuales de mantenimiento eficiente de acuerdo a lo establecido en el Estudio de Costos y
   contemplados en el Informe SSCC, serán remuneradas durante un periodo equivalente a su vida
   útil identificada en dicho informe y considerando la tasa de descuento señalada en el artículo
   118° de la Ley."

  Artículo 2-27 · Estudio de Costos — el Coordinador licita y aprueba el estudio que valoriza
  los SSCC que se instalan directamente cuando el mercado no es competitivo.
```

Fuente en disco: `~/CONECTA_Proyecto/normativacen-respaldo/normativa_rag/chunks/normativa_chile.db`
(tablas `chunks` y `chunks_fts`, 30.398 chunks). Documentos con el texto: `NTSSCC`, `NTSSCC_2026`,
`2026.01.28_NTSSCC_RES45.pdf` (dominios `sscc` y `tecnica`).
**El texto del corpus viene sin tildes ni ñ** (OCR). Para citar en documento formal, usar el PDF
original de la CNE.

### Qué implica, y qué NO se verificó

- La inversión **y el mantenimiento anual eficiente** se reconocen durante la vida útil.
- **El monto lo fija el CEN**, no lo que pagó el coordinado. Si pagó más que el valor reconocido,
  la diferencia la asume. Si pagó menos, igual recibe el valor reconocido.
- **NO verificado:** qué valor reconoce el Estudio de Costos vigente para una celda EDAG y una PMU.
  Sin ese número no se puede decir si 2.271 UF se reconoce entero.
- **NO verificado:** si el EDAG/PDCE de Santa Isabel está formalmente en el Informe SSCC como
  Nueva Infraestructura instruida. El CEN lo instruyó (DE 02069-25, DE 04573-25) y declaró el
  incumplimiento (DE 06813-26), pero el acto de reconocimiento es otro documento.

### Consecuencia comercial — esto es lo que cambia

El argumento de **"soy 76 % más barato"** se debilita: no es plata del cliente de su bolsillo, es
inversión reconocida. Lo que **sí** sigue doliendo, y no es recuperable:

- **El plazo y la sanción.** El CEN ya declaró el incumplimiento (DE 06813-26). Una multa no se
  reconoce por tarifa.
- **El sobreprecio no reconocido.** Si el CEN reconoce menos de lo que se pagó, esa diferencia
  la pone el coordinado durante cinco años.

---

## 6. Pendientes, en orden de retorno

1. **Agregar la garantía y los servicios adaptativos a la propuesta técnica.** Son las dos
   brechas donde perdemos por escrito y **ninguna tiene costo**: la garantía es de fábrica del
   proveedor del IED.
2. **Confirmar el retainer de guardia** con Operaciones (8.760 h ÷ 12 sitios × 15 %). Es el único
   SUPUESTO que sostiene las 301,6 UF/año. Con menos sitios, sube.
3. **Armar el cronograma de los 90 días** si el plazo va a comprometerse. Hoy no existe.
4. **Buscar el Estudio de Costos vigente** para saber qué reconoce el CEN por EDAG y por PMU.
5. **Commitear.** Todo `analisis/` está sin trackear. Separar en commits atómicos por análisis.

---

## 7. Errores cometidos en esta sesión (para no repetirlos)

- **Dije "el 21-oct se adjudicó".** El documento es un awarding request: se pidió autorizar, no
  se liberó. El usuario lo corrigió. No afirmar adjudicación sin verificar el estado real.
- **Dije "las 3.465 UF de exclusiones"** cuando eran **1.008,5 UF**. Las 3.465 son el monitoreo
  guardia del ítem B a cinco años. Mezclé dos cifras.
- **Presenté el paquete de SEIS como fuente del origen** sin verificar; el usuario aclaró que
  son cartas públicas al Coordinador y por eso citables.
- **Duplicación de párrafos** en la propuesta técnica al editar con patch: el bloque de "alcance"
  y el de "plazo" quedaron dos veces. Lo detectó el verificador.
- **Metí "Cuatro criterios" a mano** cuando el JSON tenía cinco. Ahora se deriva con `len()`.
- **Los verificadores fallaron varias veces por defectos del propio verificador**, no del código:
  contar `<td>` con el mismo patrón que `</td>`, comparar hash contra un archivo ya regenerado,
  y verificar literales del JSON en vez del HTML. Revisar el verificador antes de culpar al código.
- **`tablas.formatear()` de FelipeSaesa espera la tabla ya poblada**; hay que crear
  `rows=1+len(filas)` antes. Y `marcar_total` recibe el índice de la fila, no su cantidad.
- **Regla del proyecto que sigue vigente:** ningún número sin fuente; costo propio ÷ (1 − margen);
  el precio del competidor va aparte, nunca dentro del cálculo.

---

## 8. Comandos para retomar

```bash
cd ~/orca/projects/Satec
git status --short                    # todo sin commitear
make verify                           # 700 OK esperado en santa_isabel (del 02-nov)

# regenerar cada dashboard
~/.hermes/hermes-agent/venv/bin/python analisis/oferta_santa_isabel_260926/render.py
~/.hermes/hermes-agent/venv/bin/python analisis/mantenimiento_edag_replicable/render.py
~/.hermes/hermes-agent/venv/bin/python analisis/mejoras_vs_seis/render.py

# regenerar la propuesta técnica (usa el venv de FelipeSaesa, no el de Hermes)
cd analisis/propuesta_tecnica_edag
/Users/victorvilche/orca/projects/FelipeSaesa/herramienta/.venv/bin/python construir.py

# abrir los entregables
open -a "Google Chrome" analisis/mejoras_vs_seis/analisis_mejoras.html
open -a "Google Chrome" analisis/mantenimiento_edag_replicable/servicio_mantenimiento.html
open -a "Google Chrome" analisis/oferta_santa_isabel_260926/dashboard.html

# consultar la norma de tarifa en el corpus
sqlite3 ~/CONECTA_Proyecto/normativacen-respaldo/normativa_rag/chunks/normativa_chile.db \
  "SELECT chunk_text FROM chunks WHERE chunk_text LIKE '%2-28%' AND titulo LIKE '%NTSSCC%' LIMIT 2"
```

**Ojo con el entorno:** `gtimeout` no existe en este Mac. `sips` no convierte EMF: usar
`soffice --headless --convert-to png`. Los `.docx` se convierten a PDF con
`soffice --headless --convert-to pdf --outdir /tmp`.

---

## 9. La pregunta abierta para el próximo turno

**¿Qué valor reconoce el CEN por una celda EDAG y por una PMU?**

Con la norma identificada, el precio dejó de ser el argumento central: la inversión se reconoce por
tarifa. Lo que queda por saber es contra qué valor se compara. Si el Estudio de Costos vigente
reconoce menos de los 2.271 UF que se pagaron, el coordinado asume la diferencia durante cinco años
— y ese es un argumento distinto, verificable, que no depende de inflar una comparación.

Sin ese número no se puede afirmar nada sobre si el sobreprecio es recuperable o no.
