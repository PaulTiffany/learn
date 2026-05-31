# Perturbation Testing for `learn`

A starter pattern for adding mutation testing to behavior in this repository that lives in Scheme, Atomese, or any other non-Python substrate.

## The pattern

Mutation testing tools like `mutmut` and `cosmic-ray` mutate Python source. They cannot mutate Scheme directly. To bring the *adequacy-measuring* property of mutation testing to a Scheme codebase, we use a two-layer construction.

1. **Bridge.** For a chosen behavioral slice, write a reference implementation in Python that mirrors the Scheme function call by call. Keep the structure close so a human can read both side by side and judge fidelity.
2. **Oracle.** Capture input-output fixtures with a documented rationale per case. The fixtures encode the spec the Scheme is claimed to implement.
3. **Tests.** Pytest asserts the bridge matches the oracles.
4. **Mutation.** Run `mutmut` against the bridge. Every surviving mutant is a hole: either the test suite is too loose, or the bridge does not actually mirror the spec.

The bridge is **human-judged**, by design. We are not claiming automated semantic equivalence between Scheme and Python. We are claiming that humans who read both can agree the Python is faithful to the Scheme, and that mutation testing then measures whether the test suite is tight enough to catch single-token regressions in that human-blessed bridge.

This is a small but real contribution to test infrastructure:
- It produces an executable specification of `learn` behavior in a language ML reviewers can read.
- It makes test-suite adequacy measurable instead of asserted.
- It scales gradually. Each new slice is one bridge, one oracle, one mutmut run, one PR.

## First slice: `tokenize-text`

The first slice ports `scm/attic/mst-parse/mst-parser.scm` `tokenize-text`. That function was chosen because:

- It is pure string manipulation, with no AtomSpace, Atomese, or matrix dependencies.
- It is deterministic.
- It has well-defined behavior with documented edge cases (UTF-8 prefix and suffix punctuation, infix dash padding, sequence remerging, left-wall prepending).
- It is a real production component, not a contrived example.

## Layout

```
perturbation/
  README.md                            this file
  requirements.txt                     mutmut, pytest
  bridges/
    tokenize.py                        Python port of tokenize-text
  oracles/
    tokenize_fixtures.json             input → expected token list with rationale
  tests/
    test_tokenize.py                   pytest asserting bridge matches oracles
  mutation/
    setup.cfg                          mutmut configuration
    run_mutation.sh                    one-command runner (POSIX shell)
    run_mutation.ps1                   one-command runner (PowerShell)
```

## Running the tests

```
pip install -r perturbation/requirements.txt
pytest perturbation/tests
```

## Running mutation testing

POSIX:
```
bash perturbation/mutation/run_mutation.sh
```

PowerShell:
```
powershell perturbation/mutation/run_mutation.ps1
```

Then:
```
mutmut results
mutmut show <id>
```

A clean run reports zero surviving mutants. If mutants survive, either the test suite needs another fixture, or the bridge does not mirror the Scheme at that point.

## Adding a new slice

1. Pick a Scheme function with bounded inputs and outputs and no AtomSpace dependency (or with the dependency cleanly mockable).
2. Add `perturbation/bridges/<name>.py` with a Python port. Keep structural correspondence to the Scheme so the bridge is human-readable as a translation.
3. Add `perturbation/oracles/<name>_fixtures.json` with input cases and rationale.
4. Add `perturbation/tests/test_<name>.py`.
5. Run pytest then mutmut. Iterate on fixtures until zero mutants survive.
6. Open a PR.

## Why this matters for `learn`

The `learn` project is a structural learning system. Structural claims about a system deserve structural tests. A test suite that survives mutation is making a claim about coverage it cannot back. This is the same pattern the system itself is studying at a different altitude.
