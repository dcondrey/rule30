PY ?= python3
# Set iteration order and the stamped build date are the build's only nondeterminism.
export PYTHONHASHSEED := 0
export ATLAS_GENERATED := $(shell cat rule30-proof-atlas/build/GENERATED)

.PHONY: atlas verify fetch-artifacts

# Rebuild rule30-proof-atlas/atlas-data.json from data/research-metadata/.
atlas:
	cd rule30-proof-atlas && $(PY) build/1-build-base.py && $(PY) build/2-enrich.py && $(PY) build/3-mirror-finalize.py

# The committed atlas must equal a rebuild, and every fetched artifact must match its recorded sha256.
verify: atlas
	git diff --exit-code --stat -- rule30-proof-atlas/atlas-data.json
	$(PY) scripts/fetch_artifacts.py --check

# Download the large data files listed in artifacts/MANIFEST.tsv and verify them.
fetch-artifacts:
	$(PY) scripts/fetch_artifacts.py
