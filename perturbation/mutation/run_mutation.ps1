# One-command mutation testing runner for the perturbation/ slice.
# Run from the repo root.

$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..\..")

pip install -q -r perturbation/requirements.txt

Write-Host "== sanity: pytest against bridge =="
python -m pytest perturbation/tests -x -q

Write-Host "== mutmut run =="
try {
    mutmut --paths-to-mutate=perturbation/bridges/ `
           --runner="python -m pytest perturbation/tests -x -q" `
           run
} catch {
    # mutmut returns non-zero if any mutants survive. That is signal, not failure.
}

Write-Host "== mutmut results =="
mutmut results
