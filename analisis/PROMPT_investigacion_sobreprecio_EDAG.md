# PROMPT — Investigación profunda: ¿cuánto le cuesta al sistema eléctrico chileno el sobreprecio del EDAG/PDCE?

> Entregable del prompt: un informe HTML con el sobreprecio **medido**, **el horizonte temporal**,
> **el mecanismo de reconocimiento** y **el costo socializado**, cada cifra con su fuente y su
> etiqueta de origen. Si un número no se puede verificar, el informe dice "no verificable" y
> explica qué falta; no lo estima por analogía.

---

## 1. La pregunta, en una frase

**Si un coordinado paga X UF por una celda EDAG y una PMU, y el Coordinador le reconoce Y UF por
tarifa, entonces la diferencia (X − Y) · N_celdas · años la pagan los clientes finales de Chile.
¿Cuánto es?**

Sabemos que X = 2.271 UF neto (oferta del competidor: celda 1.920 + PMU 351) y que se pidió
autorizar 2.284,80 UF con IVA por la celda sola. **No sabemos Y**, ni cuántas celdas hay ni habrá.
Ese es el trabajo.

---

## 2. Por qué importa (contexto que el investigador debe tener)

1. **La norma existe y ya la identificamos.** NTSSCC (Norma Técnica de Servicios Complementarios,
   CNE), **Artículo 2-28**: si el Coordinador instruye la instalación directa y obligatoria de
   Nueva Infraestructura para servicios complementarios, *"las inversiones asociadas a esta, con sus
   costos anuales de mantenimiento eficiente de acuerdo a lo establecido en el Estudio de Costos y
   contemplados en el Informe SSCC, serán remuneradas durante un periodo equivalente a su vida útil
   identificada en dicho informe y considerando la tasa de descuento señalada en el artículo 118° de
   la Ley"*. El **Artículo 2-27** crea el Estudio de Costos que valoriza esos SSCC.
   → El reconocimiento es **del costo eficiente**, no de lo que se pagó. Ahí está el sobreprecio.
2. **El EDAG/PDCE es instalación instruida por el CEN.** Hay cartas del Coordinador que instruyen
   su implementación (verificadas: DE 02069-25, DE 04573-25) y que declaran incumplimiento por no
   tenerlo (DE 06813-26). Si la instrucción es "directa y obligatoria", el 2-28 aplica.
3. **La cifra que tenemos es de UN parque.** Santa Isabel. Si el esquema se replica en cada planta
   que el CEN exija, el sobreprecio unitario se multiplica por el parque instalado.
4. **El usuario (CEO de CONECTA) quiere saber cuánto le cuesta esto "al sistema"**, es decir, a
   todos los clientes eléctricos de Chile vía tarifa. No es una pregunta de precio de venta: es una
   pregunta de economía regulatoria.

---

## 3. Lo que hay que averiguar — cinco líneas de investigación

### Línea A — El valor reconocido (la "Y")

- **A.1** ¿Existe un **Estudio de Costos** vigente del Coordinador para Servicios Complementarios?
  Buscar en el sitio del Coordinador (coordinador.cl → Informes SSCC, Estudios de Costos, procesos
  de licitación) y en la CNE (cne.cl → normativa, resoluciones exentas).
  Pregunta concreta: **¿qué valor reconoce por "celda EDAG", "PDCE", "unidad de medición fasorial
  (PMU)" o "esquema de defensa contra contingencias"?**
- **A.2** ¿El EDAG está listado en el **Informe SSCC** vigente? ¿Con qué valorización y qué vida útil?
- **A.3** ¿Cuál es la **tasa de descuento del artículo 118°** de la Ley (LGSE, Ley 20.936 y sus
  modificaciones)? Necesaria para pasar de inversión a anualidad.
- **A.4** ¿La anualidad se calcula con la **fórmula que el Coordinador debe señalar en el Informe
  SSCC**? ¿Está publicada?

### Línea B — El valor pagado (la "X") y su brecha

- **B.1** ¿Qué precios de EDAG y PMU se han pagado en Chile? Fuentes: licitaciones del Coordinador,
  compras públicas, cartas de coordinados al CEN que reportan costos, procesos de la CNE.
- **B.2** Comparar contra el benchmark de Acciona que ya tenemos (3.160 UF por parque, con 53,2 %
  en MPLS y 18 % en terreno) y contra la oferta del competidor (2.271 UF).
- **B.3** ¿Hay evidencia de sobreprecio estructural en este tipo de instalación? Buscar
  declaraciones, observaciones de la CNE, informes de la Comisión, panel de expertos.

### Línea C — El universo (el "N")

- **C.1** **¿Cuántos coordinados están obligados a instalar EDAG/PDCE?** El CEN ha hablado de
  "Zona Norte" y de plantas solares/fotovoltaicas. Buscar: cuántos parques, cuántos puntos, cuántas
  celdas maestras.
- **C.2** ¿El esquema se está replicando a otras zonas (Zona Sur, Zona Centro)? ¿Hay un plan de
  expansión con número de instalaciones?
- **C.3** **¿Cuántas PMU** exige el CEN en el SEN y cuántas faltan?
- **C.4** ¿Hay celdas maestras compartidas o cada coordinado monta la suya? (Acciona ya tiene una en
  S/E Antofagasta; la oferta del competidor exige enlace a celda maestra de Engie.)
  **Si cada coordinado monta su propia redundancia, el N se multiplica.**

### Línea D — El horizonte temporal

- **D.1** **¿Cuál es la vida útil** que el CEN le asigna a una celda EDAG y a una PMU? Es la variable
  que multiplica: 5, 10 o 20 años cambian el resultado por un factor de 4.
- **D.2** ¿Ese plazo se renueva? ¿Se reconoce una nueva inversión si hay obsolescencia tecnológica
  (el IED se renueva cada 10-15 años)?
- **D.3** **El mantenimiento anual eficiente también se reconoce.** Con la misma lógica: si el
  coordinado paga 1.270 UF/año y el costo eficiente es 300 UF/año, la brecha anual también se
  socializa. Verificar si el reconocimiento de O&M es **el costo real o el eficiente**.

### Línea E — El costo socializado

- **E.1** ¿En qué **cargo tarifario** se recupera esto? (cargo por servicio público, peajes, cargo
  por energía). ¿Se prorratea entre todos los clientes o solo entre los regulados?
- **E.2** **¿Cuántos clientes eléctricos hay en Chile** y cuál es el consumo total (kWh/año)? Fuente:
  CNE, Coordinador, informes del sector.
- **E.3** Con eso: **sobreprecio total ÷ consumo = CLP por kWh**. Esa es la cifra que el usuario
  quiere: cuánto paga cada chileno por el sobreprecio.
- **E.4** Traducirlo también a **cuenta tipo** (un hogar que consume ~180 kWh/mes, una pyme, un
  industrial).

---

## 4. Reglas para el investigador (no negociables)

1. **Cada cifra lleva su origen etiquetado:** `MEDIDO` (leído de un documento o base), `EXTRAÍDO`
   (de una fuente pública citada con link), `ESTIMADO` (con el supuesto escrito) o `SUPUESTO`
   (declarado como tal, nunca presentado como dato).
2. **Ningún número sin fuente.** Si no se encuentra el Estudio de Costos, se dice: "no publicado /
   no encontrado" y se explica qué se buscó y dónde. **Prohibido rellenar con un valor plausible.**
3. **Separar siempre** tres cosas que se confunden fácil:
   - lo que **se pagó** (X),
   - lo que **se reconoce** (Y),
   - lo que **se socializa** (X − Y, o el costo eficiente reconocido, según el mecanismo real).
4. **Distinguir sobreprecio de costo legítimo.** Que una celda cueste 2.271 UF no es sobreprecio por
   sí mismo; puede ser el precio de mercado. El sobreprecio existe si Y < X, o si X supera el
   benchmark de mercado. Ambas cosas hay que probarlas por separado.
5. **Si el mecanismo no es el que creemos** —por ejemplo, si resulta que el CEN no reconoce nada y
   el coordinado asume todo el costo— **decirlo de inmediato**, porque cambia la conclusión entera.
   Esa es la primera cosa que hay que confirmar, antes de multiplicar nada.
6. **No usar el precio del competidor como prueba de sobreprecio.** Una sola oferta no es un
   benchmark. Se necesitan al menos tres precios comparables, o el valor del Estudio de Costos.

---

## 5. Estructura del informe que hay que entregar

```
1. Resumen ejecutivo (media página)
   - El mecanismo en una frase
   - El sobreprecio unitario (X − Y) con su fuente
   - El total socializado anual y a la vida útil, con el rango de escenarios
   - CLP por kWh y por cuenta tipo

2. El mecanismo de reconocimiento
   - Cita literal de la norma (NTSSCC 2-28, 2-27), con link al PDF oficial de la CNE
   - Flujo: CEN instruye → coordinado instala → Coordinador reconoce → tarifa → clientes finales
   - Qué NO se reconoce (la multa por incumplimiento, el sobreprecio sobre el costo eficiente)

3. Los tres números: X, Y, N
   - X: precios pagados, con tabla y fuente por fila
   - Y: valor reconocido, con fuente; si no existe, declararlo como el hallazgo principal
   - N: universo de celdas y PMU, con el plan de expansión si existe

4. El horizonte
   - Vida útil reconocida, tasa de descuento, fórmula de anualidad
   - El efecto multiplicador de distintas vidas útiles (tabla de sensibilidad)

5. El costo socializado
   - Cargo tarifario donde se recupera
   - CLP por kWh, por hogar, por pyme, por industrial
   - Peso relativo: qué porcentaje de la cuenta tipo representa

6. Escenarios
   - Conservador / base / alto, con los supuestos de cada uno explícitos
   - Qué cambia si N resulta ser 10 o 100

7. Lo que no se pudo verificar
   - Lista explícita, con qué se buscó y dónde
   - Qué documento falta y a quién habría que pedírselo

8. Anexos
   - Todas las fuentes con link y fecha de consulta
   - Cálculos en Python reproducible (script incluido)
```

**Formato de entrega:** HTML standalone (no .md, no .docx). Victor lee matrices y diagramas en
HTML/SVG. Una sola vista, agrupada por capas: lo que se expande al clic. Tipografía legible,
sin recargar. Abrir con `open -a "Google Chrome" <ruta>`.

**Idioma:** español de Chile, tuteo, sin voseo. Sin cursilería, sin "es importante destacar".

---

## 6. Fuentes de partida (ya verificadas en disco)

```
~/CONECTA_Proyecto/normativacen-respaldo/normativa_rag/chunks/normativa_chile.db
  base SQLite, tablas `chunks` (30.398 filas) y `chunks_fts` (búsqueda full-text)
  Encontrar ahí: NTSSCC, NTSSCC_2026, 2026.01.28_NTSSCC_RES45.pdf
  Ojo: el texto viene sin tildes ni ñ (OCR de PDF). Citar al final desde el PDF de la CNE.

~/CONECTA_Proyecto/CONECTA_Conocimiento/cartas_cen_full_20261029.json
  cartas del Coordinador indexadas; buscar por correlativo y por materia

~/orca/projects/Satec/santa_isabel/analisis/campania_edag/dato_campania.json
  precios del competidor, mantenimiento (A 578 + B 692 = 1.270 UF/año, C 111 UF/evento)

~/orca/projects/Satec/analisis/oferta_santa_isabel_260926/dato_oferta.json
  bloque `cruce_seis`: CONECTA 1.440,5 / competidor 2.271 / tablero 2.197,40

~/Downloads/11.-_Anexo_Carta_ACC.ECH.142.26/11.- Adjuntos/Comparativa BOQ EDAG ZN.xlsx
  benchmark de mercado: 3.160 UF por parque, desglosado
```

Fuentes públicas a consultar (por este orden):

1. **coordinador.cl** → Informe SSCC, Estudios de Costos, procesos de licitación, instructivos
   técnicos del EDAG/PDCE.
2. **cne.cl** → Resoluciones exentas que aprueban la NTSSCC y sus modificaciones; Estudios de
   Costos aprobados; informes técnicos.
3. **bcn.cl** (Biblioteca del Congreso) → LGSE, artículo 118° y las modificaciones de la Ley 20.936.
4. **paneldeexpertos.cl** → disputas sobre reconocimiento de costos de SSCC.
5. **Informes de la Comisión Nacional de Energía** sobre tarifas y cargos.
6. **Datos de clientes y consumo**: CNE, informes del sector eléctrico.

---

## 7. Las tres preguntas que, si se responden, cierran la investigación

1. **¿Cuál es el valor que el Estudio de Costos o el Informe SSCC reconoce hoy por una celda EDAG y
   por una PMU?** ← Sin esto no hay Y, y sin Y no hay sobreprecio.
2. **¿Cuántas celdas EDAG y cuántas PMU ha instruido el CEN, y cuántas se esperan?** ← Es la N.
3. **¿Cuál es la vida útil que se reconoce y la tasa del artículo 118°?** ← Es el multiplicador.

Con esas tres, el cálculo del costo socializado es una multiplicación y una división por el consumo
nacional. El resto del informe es contexto y verificación.

---

## 8. Advertencia final para el investigador

Este informe va a decir que unos privados le costaron plata a todos los chilenos. **Si la evidencia
no lo sostiene, hay que decirlo igual de claro.** Tres resultados son todos válidos y el informe
debe poder llegar a cualquiera de los tres:

- **"Hay sobreprecio y se socializa"** → con la cifra por kWh.
- **"No hay sobreprecio: el precio es de mercado"** → entonces la pregunta se cierra y el valor del
  informe es haberlo probado con números, no con opinión.
- **"No se puede determinar, porque el Estudio de Costos no es público"** → y entonces el hallazgo
  es la opacidad: se socializa un costo que nadie puede auditar.

**No forzar el resultado.** Un informe que concluye "no verificable" con el listado de lo que falta
vale más que uno que inventa un valor para tener una cifra redonda.
