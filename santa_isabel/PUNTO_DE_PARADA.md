# PUNTO DE PARADA — Satec / Santa Isabel / SSCC

**Fecha:** 30-oct-2026 · **Sesión:** 20261029_190253_3b8f96 · **HEAD:** `5f73621`
**Lugar:** `~/orca/projects/Satec/santa_isabel/` (repo `~/orca/projects/Satec`)

Este archivo existe porque la sesión llegó al 100 % de la ventana de contexto. Todo
lo de abajo está verificado contra disco, no contra la memoria.

---

## 1. Qué se entregó y dónde está

Cuatro artefactos terminados, todos en `out/` y copiados al Escritorio:

| Entregable | Archivo | Qué es |
|---|---|---|
| **Academia + catálogo SSCC** | `out/Academia_y_Catalogo_SSCC.docx` (16 págs) | El trabajo más reciente. Dos productos: academia (7 cursos, 24 módulos) y catálogo LEGO (16 piezas, 7 sets), más la arquitectura del servicio. |
| **Arquitectura del servicio** | `out/servicio_sscc.svg` | 5 capas: conocimiento → diagnóstico → catálogo → ejecución → resultado, con lazo de retorno. |
| **Licitación ContourGlobal** | `out/Licitacion_SSCC_ContourGlobal.docx` (8 págs) | Documento técnico **sin precios**. Ataca los tres frentes reales del cliente. |
| **RFI genérica SSCC** | `out/RFI_SSCC_CONECTA.docx` (4 págs) | Cuestionario de 31 preguntas reutilizable. |
| **Preguntas Santa Isabel** | `out/preguntas_cliente.docx` (4 págs) | Carta de consulta al Mandante, 26 preguntas. |

Los cuatro están también en `~/Desktop/`.

**Ojo con la licitación ContourGlobal:** pediste que fuera "un documento para que lo
use la empresa, no de CONECTA", así que se sacaron todos los precios y la
arquitectura se rehizo desde cero.

---

## 2. Cómo se opera

```bash
cd ~/orca/projects/Satec/santa_isabel
make build    # regenera todo
make verify   # 11 verificadores en verde · exit 0 esperado
              # (verify/ tiene 13 archivos: 11 corren en make verify, 2 son auxiliares)
make sscc     # solo la academia + catálogo + figura
make abrir    # abre los HTML y los .docx
```

Los generadores corren desde cualquier cwd (usan `src/paths.py`).

---

## 3. Los datos medidos (esto es lo valioso)

### Corpus del Coordinador
- **13.915 cartas** en total (ene-2025 → 28-oct-2026)
- **2.619 son de Servicios Complementarios**, de **206 empresas**
- Archivo: `~/CONECTA_Proyecto/CONECTA_Conocimiento/cartas_cen_full_20261029.json`
- Clasificación generada: `data/sscc_conceptos.json`

**Corrección importante:** el archivo `cartas_sscc_cen.json` (2.356 registros) es
**solo 2025**. El universo completo son los 2.619 de `cartas_cen_full`. Yo trabajé
un rato con el número equivocado.

### Conteo por servicio (no excluyente: una carta toca varios)
```
Control de tensión y reactiva   462 cartas   105 empresas   ← el Nº1
Control Terciario (CTF)         287            84
Control Primario (CPF)          264            75
Control Secundario (CSF/AGC)    134            55
EDAG / ROCOF                     51            26
Comunicaciones / SITR-SLRP       35            14
Anexo Técnico IBR / art. 7-5     25            22
Artículo 3-8 NTSyCS               0             0   ← NO EXISTE en las cartas
```

### Ciclo de vida del trámite (el 60 % de las cartas)
```
Proceso de verificación       2.037 cartas
Resultado (aprobado/observado)  897
Protocolos                       500
Desempeño e indicadores          304
Informes de verificación         271
Atraso / reprogramación           98   de 53 empresas
```

### Economía — el dato más fuerte
- **Balance SSCC septiembre 2026** (PLABACOM/CEN, hoja `CPF_FD`):
  **48 unidades con CPF "No Verificable"**, de las cuales **20 las 720 horas del mes**.
- Archivo: `~/CONECTA_Proyecto/.../sscc_dolor/cpf_no_verificable_sep2026.json`
- Padrón: `padron_dolor_sscc.json`, **238 empresas** (132 incumplimiento, 131 PMU,
  86 observaciones, 4 ampliación).

---

## 4. Las reglas que gobiernan este proyecto

1. **Ninguna afirmación sin fuente.** Toda pieza y todo módulo del curso llevan sello
   `MEDIDO` / `DEL_CLIENTE` / `SUPUESTO`. Los verificadores rechazan lo que no lo tenga.
2. **Una cifra, un solo origen.** Los conteos se generan desde `data/*.json`; nunca se
   escriben a mano dos veces.
3. **Los verificadores se prueban por mutación.** Un verificador que solo pasa no vale:
   se le mete el error a propósito y tiene que fallar.
4. **Cuidado con los falsos verdes.** Varias veces el verificador comparaba el `.docx`
   contra la fuente, y si la fuente venía mutada los dos coincidían. La solución fue
   **anclar los conteos** (24 módulos, 16 piezas, 7 sets) y exigir que ninguna evidencia
   esté vacía.

---

## 5. Lo que quedó pendiente (en orden de retorno)

1. **Precios por pieza del catálogo LEGO.** Deliberadamente fuera del documento: define
   alcance, no tarifa. El insumo está en `data/cotizacion.json` (885,4 HH, margen 40 %)
   y en `costos_hardware.json`. Falta armar el precio por combinación de los 4
   componentes (ingeniería, equipos, ensayos, soporte).
2. **Contenido audiovisual de la academia.** Está el guion por módulo, no el video.
3. **La norma leída de fuente.** Todo el sustento viene de cartas y del expediente, **no
   del texto de la NTSyCS**. Si un cliente pide el artículo textual, hay que bajarlo.
4. **Skills existentes que conviene cargar antes de seguir:**
   - `calcular-perdida-sscc` — tiene el modelo de remuneración, la tabla de costo de
     desgaste (RE CNE 443/2020) y los pitfalls de unidades US$/MW vs US$/MWh.
   - `sscc` (evaluating-sscc-compliance) — requisitos AGC y SITR.
5. **En Elaboró/Revisó/Aprobó** de los documentos va "—". Falta definir nombres.

---

## 6. Errores cometidos en esta sesión (para no repetirlos)

- **Trabajé con el universo SSCC equivocado** (2.356 de 349) durante varios turnos
  porque usé el archivo recortado de 2025 en vez del completo.
- **El clasificador inicial era excluyente**: "verificación" capturaba el 78 % y
  escondía el dato. Cambiarlo a conteo no excluyente fue lo que reveló que control de
  tensión es el tema Nº1.
- **Reescribí el ruteo del SVG siete veces** antes de aceptar que el problema era la
  geometría de las cajas, no el algoritmo. Si los enlaces cruzan cajas, primero
  reordenar las cajas para que las conexiones sean rectas.
- **La figura a 16 cm de ancho es ilegible**: 14 cajas con texto técnico necesitan
  página apaisada aparte.
- **`soffice` deja hojas mudas** cuando se mezcla una sección apaisada en medio del
  flujo. Hay que cerrar la sección con un salto y aceptar que la figura ocupe la suya.

---

## 7. Comandos para retomar

```bash
cd ~/orca/projects/Satec/santa_isabel
git log --oneline -3          # confirmar que estás en 5f73621 o posterior
make verify                   # 11 verificadores, debe dar exit 0
make abrir                    # ver los entregables
```

Para leer las fuentes medidas sin redescubrirlas:

```bash
python3 -c "import json;d=json.load(open('data/sscc_conceptos.json'));print(d['universo_sscc'],d['empresas'])"
```

**Pregunta abierta para el próximo turno:** ¿el catálogo LEGO lleva precio por pieza
o se mantiene como documento de alcance y el precio va en propuesta aparte? Esa
decisión define si el siguiente trabajo es un motor de precios o un dossier comercial.
