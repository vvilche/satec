# Punto de parada — Satec · laboratorio USACH con equipos SATEC

**Actualizado:** 11-dic-2026
**Rama:** main · último commit `abc505f` · **todo el trabajo de esta línea está sin commitear**
**Remoto:** https://github.com/vvilche/satec.git

## Qué se está haciendo

Armar el laboratorio de instrumentación SATEC dentro del laboratorio eléctrico de la USACH.
SATEC dona o entrega a precio simbólico los equipos; el laboratorio de la universidad dicta
los cursos; C-SES SpA queda para después, fuera de estos documentos.

Tres decisiones de Víctor que definen el alcance de lo entregado:

1. **CONECTA queda fuera** de la cadena lab / cursos / representación.
2. **La representación de C-SES queda por fuera** — es tema futuro, no se nombra.
3. **Los cursos se plantean a la U**; la universidad factura y paga la carga docente.
4. **El de la USACH lo firma Carlos Fuentes.** El de SATEC lo firma Víctor Vilche.

## Los dos entregables (listos para leer)

```
analisis/entregables_satec_usach/
  construir_pdf.py                    generador único de los dos PDF
  Entregable_CSES_Hector_Carlos.pdf   15 páginas · 468.039 bytes
  Entregable_SATEC_Edgar.pdf          10 páginas · 386.730 bytes
```

**A Héctor Chávez y Carlos Fuentes** (15 pág.): resumen, los cinco bancos, los ocho cursos,
cobertura normativa, oferta académica con anclas de precio, perfiles, roadmap de tres años,
modelo y riesgos, decisiones pendientes con la USACH, y **anexo de equipos (sección 09)**.

**A Edgar de SATEC** (10 pág.): qué se pide y qué se da, equipos con su curso, cursos,
por qué cada curso obliga a comprar un equipo, roadmap, qué no se acepta, y
**anexo de equipos (sección 08)**. Sin precios de cursos, sin CONECTA, sin C-SES.

## Datos de origen (un solo lugar por cifra)

- `analisis/laboratorio_satec_usach/dato_laboratorio.json` — bancos, oferta, perfiles,
  `equipos_solicitados` (lo que va en el anexo), preguntas abiertas.
- `analisis/roadmap_satec_usach/dato_roadmap.json` — 8 cursos, 17 citas normativas,
  175 alumnos año 1, `equipos_y_su_curso`, qué se pide y qué se da.

Los dos PDF se generan de esos dos archivos. **Si cambia una cifra, se cambia en el JSON
y se corre `construir_pdf.py`.** No se edita el PDF ni el HTML.

## El anexo de equipos — números verificados

10 renglones · **17 unidades** · **14 imprescindibles** · 3 opcionales.

| Cant. | Equipo | Banco | Cursos |
|---|---|---|---|
| 2 | PM180 | B1, B3, B4, B5 | C1, C3, C4, C5, C6, C8 |
| 2 | EM235 PRO o PM335 PRO | B2 | C2 |
| 2 | VRM | B2 | C2 |
| 4 | Sensor Hall | B2 | C2 |
| 1 | PMU PRO | B3 | C3, C6 |
| 1 | RGM180 G3 | B4 | C4 |
| 1 | ETC One Plus | B4 | C4 |
| 1 | BFM-DFR | B5 | C5 |
| 1 | BFM-II o BFM136 *(opcional)* | B1 | C7 |
| 2 | PM130 PLUS o EM132 *(opcional)* | B4 | C4, C8 |

Más: PAS ×2 licencias, un contacto técnico de SATEC durante el primer año.

**Las cantidades son criterio del asistente**, no cotización: salen de lo que cada banco
necesita para operar con un grupo a la vez. Está escrito así en el propio anexo.
**No lleva precios a propósito** — la valorización la hace SATEC.

## Cómo se verifica

No hay suite canónica. El verificador es ad-hoc: se crea en
`tempfile.mkdtemp(prefix="hermes-verify-entregables-")`, se ejecuta, y se borra.
Última corrida: **55 chequeos, 0 fallas, exit 0**.

Cubre: firma correcta en cada uno, anexo presente en los dos con totales cuadrados contra
el JSON, C-SES y representación en cero, paginación, secciones en orden, índice apuntando
a la página real, recorte por rol, y las cifras compartidas coincidentes.

**Ojo con tres trampas ya resueltas:**
- El kicker de portada se extrae con `letter-spacing` ("L A B O R A T O R I O"): para
  compararlo hay que colapsar los espacios.
- Chrome reescribe metadatos en cada corrida: **el PDF no es byte-idéntico entre corridas**,
  aunque el texto sí. Comparar texto, no hash.
- Los bloques CSS dentro de un f-string triple necesitan llaves duplicadas `{{ }}`.

## Pendiente

- [ ] **Commitear.** Todo está sin commitear; 5 carpetas sin trackear.
- [ ] ¿Carlos Fuentes firma también el de SATEC, o solo el de la USACH? (hoy: solo el de la USACH)
- [ ] Revisar "lo que no se pide" del anexo: es lectura del asistente sobre el inventario.
- [ ] Horarios y calendario: se ven con la gente de la USACH, no se fijaron.
- [ ] Cohorte y alumnos por curso son supuestos; solo el total 175 cuadra la suma.
- [ ] ¿La donación va a la USACH o al equipo del laboratorio? Cambia dueño y beneficio tributario.
- [ ] ¿Qué contraprestación pide SATEC? No hay registro de que lo haya dicho.
- [ ] GPS Kronos y PDC comprados vía CONECTA: si CONECTA sale, quedan sin dueño claro.

## Archivos que existían y NO se usaron

- `analisis/roadmap_satec_usach/roadmap_satec_usach.html` — el HTML del roadmap es más
  completo que el PDF, pero documento entregable es el PDF.
- `analisis/laboratorio_satec_usach/laboratorio_satec_usach.html` — mismo caso.
- `analisis/hmi_satec_dc/` — demo de HMI, línea aparte (pedido AES), no entra aquí.
- `analisis/anexo_antecedentes_edag.txt` — línea EDAG, cerrada, no se envía.
- `~/Documents/CSESLAB/informe/data/modelo.json` — se leyó para el contexto; **no tiene
  datos del equipo humano** (ni Carlos Fuentes ni Héctor Chávez aparecen).
