# Santa Isabel — licitación SSCC
# Un solo punto de entrada: `make` construye todo y deja los HTML en out/.
PY ?= /Users/victorvilche/.hermes/hermes-agent/venv/bin/python
SRC = src
VER = verify
OUT = out

.PHONY: all build verify clean hh matriz cotizacion ingenieria rfi sscc dossiers abrir

all: build verify        ## construye y verifica

build: hh matriz cotizacion ingenieria preguntas rfi sscc dossiers

hh:                              ## crudo de los BOMs → data/hh_fases_crudo.json
	$(PY) $(SRC)/extraer_hh_fases.py 5223 5217 5209 5221 5194 5222

matriz:
	$(PY) $(SRC)/matriz.py

cotizacion:
	$(PY) $(SRC)/cotizar.py
	$(PY) $(SRC)/cotizacion_html.py

rfi:
	$(PY) $(SRC)/rfi.py
	$(PY) $(SRC)/rfi_docx.py

sscc:                            ## academia + catalogo LEGO + arquitectura de servicio
	$(PY) $(SRC)/analisis_sscc.py
	$(PY) $(SRC)/lego.py
	$(PY) $(SRC)/academia.py
	$(PY) $(SRC)/servicio_svg.py
	$(PY) $(SRC)/academia_docx.py

preguntas:
	$(PY) $(SRC)/preguntas.py
	$(PY) $(SRC)/preguntas_html.py
	$(PY) $(SRC)/preguntas_cliente.py
	$(PY) $(SRC)/preguntas_cliente_html.py
	$(PY) $(SRC)/preguntas_docx.py

ingenieria:
	$(PY) $(SRC)/ingenieria.py
	$(PY) $(SRC)/arquitectura_svg.py
	$(PY) $(SRC)/ingenieria_html.py

# Los dos análisis viven aislados en analisis/<tema>/: dato.json, generar.py,
# verificar.py y el HTML. No comparten pipeline con la licitación.
ANALISIS = analisis

dossiers:                        ## SSR del entregable SCR + post-mortem EDAG/PMU + propuesta 2027 + campania EDAG
	$(PY) $(ANALISIS)/scr/generar.py
	$(PY) $(ANALISIS)/edag_postmortem/generar.py
	$(PY) $(ANALISIS)/campania_edag/generar.py
	$(PY) $(ANALISIS)/propuesta_2027/calcular.py
	$(PY) $(ANALISIS)/propuesta_2027/generar.py
	$(PY) $(ANALISIS)/scr/extraer_anexos.py
	$(PY) $(ANALISIS)/scr/generar_anexos_html.py

verify:
	$(PY) $(VER)/matriz.py
	$(PY) $(VER)/cotizacion.py
	$(PY) $(VER)/cotizacion_html.py
	$(PY) $(VER)/ingenieria.py
	$(PY) $(VER)/arquitectura.py
	$(PY) $(VER)/preguntas.py
	$(PY) $(VER)/preguntas_cliente.py
	$(PY) $(VER)/preguntas_docx.py
	$(PY) $(VER)/rfi.py
	$(PY) $(VER)/lego_academia.py
	$(PY) $(VER)/academia_docx.py
	$(PY) $(ANALISIS)/scr/verificar.py
	$(PY) $(ANALISIS)/scr/verificar_anexos.py
	$(PY) $(ANALISIS)/edag_postmortem/verificar.py
	$(PY) $(ANALISIS)/campania_edag/verificar.py
	$(PY) $(ANALISIS)/propuesta_2027/verificar.py

abrir:
	open -a "Google Chrome" "$(CURDIR)/$(OUT)/matriz.html"
	open -a "Google Chrome" "$(CURDIR)/$(OUT)/cotizacion.html"
	open -a "Google Chrome" "$(CURDIR)/$(OUT)/ingenieria.html"
	open -a "Google Chrome" "$(CURDIR)/$(OUT)/preguntas.html"
	open -a "Google Chrome" "$(CURDIR)/$(OUT)/preguntas_cliente.html"
	open -a "LibreOffice" "$(CURDIR)/$(OUT)/preguntas_cliente.docx"
	open -a "LibreOffice" "$(CURDIR)/$(OUT)/RFI_SSCC_CONECTA.docx"
	open -a "LibreOffice" "$(CURDIR)/$(OUT)/Academia_y_Catalogo_SSCC.docx"

clean:
	rm -f $(OUT)/*.html
