# Santa Isabel — verificación de SSCC

Propuesta para la licitación de Servicios Complementarios de la Central Santa Isabel
(PFV Santa Isabel, TSGF SpA). Mandante: TSGF. Coordinador: CEN.

    make          construye todo y verifica
    make abrir    abre los tres HTML en Chrome

## Estructura

    santa_isabel/
      Makefile          un solo punto de entrada
      src/              lo que calcula y genera
        paths.py          todas las rutas, en un solo lugar
        matriz.py         matriz de cumplimiento (8 entregables)
        cotizar.py        cálculo económico → data/cotizacion.json
        cotizacion_html.py  HTML de la cotización
        extraer_hh_fases.py lee la hoja 'Calculo HH' de los BOMs reales
        ingenieria.py     HH por fase × rol, arquitectura, equipos
        arquitectura_svg.py  diagrama de señales (SVG)
        ingenieria_html.py   HTML de ingeniería
        preguntas.py       set de preguntas al Mandante, por gap
        preguntas_html.py  HTML de las preguntas
      data/             JSON intermedios (incluye el crudo de los BOMs)
      out/              HTML y SVG publicados
      verify/           un verificador por artefacto
      docs/             handoff y la aritmética de las HH

## Regla

**Los artefactos de `out/` se generan desde `src/`.** Nunca editarlos a mano: se pisan.
Los datos de `data/` también son salida, salvo `hh_fases_crudo.json`, que es el extracto
crudo de los BOMs y se regenera con `make hh`.

## Fuentes externas (viven fuera del repo)

    ~/CONECTA_Proyecto/CONECTA_Conocimiento/prellenado_config_v2.json   tarifario HH
    ~/CONECTA_Proyecto/CONECTA_Conocimiento/costos_hardware.json        costos de equipos
    ~/Documents/Conocimiento Conecta/Operaciones/                        BOMs reales (xlsm)
    ~/Downloads/Bases_Licitacion_SSCC_Central_Santa_Isabel_Rev0.pdf      bases

Ninguna de esas fuentes se copia al repo: se leen por ruta absoluta desde `src/paths.py`.

## Documentos

- `docs/HANDOFF.md` — estado, decisiones abiertas y cómo retomar.
- `docs/COMO_SE_CALCULARON_LAS_HH.md` — la aritmética, con los BOMs de ejemplo.
