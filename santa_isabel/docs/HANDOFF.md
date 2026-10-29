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

## 2. Archivos (todos en `/Users/victorvilche/Downloads/matriz_santa_isabel/`)

```
gen_matriz.py              generador de la matriz de cumplimiento
matriz_santa_isabel.html   artefacto de la matriz   ← se genera desde el .py, NO editar a mano
verificar.py               verificación de la matriz (26 chequeos, en disco)

cotizar.py                 cálculo de la cotización (determinístico, sin LLM)
cotizacion_data.json       salida de cotizar.py
gen_cotizacion.py          generador del HTML de la cotización
cotizacion_santa_isabel.html  artefacto de la cotización (2.192,6 UF / CLP $90.416.268)
verificar_cotizacion.py    verificación del cálculo (33 chequeos, en disco)
verificar_html_cotizacion.py  verificación del HTML (26 chequeos, en disco)

HANDOFF.md                 este archivo

extraer_hh_fases.py        extractor de la hoja 'Calculo HH' de los BOMs reales
hh_fases_medido.json       crudo: HH por fase y tarea de 13 BOMs

ingenieria.py              HH por fase × rol, arquitectura y BOM de equipos
ingenieria_data.json       salida de ingenieria.py
gen_ingenieria.py          generador del HTML de ingeniería
ingenieria_santa_isabel.html  artefacto (804,2 HH + 723 UF de equipos)
verificar_ingenieria.py    verificación de la ingeniería (87 chequeos, en disco)
COMO_SE_CALCULARON_LAS_HH.md  la aritmética, con los ejemplos de BOM
```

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
cd /Users/victorvilche/Downloads/matriz_santa_isabel
PY=/Users/victorvilche/.hermes/hermes-agent/venv/bin/python

$PY gen_matriz.py && $PY verificar.py                        # matriz (31 chequeos)
$PY cotizar.py && $PY verificar_cotizacion.py                # cálculo (33 chequeos)
$PY gen_cotizacion.py && $PY verificar_html_cotizacion.py    # HTML cotización (25 chequeos)
$PY ingenieria.py && $PY gen_ingenieria.py                    # HH por fase × rol + equipos
$PY verificar_ingenieria.py                                   # ingeniería (87 chequeos)

open -a "Google Chrome" "$PWD/matriz_santa_isabel.html"
open -a "Google Chrome" "$PWD/cotizacion_santa_isabel.html"
```

Los tres verificadores viven junto al proyecto (no en el temporal, que se poda).
Última corrida de los tres: TODO OK.

Lo más importante: **decisión 1** (banco de 13 Mvar), porque define el alcance.
Lo siguiente del código es mecánico: §5.2 (`DOCS` sin inyectar), §5.3 (PPC obsoleto), §5.4 (procesos CEN).
