.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara257 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara257 demo
grafico:
	./bin/ara257 grafico assets/grafico.svg
serve:
	./bin/ara257 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara257 grafico /tmp/ara257-grafico-check.svg
	diff assets/grafico.svg /tmp/ara257-grafico-check.svg
	./bin/ara257 demo > /dev/null
	./bin/ara257 analisar exemplo/time.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
