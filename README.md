# AlphaAlgebra

**An experimental symbolic reasoning system for algebraic problems.**

AlphaAlgebra explores how explicit mathematical representations, symbolic transformations, and independently checkable proof steps can support algebra problem solving. The initial target is olympiad-style algebra, developed incrementally from a small, testable formal core.

> **Project status:** v0.1.0 symbolic prototype. The package includes a typed exact-polynomial core, per-symbol domains and assumptions, a parser and renderer for single polynomial relations, three registered transformations with separate exact checkers, typed solution/identity/factorization goals, verified bounded breadth-first search, and a command-line interface. A deterministic synthetic generator covers six narrow problem families; the evaluation engine rechecks returned proofs, records search metrics and provenance, and supports family-level data splits. The current CI suite contains 133 tests. This is a completed first prototype milestone for the supported fragment, not a general Olympiad algebra solver. It does not yet support natural-language statements, systems, symbolic denominators, general rational equations, or inequalities; no learned policy or official Olympiad benchmark is included.

## Relationship to AlphaGeometry

This repository preserves code and project history derived from [Google DeepMind's AlphaGeometry](https://github.com/google-deepmind/alphageometry), released with [“Solving Olympiad Geometry without Human Demonstrations”](https://www.nature.com/articles/s41586-023-06747-5).

AlphaAlgebra is an independent experimental extension developed in the AlphaGeometry research lineage. It investigates whether a similarly inspectable symbolic-search approach can be developed for algebra. The inherited geometry implementation is not an algebra engine, and its geometry-specific rules, datasets, checkpoints, and reported results must not be interpreted as evidence of algebra capability.

This repository is not an official Google or Google DeepMind product, and no affiliation, review, endorsement, or acceptance by Google DeepMind is implied. The long-term aspiration is to produce a technically sound contribution that could be proposed for upstream consideration.

## Research direction

The initial research question is:

> Can learned guidance improve the efficiency of symbolic algebra proof search while preserving independently verified correctness?

The architecture is hybrid from the outset: symbolic candidate generation and independent verification define the trusted core, while a neural policy is introduced only after a deterministic symbolic baseline exists and an efficiency bottleneck has been measured. This keeps the architecture neural-ready without making an untrained or unverified model part of the correctness boundary.

### Design principles

- **Correctness before cleverness:** a proposed transformation is not accepted merely because a model suggested it.
- **Explicit conditions:** transformations must record preconditions and side conditions, including denominator and sign constraints.
- **Inspectable derivations:** proof steps should be represented as structured data, not opaque natural-language claims.
- **Independent verification:** proof checking must be separated from candidate generation and search.
- **Reproducibility:** datasets, evaluation splits, software versions, seeds, and failure cases must be documented.
- **Scope discipline:** geometry-specific code is preserved unless a concrete, reviewed reuse case is established.

## Current scope

The supported input fragment consists of one equation or order relation over exact polynomial expressions. The parser supports rational and decimal constants, identifiers, addition, subtraction, multiplication, division by a nonzero rational constant, parentheses, implicit multiplication, and non-negative integer powers.

The registered transformation rules are:
- Polynomial equation-to-zero normalization.
- Exact factorization of supported univariate quadratics with rational roots.
- Exact solving of supported univariate linear equations, subject to declared domains and assumptions.

The goal layer includes exact equation solutions, polynomial identities, and rational-root quadratic factorization. The search engine accepts only candidate transitions that pass their registered checker. The CLI exposes parsing, supported linear solving, supported quadratic factorization, a## Repository layout

```text
alphaalgebra/
  __main__.py
  core/
    ast.py
    assumptions.py
    domains.py
    polynomial.py
    proof_state.py
    relations.py
    transformations.py
  problem/
    goals.py
    parser.py
    renderer.py
  rules/
    base.py
    polynomial.py
    registry.py
  verification/
    rule_checkers.py
    verifier.py
  search/
    candidates.py
    symbolic.py
    state_keys.py
  data/
    synthetic.py
  evaluation/
    symbolic.py
  tests/
docs/
  ALPHAALGEBRA_SPEC.md
  ARCHITECTURE_OVERHAUL.md
  SYNTHETIC_BASELINE.md
```


The original geometry implementation remains in the repository root for provenance and reference. The AlphaAlgebra package is kept separate from those geometry modules.

## Development

Requirements: Python 3.10 or newer. The initial package uses only the Python standard library.

Install from the repository root:

```bash
python -m pip install -e .
```

Run the tests:

```bash
python -m unittest discover -s alphaalgebra/tests -v
```

The editable install provides the `alphaalgebra` command. From the repository root, `python -m alphaalgebra` is also available.

### Quickstart

```bash
alphaalgebra parse "2x + 1 = 7"
alphaalgebra solve "2x + 1 = 7"
alphaalgebra solve "2x + 1 = 7" --domain integer
alphaalgebra factor "x^2 - 5x + 6 = 0"
alphaalgebra benchmark --## Roadmap

1. **v0.1.0 symbolic prototype — complete for the documented fragment:** exact polynomial AST, domain-aware assumptions, parser/renderer, three independently checked rules, typed goals, bounded search, CLI, synthetic generation, and family-aware evaluation.
2. **Broaden symbolic mathematics:** add substitution, elimination, systems, rational equations, and inequalities with explicit preconditions and independent checkers.
3. **External evaluation:** curate held-out Olympiad algebra problems with source/licensing review, then report solve coverage and failure categories.
4. **Learned guidance experiment:** only after a meaningful symbolic baseline and measured search bottleneck exist; compare under matched budgets without making the model a correctness authority.

See the [technical specification](docs/ALPHAALGEBRA_SPEC.md), [architecture overhaul](docs/ARCHITECTURE_OVERHAUL.md), and [synthetic baseline protocol](docs/SYNTHETIC_BASELINE.md).

## Provenance and licensing

The inherited AlphaGeometry files retain their original notices and licensing terms. AlphaGeometry software is distributed under Apache-2.0; other upstream materials may have separate terms, including CC BY 4.0. See the repository's LICENSE and the archived upstream README in the repository history.

New AlphaAlgebra code in this contribution is provided under Apache-2.0, consistent with the repository's software licensing. Preserve upstream copyright and attribution notices when modifying or redistributing inherited files.

## Acknowledgement

AlphaGeometry was developed by Google DeepMind and collaborators. This project acknowledges that work as its technical and research starting point; it does not represent the original authors or organization.
