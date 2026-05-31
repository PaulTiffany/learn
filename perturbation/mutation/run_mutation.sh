#!/usr/bin/env bash
# One-command mutation testing runner for the perturbation/ slice.
# Run from the repo root.
set -euo pipefail

cd "$(dirname "$0")/../.."

pip install -q -r perturbation/requirements.txt

echo "== sanity: pytest against bridge =="
python -m pytest perturbation/tests -x -q

echo "== mutmut run =="
mutmut --paths-to-mutate=perturbation/bridges/ \
       --runner="python -m pytest perturbation/tests -x -q" \
       run || true

echo "== mutmut results =="
mutmut results
