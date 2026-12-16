# ARA 216 — Mentoria em Rede
.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara216 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara216 demo

grafico:
	./bin/ara216 grafico assets/grafico.svg

serve:
	./bin/ara216 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara216 grafico /tmp/ara216-grafico-check.svg
	diff assets/grafico.svg /tmp/ara216-grafico-check.svg
	./bin/ara216 demo > /dev/null
	./bin/ara216 parear exemplo/programa.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
