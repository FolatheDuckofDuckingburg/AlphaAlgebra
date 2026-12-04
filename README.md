# AlphaAlgebra

**An experimental symbolic reasoning system for algebraic problems.**

AlphaAlgebra explores whether explicit mathematical representations, symbolic transformations, and independently checkable proof steps can support algebra problem solving. Its research target is Olympiad-style algebra, approached incrementally.

> **Project status: v0.1.0 symbolic prototype, extended with a merged linear-system elimination rule; experimental neural core on a feature branch.** The package includes a typed exact-polynomial core, per-symbol domains and assumptions, a parser and renderer for single polynomial relations, three single-equation transformations, separately checked elimination and substitution rules for exactly two linear equations, typed goals, verified bounded breadth-first search, and a command-line interface. A deterministic synthetic generator covers six narrow problem families; the evaluation engine rechecks returned proofs, records search metrics and provenance, and supports family-level data splits. The systems rule is available through the typed rule API but is not exposed through the parser or CLI. The experimental learning package adds a small dependency-free MLP with backpropagation and an XOR test; it is not yet connected to proof search and does not make mathematical validity decisions. GitHub reports no workflow runs or status checks for the merged systems PR, so hosted CI success is not claimed. This remains a narrow symbolic prototype, not a general Olympiad algebra solver. The parser still does not handle systems, natural-language statements, symbolic denominators, general rational equations, or inequalities. No official Olympiad benchmark or measured neural-guidance result is included.

## Quickstart

Requirements: Python 3.10 or newer. The package uses only the Python standard library.

Install from the repository root:

```bash
python -m pip install -e .
```

Run supported operations:

```bash
alphaalgebra parse "2x + 1 = 7"
alphaalgebra solve "2x + 1 = 7"
alphaalgebra solve "2x + 1 = 7" --domain integer
alphaalgebra factor "x^2 - 5x + 6 = 0"
alphaalgebra benchmark --count 60 --seed 2026
```

The benchmark command emits JSON containing its configuration, generator provenance, per-example outcomes, and aggregate metrics. See [Synthetic baseline](docs/SYNTHETIC_BASELINE.md) before interpreting those metrics.

Run the test suite:

```bash
python -m unittest discover -s alphaalgebra/tests -v
```

## Current mathematical scope

The parser accepts one equation or order relation over exact polynomial expressions. Supported syntax includes rational and decimal constants, identifiers, addition, subtraction, multiplication, division by a nonzero rational constant, parentheses, implicit multiplication, and non-negative integer powers.

The three single-equation transformation rules are:

1. Polynomial equation-to-zero normalization.
2. Exact factorization of supported univariate quadratics with rational roots.
3. Exact solving of supported univariate linear equations, subject to declared domains and assumptions.

The merged `eliminate_linear_variable` and `substitute_linear_variable` rules handle exactly two linear polynomial equations. Elimination replaces the first equation by an exact rational linear combination that removes a shared variable; substitution retains the first equation and replaces the second with the exact result of substituting the variable isolated by the first. Both are invertible rational row operations and have separate checkers. They are available through the typed rule API; the parser, CLI and synthetic benchmark do not yet expose system problems. See [linear-system elimination](docs/LINEAR_SYSTEM_ELIMINATION.md) and [linear-system substitution](docs/LINEAR_SYSTEM_SUBSTITUTION.md).

The goal layer includes exact equation solutions, polynomial identities, and rational-root quadratic factorization. The search engine accepts only candidate transitions that pass their registered checker.

The parser does not accept symbolic denominators, negative/fractional powers, chained relations, systems, or natural-language problem statements. The broader rule library does not yet implement substitution, general elimination, general rational equations, or inequalities. A high solve rate on the included synthetic families is not evidence of broad algebra ability.

## Research direction

The central research question is:

> Can learned guidance improve the efficiency of symbolic algebra proof search while preserving independently verified correctness?

The architecture separates symbolic candidate generation, independent verification, and bounded search. An experimental dependency-free MLP now provides a small neural-computation foundation. It is not yet a search policy. Any future neural policy may rank legal candidates but must never determine mathematical validity or override a failed checker. See [Experimental neural core](docs/NEURAL_CORE.md).

### Design principles

- **Correctness before cleverness:** a proposed transformation is not accepted merely because a model suggested it.
- **Explicit conditions:** transformations must record preconditions and side conditions, including domain and sign constraints.
- **Inspectable derivations:** proof steps are structured data, not opaque natural-language claims.
- **Independent verification:** proof checking is separate from candidate generation and search.
- **Reproducibility:** datasets, evaluation splits, software versions, seeds, and failure cases are documented.
- **Scope discipline:** geometry-specific code is preserved unless a concrete, reviewed reuse case is established.

## Repository layout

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
    systems.py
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
  learning/
    network.py
  tests/
docs/
  ALPHAALGEBRA_SPEC.md
  ARCHITECTURE_OVERHAUL.md
  SYNTHETIC_BASELINE.md
```

The inherited geometry implementation remains in the repository root for provenance and reference. The AlphaAlgebra package is kept separate from those geometry modules.

## Roadmap

1. **v0.1.0 symbolic prototype — complete for the documented fragment:** exact polynomial AST, domain-aware assumptions, parser/renderer, three independently checked single-equation rules, typed goals, bounded search, CLI, synthetic generation, and family-aware evaluation.
2. **Verified linear-system step — merged:** one exact, invertible elimination operation for a pair of linear equations, with a separate checker; system parsing and full solving remain future work.
3. **Broaden symbolic mathematics:** system-aware problem representation and parsing; verified substitution and elimination; rational equations with denominator constraints; inequalities with sign-sensitive transformations.
4. **External evaluation:** curate held-out Olympiad algebra problems with source/licensing review, then report solve coverage and failure categories.
5. **Neural guidance experiment:** the dependency-free MLP core is implemented as an isolated experiment. Before connecting it to proof search, define a leakage-resistant candidate-ranking dataset and compare against symbolic-only search under matched budgets. The verifier remains the correctness authority.

See the [technical specification](docs/ALPHAALGEBRA_SPEC.md), [architecture overhaul](docs/ARCHITECTURE_OVERHAUL.md), and [synthetic baseline protocol](docs/SYNTHETIC_BASELINE.md).

## Relationship to AlphaGeometry

This repository preserves code and project history derived from [Google DeepMind's AlphaGeometry](https://github.com/google-deepmind/alphageometry), released with [“Solving Olympiad Geometry without Human Demonstrations”](https://www.nature.com/articles/s41586-023-06747-5).

AlphaAlgebra is an independent experimental extension developed in the AlphaGeometry research lineage. The inherited geometry implementation is not an algebra engine, and its geometry-specific rules, datasets, checkpoints, and reported results must not be interpreted as evidence of algebra capability.

This repository is not an official Google or Google DeepMind product, and no affiliation, review, endorsement, or acceptance by Google DeepMind is implied.

## Provenance and licensing

The inherited AlphaGeometry files retain their original notices and licensing terms. AlphaGeometry software is distributed under Apache-2.0; other upstream materials may have separate terms, including CC BY 4.0. See the repository's LICENSE and the archived upstream README in the repository history.

New AlphaAlgebra code in this contribution is provided under Apache-2.0, consistent with the repository's software licensing. Preserve upstream copyright and attribution notices when modifying or redistributing inherited files.

## Acknowledgement

AlphaGeometry was developed by Google DeepMind and collaborators. This project acknowledges that work as its technical and research starting point; it does not represent the original authors or organization.
