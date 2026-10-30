# HANDOFF — Licitación SSCC Central Santa Isabel

**Fecha de cierre de sesión:** 29-oct-2026, ~19:15
**Motivo:** reinicio de sesión
**Estado:** matriz de cumplimiento HECHA y verificada. Cotización CALCULADA y verificada.
Falta el HTML de la cotización y las decisiones de §7.

---

## 1. Qué se está haciendo, en una frase

Armar la propuesta para licitar la verificación de Servicios Complementarios de la Central
Santa Isabel (PFV Santa Isabel, TSGF SpA): **matriz de cumplimiento** de los 8 entregables de
las Bases + **cotización** con HH, logística, hardware y precio.

---

## 2. Archivos

**Todo vive en el repo Satec:** `~/orca/projects/Satec/santa_isabel/`
(antes estaba suelto en `~/Downloads/matriz_santa_isabel/`, sin git y con 11 archivos planos).

```
santa_isabel/
  Makefile                   make = build + verify. make abrir = abre los HTML
  README.md                  estructura y fuentes
  src/                       lo que calcula y genera
    paths.py                   TODAS las rutas acá. Nada hardcodeado
    matriz.py                  matriz de cumplimiento
    cotizar.py                 cálculo económico
    cotizacion_html.py         HTML de la cotización
    extraer_hh_fases.py        lee la hoja 'Calculo HH' de los BOMs reales
    ingenieria.py              HH por fase × rol, equipos
    arquitectura_svg.py        diagrama de señales (SVG)
    ingenieria_html.py         HTML de ingeniería
  data/                      JSON intermedios + el crudo de los BOMs
  out/                       HTML y SVG (se regeneran, no se editan)
  verify/                    un verificador por artefacto
  docs/                      este archivo y la aritmética de las HH
```

Los artefactos de `out/` se generan SIEMPRE desde `src/`. Nunca editar el HTML a mano.

**Los `.html` se generan SIEMPRE desde su `.py`.** Nunca editar el HTML a mano: se pisa.
Los dos scripts de verificación ya NO están en el directorio temporal (se podaba). Quedaron
junto al proyecto.

### Fuentes de datos
```
Bases:      /Users/victorvilche/Downloads/Bases_Licitacion_SSCC_Central_Santa_Isabel_Rev0.pdf
            (7 págs. La copia "(1).pdf" es idéntica byte a byte, MD5 9016eef8df5a3546737e035b449569de)

Expediente: /Users/victorvilche/CONECTA_Proyecto/CONECTA_Conocimiento/expedientes_cen/sscc_cruce/
            expedientes/1651_PFV_SANTA_ISABEL/   → 8 PDFs completos + manifest_faltantes.json

HH/tarifas: /Users/victorvilche/CONECTA_Proyecto/CONECTA_Conocimiento/prellenado_config_v2.json
HW:         /Users/victorvilche/CONECTA_Proyecto/CONECTA_Conocimiento/costos_hardware.json
Cartas CEN: /Users/victorvilche/CONECTA_Proyecto/CONECTA_Conocimiento/cartas_sscc_cen.json (2.356)
Repo:       /Users/victorvilche/orca/projects/Satec/   (4 archivos sin commit, nada tocado)
```

---

## 3. LA COTIZACIÓN — resultado actual (verificado)

CONECTA es **integrador**: el hardware va dentro del alcance, no como ítem aparte.

**REGLA (corregida por Victor en esta sesión, ya escrita en la skill `conecta-cotizacion-workflow`):**
*"recuerda que nosotros somos integradores, entonces vendemos todo, los equipos etc"*.
Una cotización CONECTA separa **servicio** y **hardware** como bloques del MISMO precio, nunca
como "esto lo pones tú". Costo de hardware desde `costos_hardware.json` (medido), no desde el
precio de referencia de la skill; cada ítem con su `n`; el que no tiene muestra se marca `sin n`.

```
SERVICIO CONECTA (margen 40%)
  HH servicio           885,4 h
  HH logística           64,0 h
  HH TOTAL              949,4 h
  Costo                 699,8 UF
  Venta servicio      1.166,3 UF

HARDWARE (margen 44,4% = mediana de la línea RTU)
  Medidor SATEC PM180        US$  3.000     75,0 UF   [SIN muestra n]
  RTU Orion LX+              US$ 11.115    277,9 UF   [n=8]
  GPS Kronos                 US$  1.875     46,9 UF   [n=45]
  Gabinete Rittal            US$  2.850     71,2 UF   [n=70]
  Switch industrial          US$  3.243     81,1 UF   [n=22]
  Importación                US$    742     18,6 UF   [n=166]
  Costo total                US$ 22.825    570,6 UF
  Venta hardware                         1.026,3 UF   = CLP $42.321.543

TOTAL INTEGRADOR
  Costo               1.270,4 UF
  VENTA               2.192,6 UF   = CLP $90.416.268
  Margen                922,2 UF   (42,1%)

UF usada: 41.237,01 (mindicador.cl, 29-oct-2026) · UF/USD: 40 (regla CONECTA)
```

### Por entregable

| # | Entregable | HH | UF venta | Ancla / fiabilidad |
|---|---|---|---|---|
| 1 | Diagnóstico SSCC | 64,0 | 76,8 | Otros n=102 · MEDIDO |
| 2 | Protocolos (6 servicios) | 96,0 | 115,2 | Otros n=102 ×1,5 · MEDIDO |
| 3 | Integración AGC/SCADA/ED | 131,0 | 144,1 | SCADA n=23 · MEDIDO |
| 4 | Ensayos en terreno | 402,4 | 402,4 | EDAG n=12 ×0,75 · EXTRAÍDO (n bajo) |
| 5 | Informe SSCC | 64,0 | 76,8 | Otros n=102 · MEDIDO |
| 6 | Estudio SCR/XR | — | **FUERA** | Se cotiza aparte, adjudicado directo a USACH |
| 7 | Matriz 3-8 e IBR | 64,0 | 76,8 | Otros n=102 · MEDIDO |
| 8 | Soporte CEN (2 ciclos) | 64,0 | 76,8 | Otros n=102 · MEDIDO |

### Logística (PMU zona Norte, n=37 — MEDIDA)
2 vuelos · 2 montajes · 2 instalaciones · 1 transporte · 1 prevencionista → 64 h, 44,8 UF

---

## 4. Lo que está HECHO y verificado

- Bases leídas íntegras (7 págs., tablas reconstruidas con layout).
- **Expediente completo 8/8**, bajado y leído. (Antes eran 3 de 8.)
- Matriz de cumplimiento: 6 secciones renderizando en navegador real.
- Cotización: 949,4 HH totales, 2.192,6 UF, margen 42,1%.
- Ambas verificaciones en verde (26 y 33 chequeos, exit 0).

---

## 5. PENDIENTE DE CÓDIGO

### 5.0 Ingeniería de la oferta — HECHO
`ingenieria.py` → `ingenieria_data.json` → `gen_ingenieria.py` → `ingenieria_santa_isabel.html`.
HH por fase × rol (435,2 medidas + 369 de tareas nuevas = 804,2), arquitectura de 5 capas y
BOM de equipos (US$28.921 ≈ 723 UF). La aritmética está en `COMO_SE_CALCULARON_LAS_HH.md`.

**Dato nuevo que hay que usar en la próxima sesión:** las HH ya no salen del tarifario
(mediana por línea) sino de la hoja `Calculo HH` de los BOMs reales. `extraer_hh_fases.py`
lee esa hoja y `hh_fases_medido.json` guarda el crudo. La cotización (`cotizar.py`) todavía usa
las medianas de línea: si se quiere alinear, hay que re-anclar `cotizar.py` a `ingenieria_data.json`.

### 5.1 HTML de la cotización — HECHO
`gen_cotizacion.py` → `cotizacion_santa_isabel.html`. Verificado: 26 chequeos, exit 0.
Renderiza: hero con el total, tabla por entregable con ancla y fiabilidad, logística,
hardware con su `n`, y las dos advertencias (tarifa 2023 + medidor sin muestra).

### 5.2 En `gen_matriz.py`: `DOCS` definido pero NO inyectado — HECHO
`"docs": DOCS` en `DATA` + sección "Expediente técnico" (`#docs`) + render JS.
Verificado: 31 chequeos, exit 0.

### 5.3 En `gen_matriz.py`: el campo PPC quedó obsoleto — HECHO
`ACTIVO["ppc"]` ahora dice EXISTE, con la cita del doc 344920 y el muestreo de 1 s.
El chequeo del verificador se invirtió en consecuencia.

### 5.4 En `gen_matriz.py`: faltan tres procesos ya aceptados por el CEN — HECHO
Los tres ya están en `DOCS` (291318, 291319, 377603) y ahora se ven en la tabla `#docs`.

---

## 6. Hallazgos del expediente que cambian la oferta

| Hallazgo | Fuente | Impacto |
|---|---|---|
| Estudio P-Q DIgSILENT, 62 págs: recomienda **banco ≥13 Mvar + OLTC 17 pasos + setpoint 1,05 pu** | doc 262443 | El art. 3-8 (Gap 10) ya está calculado. Verificar si se instaló. |
| Pérdidas reactivas ~30 Mvar en trafo de poder, ~9 Mvar en los de inversor | doc 262443 | Explica el banco. |
| Operación nocturna simulada: **V máx = 1,00049 pu** | doc 262443 | **Dato directo del Gap 8 (Qnight).** |
| Medidor de ensayo: **Janitza UMG 510**, ±0,1 % | doc 344920 | Para CPF falta verificar ±10 mHz. |
| PPC con SCADA muestreando a 1 s | doc 344920 | El PPC existe. |
| 190,0152 MWp / 158,75 MWac · Antofagasta, 30 km N de María Elena · S/E **Ana María** (1½ interruptor), línea 220 kV | doc 262443 | Coordenadas reales. |

**El hallazgo incómodo:** los dos documentos técnicos que resuelven los gaps 8 y 10 **los hizo
Estudios Eléctricos** — dueña de Saturn 2e. PM: Diego Perrone. Gerente de estudios: Alejandro Musto.
El incumbente **ya modeló esta planta en DIgSILENT**.

---

## 7. DECISIONES ABIERTAS

1. **¿Se instaló el banco de 13 Mvar?** Define si el Gap 10 sigue abierto.
   Vías: sección 4 del estudio P-Q (validación de recomendaciones, pág. 54); preguntar al Mandante;
   o buscar el banco en InfoTécnica tipo `bancos-condensadores` para S/E Ana María.

2. **USACH.** "Podrían hacerlo, falta confirmar capacidad y herramientas (PowerFactory/PSCAD)."
   Sin confirmación escrita no se ofrece SCR/XR. Falta definir la figura contractual
   (entidad / spinoff / honorarios): las Bases exigen declarar subcontrato con empresa, actividad y %.

3. **La fecha de cierre real.** El PDF dice 16-oct-2026 18:00 y es idéntico al original. Hoy es 29-oct.
   Hace falta la nueva fecha **por escrito** antes de comprometer recursos.

4. **Tarifa HH de ago-2023.** Se decidió usarla igual, advirtiéndolo. Afecta el margen real
   (no el precio en UF, que se reajusta solo). El archivo ya trae la nota: *"Tarifa familia A
   'ACTUALIZADO AGOSTO 2023' — REVISAR desactualización"*.

---

## 7.tris Hoja de estilo de propuesta — HECHO (en las preguntas)

`src/estilo.py` replica el design system de las memorias de cálculo del proyecto
SE Automática (`FelipeSaesa/herramienta/equipos_patio/estilo/paleta.py`): azul marino
`#1F3864` de títulos, celeste `#3FA9BE` de acento, tablas con filete grueso arriba y
abajo sin líneas verticales, encabezado azul con texto blanco y filas alternas tenues.
Arial, hoja A4, portada con bandas.

Se reproduce en HTML y NO se importa desde ese repo: la propuesta tiene que armar
aunque el otro proyecto no esté en disco.

**Aplicado a `preguntas.html`**: ahora es un documento con portada, encabezado de tres
casillas, títulos numerados (1, 1.1, 2.1…) y pie de página.

**PENDIENTE:** `matriz.html`, `cotizacion.html` e `ingenieria.html` siguen con el diseño
oscuro anterior. No es cambiar la hoja de estilo: cada uno tiene su propio CSS con clases
distintas (`.kpi`, `.card`, `.badge`, `.f`) y hay que rehacer su estructura. Va por bloques.

## 7.quinquies RFI genérica de SSCC — HECHO

`out/RFI_SSCC_CONECTA.docx` — plantilla reutilizable para cualquier instalación sujeta a
verificación de SSCC. **31 preguntas en 6 bloques**, con los logos CONECTA.

- `src/rfi.py` → `data/rfi_sscc.json`: los datos y las 31 preguntas.
- `src/rfi_docx.py` → el .docx. **Reutiliza la maquinaria de `preguntas_docx.py`** (bandas,
  logos, tablas, encabezado, pie): la importa, no la copia.
- `verify/rfi.py`: la compuerta. Falla si aparece Santa Isabel, TSGF, Saturn, un número del
  expediente o cualquier Gap numerado. Probado por mutación.

**Cobertura elegida con el corpus, no a ojo.** De las 2.356 cartas SSCC (349 empresas), los
temas con más peso son control de tensión (396 menciones), BESS (277), solar (110) y eólico (64).
Por eso el cuestionario cubre CPF, CSF-AGC, control de tensión y modelos —y pregunta por
almacenamiento— en vez de ser un formulario de planta solar.

**El mandante y la instalación quedan como campo a completar** en portada y encabezado.

## 7.quater Documento para el cliente — HECHO

Hay DOS artefactos y no se deben confundir:

| Archivo | Para quién | Qué trae |
|---|---|---|
| `out/preguntas.html` | **interno CONECTA** | análisis: por qué se pregunta y qué pasa si dicen «no» |
| `out/preguntas_cliente.html` | **para enviar al Mandante** | carta con membrete, 26 preguntas y su referencia. Nada más |

`src/preguntas_cliente.py` toma el interno y produce la versión que sale.
`src/preguntas_cliente_html.py` la compone con la hoja de estilo de propuesta.

**Lo que NO lleva el documento del cliente:** el efecto de una respuesta negativa, el
nombre del incumbente (Saturn 2e / Estudios Eléctricos), el estado de la licitación, los
supuestos de CONECTA, ni campos para que el cliente escriba (decisión de Victor: no
responden por escrito sobre eso).

**Cinco preguntas reformuladas** para no exponer el análisis: A1 (fecha), A2 (incumbente),
A3, E5 y F2. El texto original queda en `data/preguntas.json` y `verify/preguntas_cliente.py`
comprueba que la versión interna no se cuele en la del cliente.

## 7.bis Set de preguntas al Mandante — HECHO

`src/preguntas.py` → `data/preguntas.json` → `src/preguntas_html.py` → `out/preguntas.html`.
**26 preguntas en 6 bloques; 15 bloqueantes** (sin respuesta no se puede cerrar la oferta).
Cada una declara el gap que cierra, su fuente y qué pasa si la respuesta es «no».

Cobertura verificada por `verify/preguntas.py`: Gap 8 (4), Gap 9 (5), Gap 10 (4), Gap 13 (1),
Gap 14 (2), más plazo, ventanas, contrato y admisibilidad. El verificador **falla** si un gap
de las Bases queda sin pregunta —probado por mutación, no solo asumido.

## 8. Lo que NO está hecho

- Oferta técnica redactada (metodología, alcance por fase, exclusiones, matriz de cumplimiento formal).
- **Carta Gantt / programa con ruta crítica** — las Bases lo exigen como sección obligatoria.
- Contacto con TSGF: el lead 1651 existe en el pipeline pero **sin email**.
- Nada commiteado. El repo Satec sigue con sus 4 archivos originales sin commit.

---

## 9. Contexto de negocio

- Mercado: 108 centrales con obligación SSCC, 32 centros de control, **18 operan plantas de
  terceros**; los 3 más grandes (ENORCHILE 19 plantas, RELIABLE 10, ENFRAGEN 8) no tenían
  contacto en el pipeline.
- **Saturn 2e cubre solo CPF** (1 de 4 SSCC). Santa Isabel se verifica por **CSF-AGC** (carta
  DE06777-26), que Saturn 2e no cubre. Es el argumento de venta central.
- Carta DE05186-26 (04-ago-2026): el CEN le imputa **incumplimiento de plazos** en CSF.

---

## 10. Cómo retomar

```bash
cd ~/orca/projects/Satec/santa_isabel
make            # construye los 4 artefactos y corre los 5 verificadores
make abrir      # abre los tres HTML en Chrome
```

Artefactos en `out/`: `matriz.html`, `cotizacion.html`, `ingenieria.html`, `arquitectura.svg`,
`preguntas.html`.
Los seis verificadores (31 / 33 / 25 / 87 / 19 / 28 chequeos) viven en `verify/`. Última corrida: TODO OK.

Lo más importante: **decisión 1** (banco de 13 Mvar), porque define el alcance.
Pendiente de contenido: Carta Gantt con ruta crítica (las Bases la exigen) y la oferta técnica redactada.
