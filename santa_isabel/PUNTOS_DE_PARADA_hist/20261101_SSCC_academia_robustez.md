# PUNTO DE PARADA — Satec / Santa Isabel

**Fecha:** 01-nov-2026 · **Sesión:** 20261101_071237_b14f28 · **Contexto:** 90,6 %
**Lugar:** `~/orca/projects/Satec/santa_isabel/` (repo `~/orca/projects/Satec`, rama `main`)
**Próximo tema:** **Bombin (ValdiviaTech)** — ver sección 6.

El punto de parada anterior (30-oct, academia y catálogo SSCC) está archivado en
`PUNTOS_DE_PARADA_hist/20261030_SSCC_academia.md`. Sigue vigente en todo lo que no
contradiga este archivo.

---

## 1. Estado verificado al cerrar

```bash
cd ~/orca/projects/Satec/santa_isabel
make verify        # exit 0 · 590 chequeos OK (eran 410 antes de esta sesión)
make dossiers      # regenera los HTML de analisis/
```

Verificado con el exit real del comando (no del `tail`): **exit 0, 590 líneas OK, 0 FAIL**.
Los dos verificadores nuevos corren dentro de esa suite.

---

## 2. Qué se entregó y dónde está

### Análisis separados (lo nuevo)

Cada análisis es autónomo: dato, generador, verificador y salida en su carpeta.
No comparten pipeline con la licitación.

```
analisis/
  README.md                      índice y regla común
  scr/
    README.md                    qué es, cómo se opera, qué falta
    dato.json                    7 casos: tesis, números, refutación, pregunta
    generar.py                   → interno.html y cliente.html
    verificar.py                 119 chequeos · probado por mutación
    interno.html                 uso interno, casos desplegados
    cliente.html                 el que se envía, sin refutación ni citas
    fuentes/                     33 archivos primarios (ver su README)
  edag_postmortem/
    README.md                    qué es, fuentes, limitación declarada
    dato.json                    adjudicación + 9 hallazgos
    generar.py                   → dossier.html
    verificar.py                 61 chequeos · probado por mutación
    dossier.html                 el documento
```

### Lo anterior, sin cambios

Los cinco artefactos SSCC siguen en `out/`: `Academia_y_Catalogo_SSCC.docx`,
`servicio_sscc.svg`, `Licitacion_SSCC_ContourGlobal.docx`, `RFI_SSCC_CONECTA.docx` y
`preguntas_cliente.docx`. Todos también en `~/Desktop/`.

---

## 3. Los datos medidos (esto es lo valioso)

### Cómo se baja un anexo del CEN (descubrimiento reutilizable)

- Carta: `https://cartas.coordinador.cl/download_saved_file/<carta_id>`
- **Anexos: `https://cartas.coordinador.cl/download_anexos/<carta_id>/<n>`** (n desde 0).
  `download_saved_file` no trae anexos, y `/1` o `/2` dan 500.
- Para hallar los `<carta_id>` de las respuestas: buscar en
  `https://cartas.coordinador.cl/search?q=<correlativo>&model_type=todos` y parsear los
  `href="/download_saved_file/<id>"` de la tabla.
- Los anexos bajan **sin extensión**: `unzip`/openpyxl fallan hasta renombrarlos `.xlsx`
  (o `.zip` cuando es un paquete).

### Lo que respondieron las empresas al SCR (11 planillas)

| Planta | POI | SCR mín | X/R mín | Scc mín MVA | SCR máx |
|---|---|---|---|---|---|
| Talagante | MALLOCO 12 kV | 10,9 | — | 98,31 | 22,6 |
| Turquía | LAJA 13,8 kV | 12,0 | — | 17,83 | 19,2 |
| Independencia | PUNTA PEUCO 110 kV | 41,0 | — | 115,13 | 75,1 |
| Cara de Gallo | LORETO 15 kV | 18,4 | — | 51,7 | 18,4 |
| Coyunche | EL AVELLANO 15 kV | 17,8 | — | 49,88 | 17,8 |
| Mercurio | SANTA ELVIRA 15 kV | 19,4 | — | 97,17 | 40,6 |
| Puelche Solar | DUQUECO 23 kV | 23,6 | — | 61,35 | 54,7 |
| Lomas de Duqueco | Los Ángeles Sur 66 kV | 5,85 | 10 | 24,6 | 5,94 |
| Malleco Norte | Agua Buena 220 kV | 5,66 | 10 | 19,55 | 22,25 |
| Malleco Sur | Surco y Semilla 220 kV | 5,66 | 10 | 19,55 | 22,25 |
| Negrete | NEGRETE 66 kV | 5,86 | 10 | 21,1 | 7,79 |

- **11 de 11 respondieron "No"** en el ítem 10: no pueden bajar el SCR mínimo tocando el inversor.
- **7 de 11 dejaron vacío el X/R** (ítems 5 y 8).
- **7 de 11 cuadran** (SCR = Scc/Sn, ±0,2 %). **Las 4 de WPD no**: la planta implícita
  pasa de 3,6 a 36 MVA entre mínimo y máximo.

### La adjudicación EDAG de Santa Isabel

```
SeisNRG (adjudicado)   1.920 UF + 351 UF PMU = 2.271 UF s/IVA   (2.284,80 UF con IVA)
Conecta Ingeniería     1.440,5 UF s/IVA                          (1.714,20 UF con IVA)
Net amount declarado   95.602,54 USD
Mantenimiento 5 años   1.270 UF/año → 6.350 UF = 261.585.393 CLP
```

Costos propios de CONECTA para ese alcance (435 BOMs dedup por OT): costo 1.229,5 UF,
venta por casuístico 1.635,4 UF. **La oferta presentada dejó 15,7 % de margen** contra
34,9 % de mediana de la línea EDAG.

### Corpus SSCC (del punto de parada anterior, sigue vigente)

13.915 cartas del Coordinador; 2.619 de Servicios Complementarios de 206 empresas.
Control de tensión y reactiva es el tema Nº1 (462 cartas). Ojo: `cartas_sscc_cen.json`
(2.356 registros) es **solo 2025**; el universo completo es `cartas_cen_full_20261029.json`.

---

## 4. Las reglas que gobiernan este proyecto

1. **Ninguna afirmación sin fuente.** Toda pieza lleva sello MEDIDO / DEL_CLIENTE / SUPUESTO.
2. **Una cifra, un solo origen.** Los conteos salen de los `dato.json`; nunca a mano dos veces.
3. **Los verificadores se prueban por mutación.** Un verificador que solo pasa no vale.
4. **Nunca comparar un prefijo en HTML escapado.** Se comparaban 45 caracteres y el
   apóstrofe `&#x27;` cortaba la ventana: se colaba la refutación entera. Ahora se compara
   el texto completo, con `html.escape` / `html.unescape` en ambos lados.
5. **Los análisis no comparten pipeline con la licitación.** Cada uno en su carpeta, con
   sus propias funciones de ruta (no importan `src/paths.py`).
6. **Cuidado con los falsos verdes** (del parada anterior): anclar los conteos y exigir
   que ninguna evidencia esté vacía.

---

## 5. Errores cometidos en esta sesión (para no repetirlos)

- **Reporté "exit 0" leyendo el exit del `tail`, no del script.** El verificador salía 1.
  Si se pipea, el exit es del último comando de la tubería.
- **Un patch unió dos líneas y rompió un verificador** (`SyntaxError`). Si el patch toca
  el final de una sentencia, releer el archivo antes de aplicarlo.
- **Metí nombres de terceros en los "números"** y salieron al documento del cliente. Los
  nombres iban en `fuente_txt`, que solo ve el interno. El verificador lo cazó.
- **Escribí "233 UF no cobradas" en el primer borrador** de H3; el cálculo da 151 a 182.
  Calcular antes de escribir el número en el dato.
- **Conté el subtotal de servicio sin los equipos** en H2: daba 28,1 % de margen cuando
  el correcto es 15,7 %. Recalcular después de cada corrección.
- **Dije "falta una suite formal" cuando en realidad los verificadores no estaban en el
  Makefile.** Estaban escritos pero nadie los llamaba: un bug latente. Ya están en
  `build` y en `verify`.
- **Casi sobrescribí este archivo sin leerlo.** El bloqueo de escritura lo evitó; se
  archivó el anterior y se escribió el nuevo con lo vigente preservado.

---

## 6. Próximo tema: BOMBIN (lo verificado, para no re-descubrirlo)

Repo: `~/orca/projects/ValdiviaTech/bombin` (Python stdlib + SQLite + API REST).

- `data/sen.db`, conteos reales por tipo: 19.317 desconectadores, 14.430
  trafos-corriente, 9.334 interruptores, **3.766 barras**, 2.919 tramos, 2.110
  trafos-2d, 1.640 unidades generadoras, 1.272 subestaciones, 1.242 líneas,
  **464 bancos de condensadores**, 373 trafos-3d, **152 reactores**.
- **La API de InfoTécnica NO trae impedancias.** Verificado contra la API viva: el
  registro completo de un trafo son 18 campos, sin Z%, sin R/X, sin Skss. Probados
  `parametros`, `transformadores-2d-parametros`, `lineas/3/parametros`, `modelos`,
  `openapi.json` → 404. La potencia del trafo solo está como texto en el nombre
  ("PLANTA ARAUCO 69/13.8KV 40MVA 1").
- Las tablas `geo*` y `cumplimiento*` son de otra fuente (IDE Energía, no InfoTécnica).
- **El padrón de barras con ID que Bombin no tiene está en
  `analisis/scr/fuentes/anexos/DE02631-25_anexo0.xlsx`, hoja `Informacion Barras`.**
  Es el punto de enganche más barato que apareció en la sesión.
- La skill `calculating-short-circuit` tiene el motor verificado: pandapower
  `calc_sc` (IEC 60909). Ojo: **pypowsybl no resuelve cortocircuito**; y
  `calc_sc` devuelve `None`, el resultado se lee en `net.res_bus_sc`.

Nada se decidió sobre Bombin en esta sesión.

---

## 7. Lo que quedó pendiente (en orden de retorno)

1. **Bombin** — es lo que sigue, por decisión del usuario.
2. **Texto del art. 3-8 de la NTSyCS.** Ninguno de los 33 archivos lo contiene; la carta
   solo lo referencia. Buscar en el repositorio de la CNE.
3. **IEEE Std 2800-2022 sección C 2.2** (de pago; ver copia institucional).
4. **La carta de valores de una sexta empresa** que el usuario mencionó: no llegó.
5. **BOM de la oferta EDAG de CONECTA.** Sin él, H2 y H3 del post-mortem son supuesto.
6. **Regla de precio en la skill de cotización**: costo medido + margen de la línea, y si
   se baja, queda por escrito. (El usuario dijo "dejalo ahí".)
7. **Las tres puertas de H8** para vender en la cuenta ya adjudicada: EFP/ET/ECAP,
   enlaces Engie en S/E Antofagasta, adecuaciones de SCADA.
8. **Del parada anterior, sigue abierto:** precios por pieza del catálogo LEGO,
   audiovisual de la academia, y los nombres de Elaboró/Revisó/Aprobó.

---

## 8. Comandos para retomar

```bash
cd ~/orca/projects/Satec/santa_isabel
git status                       # hay archivos nuevos sin commit
make verify                      # 590 chequeos, exit 0 esperado
make dossiers                    # regenera analisis/**/*.html
open -a "Google Chrome" "$PWD/analisis/scr/interno.html"
open -a "Google Chrome" "$PWD/analisis/edag_postmortem/dossier.html"

# Bombin, el próximo tema
cd ~/orca/projects/ValdiviaTech/bombin
python3 -m bombin.run serve --port 8787
sqlite3 data/sen.db "select tipo,count(*) from instalaciones group by tipo order by 2 desc;"
```

**Pregunta abierta para el próximo turno:** en Bombin, ¿las impedancias se piden al
coordinado —fuente correcta, pero requiere gestión— o se arman con valores típicos y se
declaran como SUPUESTO? Esa decisión define si lo que sale es un estudio o una estimación.
