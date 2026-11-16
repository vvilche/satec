# Campaña EDAG — el paquete del competidor, leído por sus propias grietas

Análisis y material de campaña. **Uso interno.** El dossier lleva citas textuales del
documento del competidor y los precios adjudicados; no sale de CONECTA. Lo que sale
son los mensajes de `pitch`.

## Por qué existe

TSGF adjudicó a SEISNRG la celda EDAG PDCE-ZN y la PMU de PFV Santa Isabel. CONECTA
perdió ese proceso. El post-mortem (`../edag_postmortem/`) dice **por qué** y **a qué
precio**. Este análisis dice **qué quedó sin comprar**, y lo convierte en una campaña
que no depende de que nadie se equivoque: depende de lo que el paquete no incluye.

## Archivos

```
dato_campania.json   17 errores con cita, página y consecuencia · precios y montos ·
                     mantenimiento · 6 exclusiones · evidencia CEN · cronología ·
                     4 piezas de pitch · mercado
generar.py           pagina el HTML desde el JSON. No decide nada.
verificar.py         65 chequeos. El más importante: cada cita tiene que existir
                     literalmente en el PDF de la propuesta del competidor.
campania.html        El dossier.
```

## Cómo se opera

```bash
cd ~/orca/projects/Satec/santa_isabel
make dossiers      # regenera campania.html
make verify        # incluye los 65 chequeos de esta campaña
```

Verificado el 02-nov-2026: `make verify` exit 0, **700 OK**. Prueba por mutación hecha:
cambiar un precio, una puerta valorizada, una cita o un mensaje del pitch hace fallar el
verificador. El caso "precio del competidor cambiado" no fallaba en la primera versión y
se cerró anclando la comparativa contra `../edag_postmortem/dato.json`.

## Las tres puertas, en orden de retorno

1. **Mantenimiento de la PMU.** El Anexo II del competidor cubre solo la Celda Local EDAG.
   La PMU (351 UF en la línea 1.1B) no tiene mantenimiento, ni SLA, ni repuestos, ni
   obsolescencia en ningún contrato. Es el hueco más limpio: no compite con nada.
2. **Las tres exclusiones valorizadas** con costo propio: EFP/ET/ECAP, enlaces hacia la
   celda maestra en S/E Antofagasta y adecuaciones de SCADA. 1.008,5 UF en
   `../propuesta_2027/propuesta_tasas.json`.
3. **La campaña de PMU del CEN.** 186 cartas sobre el Módulo de Medición Fasorial y 30
   coordinados que respondieron la circular DE 05315-26 entre agosto y octubre de 2026.
   Es el mismo servicio que Santa Isabel está comprando, aplicado a un padrón identificable.

## Regla de la campaña

Ningún mensaje menciona al competidor, su nombre ni su precio. Lo que se dice es cierto y
verificable: *hay cosas que su contrato actual no cubre, y le puedo mostrar cuáles.*

## Fuentes

- `../scr/fuentes/cartas/DE08985-26_TSGF_adjudicacion_SEIS.pdf` (22 páginas): carta al
  CEN, propuesta 096-26, anexo técnico y Anexo II de mantenimiento.
- `~/CONECTA_Proyecto/CONECTA_Conocimiento/cartas_cen_full_20261029.json` (13.915 cartas).
- `../edag_postmortem/dato.json` y `../propuesta_2027/propuesta_tasas.json` para no
  duplicar cifras: los precios y los valores de las puertas se leen de ahí.

## Lo que falta para cerrar

- El texto de la carta **DE 06813-26** del CEN (está el metadato en el corpus, no el PDF).
  Con ella se fecha el incumplimiento y se puede calcular el rango de sanción.
- La **cotización original de CONECTA** para este proceso: sigue sin aparecer, y es la
  limitación declarada del post-mortem.
