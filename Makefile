PY := .venv/bin/python
WEIGHTS := ExtraLight Light Regular Semibold Bold Black
PKG := sanspromath
TEXMF ?= $(shell kpsewhich -var-value TEXMFHOME)

all: fonts
.venv: requirements.txt
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt && touch .venv
fonts: .venv
	$(PY) sources/build.py
check: .venv            # use make -j4 check test
	@echo $(WEIGHTS) | xargs -n 1 -P 3 $(PY) tests/check.py
test:
	tests/run.sh
specimen:
	cd docs && OPENTYPEFONTS="$(CURDIR)/fonts//:" TEXINPUTS="$(CURDIR)/tex//:" lualatex -interaction=nonstopmode -halt-on-error specimen.tex >/dev/null
install:                # into your personal texmf tree; needs no admin rights
	mkdir -p "$(TEXMF)/fonts/opentype/sanspromath" "$(TEXMF)/tex/latex/sanspromath"
	cp fonts/*.otf "$(TEXMF)/fonts/opentype/sanspromath/"
	cp tex/sanspromath.sty "$(TEXMF)/tex/latex/sanspromath/"
dist:                   # a texmf-tree zip for LaTeX, and a plain OTF zip for other applications
	rm -rf dist && mkdir -p dist/tds/fonts/opentype/$(PKG) dist/tds/tex/latex/$(PKG) dist/tds/doc/latex/$(PKG)
	cp fonts/*.otf dist/tds/fonts/opentype/$(PKG)/
	cp tex/$(PKG).sty dist/tds/tex/latex/$(PKG)/
	cp README.md OFL.txt docs/specimen.tex docs/specimen.pdf dist/tds/doc/latex/$(PKG)/
	cd dist/tds && zip -qr ../$(PKG).zip .
	mkdir -p dist/SansProMath-otf
	cp fonts/*.otf OFL.txt docs/specimen.pdf dist/SansProMath-otf/
	cd dist && zip -qr SansProMath-otf.zip SansProMath-otf
.PHONY: all fonts check test specimen install dist
