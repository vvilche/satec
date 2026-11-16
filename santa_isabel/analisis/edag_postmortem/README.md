# Análisis: post-mortem de la adjudicación EDAG / PMU de Santa Isabel

Análisis aislado. Uso interno.

## Por qué existe

TSGF SpA adjudicó la implementación de la Celda EDAG PDCE-ZN y la PMU de PFV
Santa Isabel a **SeisNRG** por 1.920 UF. CONECTA ofertó 1.440,5 UF y no fue
adjudicada. Este documento mide por qué, con el costo propio de CONECTA.

## Archivos

```
dato.json      La adjudicación, la comparativa de precios y 9 hallazgos.
generar.py     Genera dossier.html.
verificar.py   61 chequeos. Garantía: cada hallazgo declara su base y sus
               números, y ninguna cifra del HTML está escrita a mano.
dossier.html   El documento.
```

## Cómo se opera

```bash
cd ~/orca/projects/Satec/santa_isabel
make dossiers      # regenera dossier.html
make verify        # incluye los 61 chequeos de este análisis
```

## Los 9 hallazgos

1. El ganador cobró 58 % más (2.271 UF vs 1.440,5 UF) y ganó igual.
2. Se ofertó por debajo del propio casuístico: margen 15,7 % contra 34,9 % de la línea EDAG.
3. El margen de los equipos se regaló (433,6 UF a costo; 151 a 182 UF no cobradas).
4. Se regaló la integración que el ganador cobra y presenta como bonificación.
5. El negocio real era el mantenimiento: 1.270 UF/año × 5 = 6.350 UF, y no se ofertó.
6. El ganador vendió haber hecho el estudio del PDCE Zona Norte para el CEN.
7. Cinco ítems que cobró y no aparecen cobrados en nuestra línea.
8. Tres puertas que dejó abiertas: EFP/ET/ECAP, enlaces Engie, SCADA.
9. Dos inconsistencias del paquete: 120 vs 140 días de plazo; 0,6 % en el monto USD.

## Fuentes

- Precios: carta **DE 08985-26** (TSGF al CEN, 27-oct-2026) con la propuesta
  comercial SeisNRG 096-26 y la adjudicación interna. Copia en
  `~/Desktop/DE08985-26.pdf`.
- Costos: `CONECTA_Proyecto/CONECTA_Conocimiento/inventario_hw/EDAG.json` (38 BOMs),
  `prellenado_config_v2.json` (435 BOMs dedup por OT) y
  `casuistica_boms_detalle.json`.

## Limitación declarada (no tapar)

**No existe el BOM de la oferta que CONECTA presentó.** Se buscó en el casuístico
(0 BOMs con Santa Isabel/TSGF), en `~/Downloads`, en `~/Desktop` y en el repo Satec.
Solo se conoce su **precio**. Por eso la comparación de alcance es aproximada: el
ganador cotizó un alcance explícito que CONECTA pudo haber ofrecido completo,
parcial o distinto. Antes de concluir sobre H2 y H3 hay que abrir la cotización
original.
