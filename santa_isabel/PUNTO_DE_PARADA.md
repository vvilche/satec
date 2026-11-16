# PUNTO DE PARADA — Satec / Santa Isabel · SSCC · Bombin

**Fecha:** 01-nov-2026 (segunda sesión del día) · **Sesión:** 20261101_194116_aa6b46
**Contexto medido:** 150 % (192.147 / 128.000) — hay que reiniciar con `/new`
**Lugar:** `~/orca/projects/Satec/santa_isabel/` (repo `~/orca/projects/Satec`, rama `main`, último commit `2ab5825`)
**Estado:** **nada de esta sesión está commiteado.** Todo vive en el working tree.

El punto de parada anterior se archivó en
`PUNTOS_DE_PARADA_hist/20261101_SSCC_academia_robustez.md` (md5 `b59fed06…`, idéntico al que
reemplaza). Sigue vigente en todo lo que no contradiga este archivo: el método de bajada de
anexos del CEN, las 11 planillas SCR, el corpus SSCC y la sección de Bombin.

---

## 1. Estado verificado al cerrar

```bash
cd ~/orca/projects/Satec/santa_isabel
make verify      # EXIT 0 · 620 OK · 0 FAIL · incluye los 35 de la propuesta
make dossiers    # regenera analisis/**/*.html
```

Verificado con el exit real del comando (no del `tail`): **exit 0, 620 líneas OK, 0 FAIL**.

```bash
open -a "Google Chrome" "$PWD/analisis/propuesta_2027/propuesta_santa_isabel.html"
open -a "Google Chrome" ~/Desktop/SSCC_Santa_Isabel/mercado_sscc_mapa.html
```

---

## 2. Lo que se entregó en esta sesión

### A. Mapa de mercado SSCC (escritorio, NO en el repo)

`~/Desktop/SSCC_Santa_Isabel/mercado_sscc_mapa.html` — de 19 KB a 48 KB, 14 secciones.

Cuatro bloques nuevos, generados desde `resumen_2609.json` (hoja RESUMEN del balance
definitivo sep-2026, bajado del VPS):

- **Concentración:** top 5 reciben el 69,4 % (USD 466.081.443), top 10 el 90,3 %, HHI 1.207.
- **Los 74 que solo pagan:** USD 193.559.604 al mes, con su evidencia documental.
- **Capacidad de prestar:** **47 de 74 ya tienen el equipo** (USD 160.178.049/mes). 46 con
  unidades generadoras, 11 con compensación/reactores. 27 sin equipo (USD 33.381.555).
- **Nota de alcance:** los otros dos bloques del balance (SC y CO) que el documento NO cubre,
  sin etiquetarlos en USD porque la fuente no lo declara.

**Corrección de fondo:** decía "105 coordinados" y no sumaba (25+74=99). El balance tiene
**104**. Corregido en las cuatro menciones; la tabla ahora suma: 25 + 74 + 5 = 104.

Generadores: `gen_bloques_mercado.py`, `generar_mapa.py` (idempotente), `alias_empresas.py`,
`cruzar_capacidad.py`.

### B. Propuesta comercial Santa Isabel (`analisis/propuesta_2027/`)

| Concepto | UF |
|---|---|
| Implementación EDAG + PMU | 1.621,6 (margen 36,1 %) |
| Mantenimiento año 1 | 266,1 (247,5 h) |
| Tres alcances pendientes | 1.008,5 |
| **Total primer año** | **2.896,2** |
| Mantenimiento 5 años | 1.330,5 |

Contraste interno: **implementación −28,6 %**, **mantenimiento −79,0 %** frente al paquete vigente.

**El documento del cliente no menciona** la carta de adjudicación, ni el nombre del competidor,
ni sus montos. Candado en `verificar.py` con 16 términos prohibidos, probado por mutación.

### C. Carta DE 08985-26 incorporada al repo

`analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf` (md5 verificado contra el
original). Es la adjudicación interna de TSGF a SEISNRG con la propuesta 096-26 completa:
alcance técnico, niveles de servicio y mantenimiento.

`analisis/edag_postmortem/dato.json` ganó `naturaleza_del_documento` (es un *Awarding Request*
de SAP, no el contrato) e `interlocutor_comercial` (Pablo Cortés González).

---

## 3. Los datos medidos que importan (no re-descubrir)

### La oferta de SEIS, leída completa

```
Implementación EDAG              1.920 UF   (unitario 1.980, con descuento)
Implementación PMU 1 nodo          351 UF
Licencias ELPROS                    76 UF   (opcional, por punto de conexión)
Total s/IVA                      2.271 UF
Mantenimiento A (2 visitas/año)    578 UF
Mantenimiento B (24x7 + guardia)   692 UF
Total anual                      1.270 UF · 5 años 6.350 UF
Correctivo por evento              111 UF · prueba extra 144,5 UF
Plazo                              140 días (la carta al CEN dice 120 → inconsistencia)
Pago: 10/5/5/5/5/10/20/20/15/5
```

Exclusiones (punto 11): (b) estudios sistémicos EFP/ET/ECAP · (l) SCADA de parques y
subestaciones vinculadas · (o) enlaces en S/E Antofagasta de Engie. **Ahí están los tres
alcances que ofrece CONECTA.**

### El número grande que quedó FUERA a propósito

```
Subastas          USD 671.162.122   (moneda confirmada por los encabezados del xlsm)
SC               6.914.897.824      (moneda NO declarada en la fuente)
CO               1.020.569.541      (moneda NO declarada en la fuente)
```

En el bloque SC solo **14 de 108 empresas reciben algo**; ENGIE se lleva el 31,2 %.
**Decisión del usuario: no publicar SC/CO hasta confirmar la unidad en PLABACOM.**

### Bombin: cobertura del listado SCL/K

En `~/orca/projects/ValdiviaTech/bombin` (commits `68f2de3`, `56df1ad`):

```
subestaciones con barras en InfoTécnica : 1.107
  aparecen en el listado                :   714
  AUSENTES de verdad                    :   393
      con barras ≥ 66 kV                :   216   ← el dato falta
      solo < 66 kV                      :   177
cobertura                               : 64,5 %
```

El ESCR **no se calcula** con ese listado: 303 de 927 barras (32,7 %) tienen K > SCL y 532
(57,4 %) incumplirían el piso de 1,5 con una planta de 5 MW, sin tener nada conectado.

---

## 4. Las reglas que gobiernan este proyecto (siguen vigentes)

1. **Ninguna afirmación sin fuente.** Sellos MEDIDO / DEL_CLIENTE / SUPUESTO.
2. **Una cifra, un solo origen.** De los `dato.json` / `propuesta_tasas.json`, nunca a mano dos veces.
3. **Los verificadores se prueban por mutación.** Los tres de esta sesión se probaron.
4. **El documento del cliente no delata la fuente interna.** Candado con lista de términos.
5. **Los análisis no comparten pipeline con la licitación.** Cada uno en su carpeta.
6. **El precio no se fija por lo que cobra el competidor.** Costo propio ÷ (1 − margen de la línea).
7. **Nunca comparar un prefijo en HTML escapado** (vigente del parada anterior): comparar el
   texto completo con `html.escape` / `html.unescape` en ambos lados.

---

## 5. Errores cometidos en esta sesión (para no repetirlos)

- **Propuse un SLA de 60 h/año para un servicio 24×7.** No cubría lo que se prometía. Ahora son
  247,5 h (82 remoto + 56 terreno + 109,5 retainer) y hay un chequeo `sla_suficiente_para_24x7`
  que impide volver atrás.
- **Conté 585, después 397, después 393 subestaciones ausentes** en tres corridas por cambiar la
  normalización a mano. Se fijó en un solo script (`medir_cobertura_scl.py`).
- **`EMOAC` salía "sin equipo" teniendo 66 unidades**: en InfoTécnica figura como `SAGESA`. Y
  `GR Power` matcheaba con las 50 empresas `GR Alerce`, `GR Boldo`…
- **El `.pyc` de macOS vive en `~/Library/Caches/com.apple.python/`**, no en `__pycache__`.
  Restaurar con `cp` conserva el mtime viejo y Python sigue corriendo el código mutado: perseguí
  un bug inexistente. Borrar ese caché antes de verificar.
- **Dije que las páginas 4-22 de la carta estaban vacías.** Sí tenían texto: mi filtro cortaba en
  200 caracteres. Casi me pierdo la propuesta completa de SEIS.
- **Dos veces mi propio script de verificación tenía el bug, no el documento** (comparaba con
  mayúsculas contra HTML en minúscula, y se me escapó "seis" de la lista de prohibidos).

---

## 6. Pendiente para mañana (en orden de retorno)

1. **Supuestos del SLA con Operaciones.** Los eventos por severidad (4×P1, 10×P2, 20×P3 al año) y
   el retainer compartido entre 12 sitios son SUPUESTO propio, no medición. Si son otros, el
   precio se mueve. **Es lo único que falta para que la propuesta salga.**
2. **Decidir el envío** de la propuesta a Pablo Cortés (TSGF). Está lista y sin rastros internos.
3. **Confirmar la unidad de SC y CO** en PLABACOM (`Descargas > PLABACOM > 2026 > 09_Septiembre >
   SSCC > Definitivo > v_1`). Con eso el mercado se multiplica por 10.
4. **Commitear.** Separar en commits atómicos: (a) mapa SSCC del escritorio ·
   (b) `analisis/propuesta_2027/` + Makefile · (c) carta DE 08985-26 + campos del post-mortem.
5. **Las 15 empresas sin mapear** del padrón (USD 8,5 M): SGA, OPDENERGY, NEOELECTRA, Innergex,
   Tamakaya, EVOL, PV_Salvador, KDM, SCOH, Ener Services, SPVP4, Enerquinta, Lebu, Ucuquer Dos,
   Linxergy. Con la razón social se resuelven en un minuto.
6. **Del parada anterior, sigue abierto:** visión sobre los ~189 planos ambiguos de Bombin, los
   159 "no substat" del listado CEN, el BOM de la oferta EDAG de CONECTA, el texto del art. 3-8
   de la NTSyCS, IEEE 2800-2022 §C 2.2, y los entregables de la academia (precios LEGO,
   audiovisual, nombres de Elaboró/Revisó/Aprobó).

---

## 7. Comandos para retomar

```bash
cd ~/orca/projects/Satec/santa_isabel
git status --short                    # todo sin commitear
make verify                           # 620 OK, exit 0 esperado
make dossiers                         # regenera los 3 HTML de analisis/
ls analisis/propuesta_2027/           # calcular.py · generar.py · verificar.py · 2 json · el html

# la propuesta
open -a "Google Chrome" "$PWD/analisis/propuesta_2027/propuesta_santa_isabel.html"

# el mapa (fuera del repo)
open -a "Google Chrome" ~/Desktop/SSCC_Santa_Isabel/mercado_sscc_mapa.html

# la oferta de SEIS, página de oferta económica
~/.hermes/hermes-agent/venv/bin/python -c "
import pymupdf,re
d=pymupdf.open('analisis/scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf')
print(re.sub(r'\n{2,}','\n',d[7].get_text()))"

# Bombin
cd ~/orca/projects/ValdiviaTech/bombin && python3 verificar_robustez.py
```

**Pregunta abierta para el próximo turno:** ¿los supuestos del SLA (4 P1 / 10 P2 / 20 P3 al año,
guardia compartida entre 12 sitios) reflejan lo que Operaciones realmente atiende? Es lo único
entre la propuesta y su envío.
