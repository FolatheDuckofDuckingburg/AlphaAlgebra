# Ecosystem Integration: AlphaAlgebra, Noggimigo, Noggin, and RADIANT

## Purpose

This document defines a conservative integration path between AlphaAlgebra and NCCL's learning-system projects. It distinguishes current capabilities from proposed work. It is an interface plan, not a claim that the projects are already connected.

## Roles and boundaries

| Project | Primary responsibility | Relationship to AlphaAlgebra |
|---|---|---|
| [AlphaAlgebra](https://github.com/NCCL-Research/AlphaAlgebra) | Exact symbolic algebra, proof search, and independent verification | Produces machine-checkable mathematical results and derivations for its supported fragment. |
| [Noggimigo](https://github.com/NCCL-Research/noggimigo) | Socratic tutoring runtime, lesson progression, answer checking, and learner feedback | Potential consumer of AlphaAlgebra as a specialist algebra-verification and derivation service. |
| [Noggin](https://github.com/NCCL-Research/Noggin) | Learner-facing adaptive learning experience | Could present Noggimigo sessions and their verified mathematical feedback. |
| [RADIANT](https://github.com/NCCL-Research/RADIANT) | Research evaluation of whether tutors diagnose mathematical reasoning from intermediate work | Could evaluate tutoring behaviour in tasks that use AlphaAlgebra, while keeping mathematical correctness and reasoning diagnosis as separate outcomes. |

## Proposed data flow

```text
Learner
  |
  v
Noggin experience
  |
  v
Noggimigo session
  |                         \
  | learner response        \ teaching strategy / feedback wording
  v                           v
AlphaAlgebra adapter       Optional language model
  |
  +--> exact result / proof steps / unsupported status
  |
  v
Noggimigo lesson engine
  |
  +--> decides correctness and lesson progression
  |
  v
Noggin presents feedback

RADIANT evaluates the tutor's diagnosis and feedback against a
separately specified research protocol; it is not in the runtime
correctness path.
```

The key separation is:

- AlphaAlgebra verifies supported mathematical transformations and results.
- Noggimigo owns lesson state, pedagogical decisions, and whether a response advances a lesson.
- A language model may help phrase an explanation, but must not override a verifier or advance a lesson.
- Noggin presents the learning experience; it should not duplicate mathematical authority.
- RADIANT evaluates tutor behaviour. It must not treat AlphaAlgebra's proof checker as a measure of whether a tutor understood a learner's reasoning.

## Current integration status

**No runtime integration is implemented yet.** AlphaAlgebra and Noggimigo are independent repositories and have independent test suites. The Noggimigo README currently documents its own deterministic answer verifier and a small supported curriculum. AlphaAlgebra currently supports a narrow symbolic fragment, including exact univariate linear solving and bounded two-variable affine-linear systems. Its CLI and proof-search interface are experimental.

Do not describe AlphaAlgebra as Noggimigo's current verifier, or as a dependency of Noggin, until an adapter has been implemented, tested, and released.

## Integration contract

A future Noggimigo adapter should expose a small, typed boundary. The following is a conceptual contract, not an existing public API:

**Input**
- A normalized mathematical expression or equation.
- The declared domain and assumptions, where relevant.
- A requested operation, such as parse, solve, or verify a supplied derivation.
- An explicit resource budget for bounded search.

**Output**
- status: verified, not_verified, unsupported, or resource_limit.
- result: an exact value or normalized symbolic result when available.
- proof_steps: structured steps, each carrying the rule identifier and sufficient data for independent checking.
- assumptions: the conditions under which the result is valid.
- diagnostics: parse errors, unsupported syntax, failed checks, or search-limit information.

The adapter must preserve the distinction between not_verified, unsupported, and resource_limit. A search limit or missing rule is not evidence that a problem has no solution.

## Correctness and safety invariants

1. **Verifier authority:** only independently checked results may be marked verified.
2. **No model authority:** generated text or neural ranking must never establish mathematical validity.
3. **No silent fallback:** unsupported syntax must not silently fall back to a language model and then be presented as verified.
4. **Domain preservation:** domains, nonzero conditions, and other side conditions must travel with the result.
5. **Proof traceability:** every accepted step must identify a registered rule and pass its checker.
6. **Pedagogical separation:** Noggimigo remains responsible for deciding how a verified result is used in a lesson.
7. **Research separation:** RADIANT metrics for reasoning diagnosis, feedback quality, and calibration remain separate from symbolic solver correctness.

## Recommended implementation sequence

1. **Stabilize AlphaAlgebra's Python API.** Define documented parse/solve/verify entry points and typed result objects; avoid making Noggimigo depend on private modules or parsing CLI text.
2. **Build an optional Noggimigo adapter.** Keep AlphaAlgebra an optional dependency and call it only for supported algebra tasks. Preserve the existing deterministic verifier as the fallback for tasks outside the adapter's declared scope.
3. **Add cross-project contract tests.** Use a small shared set of examples covering exact answers, equivalent forms, invalid transformations, unsupported syntax, assumptions, and resource limits. Test both accepted and rejected cases.
4. **Expose verified feedback through Noggin.** The interface should show learner-appropriate explanations while retaining access to the structured result and its verification status.
5. **Evaluate with RADIANT.** Add protocol-defined cases that vary intermediate reasoning while holding final answers constant. Report diagnosis, evidence use, feedback quality, and mathematical correctness as distinct dimensions.

## Initial acceptance criteria

An integration milestone is not complete until:

- Noggimigo can invoke the adapter without requiring AlphaAlgebra for unrelated lessons.
- Supported results include exact values and machine-checkable proof steps.
- Unsupported and resource-limited cases are reported distinctly and do not become false claims of correctness.
- A deliberately invalid proof step is rejected by the independent checker.
- Existing Noggimigo lesson progression and deterministic fallback tests continue to pass.
- RADIANT's research labels and metrics are not derived from AlphaAlgebra's own predictions.

## Scope note

The projects share an ecosystem and may exchange well-defined capabilities, but they remain separately testable research systems. Integration should be incremental and evidence-driven rather than a tight coupling of all repositories.
