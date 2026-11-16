# PUNTO DE PARADA — Satec / Santa Isabel · Campaña EDAG y propuesta molde B

**Fecha:** 02-nov-2026 · **Sesión:** 20261102_070217_54d7b6
**Contexto medido:** 227.396 / 128.000 tokens (177,7 %) — hay que reiniciar con `/new`
**Lugar:** `~/orca/projects/Satec/santa_isabel/` (repo `~/orca/projects/Satec`, rama `main`, último commit `2ab5825`)
**Estado:** **nada de esta sesión está commiteado.**

El punto de parada anterior está en `PUNTO_DE_PARADA.md` (01-nov, sesión SSCC/academia) y sigue
vigente en todo lo que no contradiga este archivo. Este lo reemplaza como punto de entrada.

---

## 1. Estado verificado al cerrar

```bash
cd ~/orca/projects/Satec/santa_isabel
make verify      # EXIT 0 · 700 OK · 0 FAIL
```

Verificado con el exit real del comando, no del `tail`.

Los dos análisis nuevos de esta sesión (`campania_edag` y `propuesta_sonnedix/tabla de resultados`)
se verificaron con scripts ad-hoc, no con `make verify`: no existe comando canónico que los cubra.

---

## 2. Lo que se hizo en esta sesión

### A. Análisis de la oferta de SEIS — 17 errores

Documento de entrada: `analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf`
(22 páginas, leídas completas, incluidas las que solo tienen imagen: página 3 awarding request,
página 4 Anexo F, página 19 tabla de equipo de trabajo).

Los 17 errores están en `analisis/campania_edag/dato_campania.json`, cada uno con cita textual,
página y consecuencia. Los más duros:

- **Plazo:** la carta al CEN dice 120 días; la propuesta dice 140.
- **Condición del plazo:** "considerando realizar un único proyecto por los cuatros sitios en conjunto"
  — una condición que nunca se cumple, y que da defensa escrita para ampliar plazo.
- **Precio revisable:** "cualquier adjudicación parcial anulará estos precios y requerirá una
  revalorización formal".
- **Baterías:** excluye el reemplazo de rectificador/banco de baterías y el mismo anexo exige
  8 horas de respaldo para la PMU.
- **PMU sin mantenimiento:** el Anexo II cubre solo la Celda Local EDAG. La PMU (351 UF) no tiene
  SLA, ni repuestos, ni obsolescencia en ningún contrato.
- **SLA sin penalidad:** 692 UF/año de guardia 24×7, cero cláusulas de penalidad, y cada salida
  a terreno es correctivo a 111 UF por evento.
- **Personal fuera de Chile:** el literal (f) dice "No se considera personal local para
  supervisión de faena" contra un SLA de arribo en 24 horas.

### B. Dossier de campaña HTML

`analisis/campania_edag/campania.html` (48 KB, 9 secciones, 17 bloques expandibles, 4 guiones de
conversación). Regenerable con `make dossiers`, verificado dentro de `make verify` con 65 chequeos.

El candado: cada cita tiene que existir literalmente en el PDF. Probado por mutación.

### C. Propuesta Santa Isabel sobre molde B

`analisis/propuesta_sonnedix/` — `calcular.py`, `propuesta_sonnedix.json`, `resultados.html`.

Molde B = BOM de mantenimiento EDAG de South Energy (`260125 - South Energy - Mtto EDAGxCE Rev 0.xlsm`,
hoja "Calculo HH"). Toda hora sale de esa planilla:

```
Visita preventiva            36 h
Visita preventiva 2          18 h
Visita correctiva (1/año)    72 h
Reportes                     36 h
Soporte remoto anual         24 h
Retainer 8x5 (SUPUESTO)     109,5 h
TOTAL                       295,5 h
```

| Concepto | UF | CLP |
|---|---|---|
| Costo (0,7 UF/h) | 206,8 | 8.519.033 |
| **Mantenimiento anual** (margen EDAG 34,9 %) | **317,7** | 13.087.509 |
| Mantenimiento 5 años | 1.588,5 | 65.437.543 |
| Implementación EDAG + PMU (heredada de propuesta 2027) | 1.621,6 | 66.801.082 |
| **Total primer año** | **1.939,3** | 79.888.591 |

Contraste con SEIS: −952,3 UF al año (**−75,0 %**) y −4.761,5 UF a cinco años.

### D. Lo que se descartó y por qué (para no repetir la búsqueda)

- **Molde A (Repsol/Metlen, 169 HH):** 9 h por visita, media jornada. No alcanza para diagnóstico
  con falla en un sitio sin personal local.
- **Molde C (Sonnedix/Mainstream, 1.223 HH):** son tres parques en una sola OT. Por celda ≈408 h,
  no aplica a un sitio único.
- **El BOM de Sonnedix tiene la columna de costos en `#REF!`.** Sirve para leer actividades, no plata.

---

## 3. El tema del Plan de Defensa contra Contingencias Extremas — CERRADO

**Lo que existe (MEDIDO):** el PDCE del SIC tiene tres fases, documentadas en el
`EE-ES-2016-1462-RC` del Coordinador (pág. 27, 09-mar-2017):

- Fase 1 — Quillota-Polpaico 2x220 kV → `EE-ES-2011-238 ... revB`
- Fase 2 — Charrúa-Ancoa 2x500 kV → `EE-ES-2011-385 revD`
- Fase 3 — San Luis-Quillota 2x220 kV → `EE-ES-2012-021 ... fase 3 revB`

Y el propio informe dice: "durante los años 2013 y 2014 se realizó una verificación actualización
de estos esquemas". **Ese es el "2014".**

**Los informes los escribió Estudios Eléctricos S.R.L. de Rosario**, no CONECTA. Verificado en las
portadas de los dos primeros. Cero menciones reales a CONECTA en los tres documentos.

**Lo que sí es nuestro y está verificable en Odoo (OT vigentes hoy):**

```
8141-07 - Transelec - Extensión Mtto PDCE Fase 1 y 3      2025-05-22
8162-01 - Metro S.A - Mantenimiento PDCE San Luis         2025-05-22
8370-00 - CELEO - Mantenimiento PDCE 2° Semestre          2025-10-01
8394-00 - CELEO - Mantenimiento PDCE 1° Semestre          2026-03-23
```

**Facturación POSTED en OT de EDAG/EDAC/PDCE: 206.342.155 CLP en 32 facturas** (medido con
`account.move.line.analytic_distribution`, no con el nombre de la OT).

**La autoría del automatismo original de 2014 NO está verificada.** Odoo arranca en feb-2025, en el
Mac no hay BOMs anteriores a 2021, y la ficha de experiencia (`Proyectos EDAGxCE - CONECTA SA.pdf`)
no lo menciona. **NO usar esa afirmación en la campaña** hasta confirmarla.

---

## 4. Las reglas de este proyecto (siguen vigentes)

1. **Ninguna afirmación sin fuente.** Sellos MEDIDO / DEL_CLIENTE / SUPUESTO.
2. **Una cifra, un solo origen.** Desde los `.json`, nunca a mano.
3. **Los verificadores se prueban por mutación.**
4. **El documento del cliente no delata la fuente interna.** Candado con lista de términos.
5. **Los análisis no comparten pipeline con la licitación.** Cada uno en su carpeta.
6. **El precio no se fija por lo que cobra el competidor.** Costo propio ÷ (1 − margen de la línea).
7. **El precio del competidor se publica aparte** (clave `contraste_seis`), nunca dentro del cálculo.
8. **Una hora sin BOM de origen no se cotiza.** Si no está en una planilla propia, es SUPUESTO y se dice.

---

## 5. Errores cometidos en esta sesión (para no repetirlos)

- **Leí la columna de costos de un BOM de Sonnedix con `#REF!`** y casi la uso como precio. La
  planilla está rota; sirve para actividades, no para plata.
- **Confundí `purchase_orders_count` con las OC del cliente.** Ese campo son las OC de compra de
  CONECTA. Las OC de venta van por `account.move` con `analytic_distribution`.
- **Reporté como aplicado un cambio que no se había escrito** (el KPI de la campaña): corrí el
  script desde otro directorio. Lo detectó el verificador. Corregido.
- **Escribí tres veces el mismo verificador de más.** Con `mktemp -t` y `rm` en el mismo comando
  alcanza; no hay que repetirlo para "confirmar".
- **Busqué "CONECTA" con `grep` en PDFs y salió positivo falso:** la palabra "desconecta" partida
  en el salto de línea da "conecta". Buscar con límite de palabra, no substring.
- **`~/Documents` tiene los nombres de carpeta en NFD** (Unicode descompuesto): las rutas con
  acentos fallan aunque se vean igual. Usar `glob` con comodín, no la ruta escrita a mano.
- **`web_search` y `web_extract` están caídos** en este perfil (proveedor "deepseek" no registrado).
  Y coordinador.cl bloquea el navegador automatizado con Cloudflare.

---

## 6. Pendiente, en orden de retorno

1. **Decidir si la propuesta sale con molde B tal como está** (317,7 UF/año) o si primero se
   confirma el retainer de monitoreo con Operaciones. El retainer es el único SUPUESTO de la
   propuesta: 8.760 h ÷ 12 sitios × 15 %. Con menos sitios en cartera, sube.
2. **Decidir el envío** de la propuesta a Pablo Cortés (TSGF). El dossier de campaña está listo y
   sin rastros internos.
3. **Confirmar la autoría del automatismo de 2014** antes de usarlo como credencial. Sin documento,
   no se dice.
4. **Commitear.** Todo está sin versionar: `analisis/campania_edag/`, `analisis/propuesta_sonnedix/`,
   `analisis/propuesta_2027/`, `Makefile`. Separar en commits atómicos por análisis.
5. **Regenerar el dossier de campaña** incorporando las cuatro OT del PDCE como credencial
   verificada (hoy no están dentro del HTML).
6. **Del parada del 01-nov, sigue abierto:** confirmar la unidad de SC y CO en PLABACOM, las 15
   empresas sin mapear del padrón (USD 8,5 M), la visión sobre los ~189 planos ambiguos de Bombin
   y los 159 "no substat" del listado CEN.

---

## 7. Comandos para retomar

```bash
cd ~/orca/projects/Satec/santa_isabel
git status --short                    # todo sin commitear
make verify                           # 700 OK, exit 0 esperado
make dossiers                         # regenera los HTML de analisis/

# la tabla de resultados de la propuesta (molde B)
~/.hermes/hermes-agent/venv/bin/python analisis/propuesta_sonnedix/calcular.py
open -a "Google Chrome" "$PWD/analisis/propuesta_sonnedix/resultados.html"

# el dossier de campaña
open -a "Google Chrome" "$PWD/analisis/campania_edag/campania.html"

# el documento del competidor, completo
~/.hermes/hermes-agent/venv/bin/python -c "
import pymupdf,re
d=pymupdf.open('analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf')
print(re.sub(r'\n{2,}','\n',d[15].get_text()))"

# los BOMs de mantenimiento EDAG (la fuente de las HH)
ls ~/Documents/*/*/260125*\ 7*\ 2>/dev/null; ls ~/Documents/*/*/*South\ Energy*Mtto* 2>/dev/null
```

**Pregunta abierta para el próximo turno:** ¿el retainer de guardia (8.760 h ÷ 12 sitios × 15 %)
refleja cuántos sitios comparte hoy la guardia de Operaciones? Es el único supuesto que queda entre
la propuesta y su envío.
