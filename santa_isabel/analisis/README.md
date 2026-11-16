# Análisis separados — Satec / Santa Isabel

Cada análisis es autónomo: su dato, su generador, su verificador y su salida
viven en su propia carpeta y no comparten pipeline con la licitación.

| Carpeta | Qué es | Uso |
|---|---|---|
| `scr/` | Cómo discutir el entregable de razón de cortocircuito. 7 casos con tesis, números, refutación prevista y pregunta al Mandante. | Interno + versión para cliente |
| `edag_postmortem/` | Por qué se perdió la adjudicación EDAG/PMU de Santa Isabel. 9 hallazgos medidos contra el costo propio. | Interno |

## Estructura común

```
<analisis>/
  dato.json       la única fuente de verdad del análisis
  generar.py      produce el HTML desde dato.json
  verificar.py    verifica el HTML contra dato.json (verificado por mutación)
  README.md       qué es, cómo se opera, qué falta
  *.html          las salidas
  fuentes/        documentos primarios (solo en scr/)
```

## Regla de estos análisis

Ninguna cifra del HTML se escribe a mano: todas salen de `dato.json` y el
verificador rechaza cualquier número huérfano. Cuando el análisis tiene una
limitación (por ejemplo, falta un documento), se declara en el dato y sale
en el documento. No se omite.

## Comandos

```bash
cd ~/orca/projects/Satec/santa_isabel
make dossiers     # regenera todos los HTML de analisis/
make verify       # corre la suite completa, incluidos los verificadores de acá
```
