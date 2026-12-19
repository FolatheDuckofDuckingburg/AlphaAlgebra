# AlphaAlgebra

**NCCL · Computational Mathematics & Reasoning**

*Verified symbolic reasoning for algebraic problems.*

[![NCCL](https://img.shields.io/badge/NCCL-Research-243B53?style=flat-square)](https://github.com/NCCL-Research) [![Discipline](https://img.shields.io/badge/Research-Computational%20Mathematics-496B8A?style=flat-square)](#research-area) [![Status](https://img.shields.io/badge/Status-Experimental%20Prototype-C18A45?style=flat-square)](#project-status)

AlphaAlgebra is an experimental research project in the **Computational Mathematics & Reasoning** area of the **Neural Computation and Cognition Lab (NCCL)**. It investigates how explicit symbolic representations, independently verified transformations, and (eventually) learned search guidance can work together in mathematical reasoning.

> AlphaAlgebra is a computational mathematics and neuro-symbolic AI project. It is **not** a neuroscience study, and its experimental neural network is not evidence about biological learning or cognition.

## Research area

| Field | Classification |
|---|---|
| Lab | Neural Computation and Cognition Lab (NCCL) |
| Research area | Computational Mathematics & Reasoning |
| Technical focus | Symbolic reasoning, formal verification, search, experimental neural guidance |
| Project type | Independent experimental research software |
| Current release | `v0.1.0` |

## Project status

**An experimental symbolic reasoning system for algebraic problems.**

AlphaAlgebra explores whether explicit mathematical representations, symbolic transformations, and independently checkable proof steps can support algebra problem solving. Its research target is Olympiad-style algebra, approached incrementally.

> **Project status: v0.1.0 experimental symbolic prototype with a verified two-equation solver and an isolated neural core.** The package includes a typed exact-polynomial core, per-symbol domains and assumptions, a parser and renderer for single relations and exactly two-equation systems, three single-equation transformations, separately checked elimination and substitution rules, a separately checked system-completion rule, an exact rational classifier for two-variable affine-linear systems, typed goals, verified bounded breadth-first search, and a command-line interface. The `system-step` command exposes one independently verified row operation; `system-solve` searches for a verified derivation to exact assignments for supported unique 2×2 affine-linear systems over the rationals. This system solver is deliberately incomplete: search limits or an exhausted rule set do not prove that a system has no solution or is non-unique. A deterministic synthetic generator covers six narrow single-equation problem families; the evaluation engine rechecks returned proofs, records search metrics and provenance, and supports family-level data splits. The experimental learning package adds a small dependency-free MLP with backpropagation and an XOR test; it is not connected to proof search and does not make mathematical validity decisions. The latest main-branch Actions run passed on 2026-12-19. This remains a narrow symbolic prototype, not a general Olympiad algebra solver. The parser does not handle natural-language statements, symbolic denominators, general rational equations, or inequalities. No official Olympiad benchmark or measured neural-guidance result is included.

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
alphaalgebra system-step "x + y = 5; x - y = 1" --rule eliminate
alphaalgebra system-step "x + y = 5; x - y = 1" --rule substitute
alphaalgebra system-solve "x + y = 5; x - y = 1"
alphaalgebra system-classify "x + y = 5; x - y = 1"
alphaalgebra benchmark --count 60 --seed 2026
```

The benchmark command emits JSON containing its configuration, generator provenance, per-example outcomes, and aggregate metrics. See [Synthetic baseline](docs/SYNTHETIC_BASELINE.md) before interpreting those metrics.

Run the test suite:

```bash
python -m unittest discover -s alphaalgebra/tests -v
```

## Current mathematical scope

The parser accepts one equation or order relation over exact polynomial expressions. The `parse_system` entry point accepts exactly two equations separated by a semicolon for the supported linear-system commands. Supported syntax includes rational and decimal constants, identifiers, addition, subtraction, multiplication, division by a nonzero rational constant, parentheses, implicit multiplication, and non-negative integer powers.

The three single-equation transformation rules are:

1. Polynomial equation-to-zero normalization.
2. Exact factorization of supported univariate quadratics with rational roots.
3. Exact solving of supported univariate linear equations, subject to declared domains and assumptions.

The merged `eliminate_linear_variable` and `substitute_linear_variable` rules handle exactly two linear polynomial equations. Elimination replaces the first equation by an exact rational linear combination that removes a shared variable; substitution retains the first equation and replaces the second with the exact result of substituting the variable isolated by the first. Both are invertible rational row operations and have separate checkers. The `system-step` CLI applies one of these transformations and runs its independent checker before printing the proof step. The separate `system-solve` command performs bounded search over these transformations and a narrow completion rule that isolates two already-separated variables. Every returned transition is checked independently. The `system-classify` command uses a separate exact rational classifier to distinguish unique, inconsistent, and infinitely-many-solution cases for two-variable affine-linear systems over the unrestricted rationals. This classifier is not part of bounded proof search; resource exhaustion is still not evidence that no solution exists. Systems are not included in the synthetic benchmark. See [linear-system elimination](docs/LINEAR_SYSTEM_ELIMINATION.md) and [linear-system substitution](docs/LINEAR_SYSTEM_SUBSTITUTION.md).

The goal layer includes exact equation solutions, polynomial identities, and rational-root quadratic factorization. The search engine accepts only candidate transitions that pass their registered checker.

The parser does not accept symbolic denominators, negative/fractional powers, chained relations, or natural-language problem statements. The system interface is limited to exactly two affine-linear equations in two variables over the rationals. Its bounded proof-search solver can complete a narrow multi-step path when elimination or substitution separates the variables; it does not classify search failures as mathematical non-solutions. The separate `system-classify` command exactly distinguishes unique, inconsistent, and infinitely-many-solution systems within its unrestricted-rational affine-linear contract. Assumption-aware classification, larger systems, general rational equations, and inequalities remain unsupported. A high solve rate on the included synthetic families is not evidence of broad algebra ability.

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
    system_solution.py
    registry.py
  verification/
    rule_checkers.py
    verifier.py
  search/
    candidates.py
    linear_system.py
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
2. **Verified 2×2 linear-system solving and classification — narrow milestone complete:** exact elimination and substitution rules have separate checkers; bounded search composes them and a separately checked completion rule to produce exact assignments for supported unique systems. The `system-step` and `system-solve` CLI commands expose the one-step and multi-step interfaces. The separate `system-classify` API and CLI distinguish unique, inconsistent, and infinitely-many-solution systems over the unrestricted rationals. Assumption-aware classification remains future work.
3. **Broaden symbolic mathematics:** extend verified multi-step system solving and goals; rational equations with denominator constraints; inequalities with sign-sensitive transformations.
4. **External evaluation:** curate held-out Olympiad algebra problems with source/licensing review, then report solve coverage and failure categories.
5. **Neural guidance experiment:** the dependency-free MLP core is implemented as an isolated experiment. Before connecting it to proof search, define a leakage-resistant candidate-ranking dataset and compare against symbolic-only search under matched budgets. The verifier remains the correctness authority.

See the [technical specification](docs/ALPHAALGEBRA_SPEC.md), [architecture overhaul](docs/ARCHITECTURE_OVERHAUL.md), [two-equation system interface](docs/TWO_EQUATION_SYSTEM_INTERFACE.md), and [synthetic baseline protocol](docs/SYNTHETIC_BASELINE.md).

## NCCL research context and ecosystem

AlphaAlgebra sits within NCCL's computational mathematics and reasoning work. Its connection to the lab is methodological and interdisciplinary: it studies mathematical reasoning systems using symbolic computation, search, verification, and exploratory machine learning.

AlphaAlgebra is related to NCCL's learning-system projects, but it has a separate technical responsibility:

- [Noggimigo](https://github.com/NCCL-Research/noggimigo) is the Socratic tutoring runtime and owns lesson state, pedagogical decisions, and learner feedback.
- [Noggin](https://github.com/NCCL-Research/Noggin) is the learner-facing adaptive learning experience.
- [RADIANT](https://github.com/NCCL-Research/RADIANT) is the research project evaluating whether tutors diagnose student reasoning from intermediate work.
- **AlphaAlgebra** is the specialist symbolic mathematics and proof-verification project. It may eventually provide independently verified algebra results and derivations to Noggimigo.

These are ecosystem relationships and proposed integration pathways, not claims of existing runtime integration. AlphaAlgebra is not currently a Noggimigo dependency or the verifier used by Noggin. RADIANT's reasoning-diagnosis outcomes must remain distinct from mathematical solver correctness.

See [Ecosystem Integration](docs/ECOSYSTEM_INTEGRATION.md) for the proposed data flow, integration contract, invariants, and implementation sequence.

NCCL project affiliation does not imply institutional accreditation, external sponsorship, or endorsement by any university or third party.

## Relationship to AlphaGeometry

This repository preserves code and project history derived from [Google DeepMind's AlphaGeometry](https://github.com/google-deepmind/alphageometry), released with [“Solving Olympiad Geometry without Human Demonstrations”](https://www.nature.com/articles/s41586-023-06747-5).

AlphaAlgebra is an independent experimental extension developed in the AlphaGeometry research lineage. The inherited geometry implementation is not an algebra engine, and its geometry-specific rules, datasets, checkpoints, and reported results must not be interpreted as evidence of algebra capability.

This repository is not an official Google or Google DeepMind product, and no affiliation, review, endorsement, or acceptance by Google DeepMind is implied.

## Provenance and licensing

The inherited AlphaGeometry files retain their original notices and licensing terms. AlphaGeometry software is distributed under Apache-2.0; other upstream materials may have separate terms, including CC BY 4.0. See the repository's LICENSE and the archived upstream README in the repository history.

New AlphaAlgebra code in this contribution is provided under Apache-2.0, consistent with the repository's software licensing. Preserve upstream copyright and attribution notices when modifying or redistributing inherited files.

## Acknowledgement

AlphaGeometry was developed by Google DeepMind and collaborators. This project acknowledges that work as its technical and research starting point; it does not represent the original authors or organization.
