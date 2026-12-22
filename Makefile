# Makefile delgado (D112): cada objetivo delega en scripts/tareas.py (fuente única, funciona sin make).
# Sin Docker local: `db` y `full` de §15.4 quedan fuera (usa `db-crear`; el prod-like se valida en CI).
.PHONY: db-crear backend-install migrate import api front-install front test test-perf test-front build-front lint demo fhir-validate

db-crear backend-install migrate import api front-install front test test-perf test-front build-front lint demo fhir-validate:
	python scripts/tareas.py $@
