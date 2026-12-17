# AlphaAlgebra: Technical Specification

**Status:** v0.1.0 symbolic prototype with verified one-step linear-system elimination and substitution; merged experimental neural core  
**Project:** AlphaAlgebra  
**Repository origin:** `google-deepmind/alphageometry`  
**Implementation status:** The `alphaalgebra` package contains a typed exact-polynomial core, per-symbol domains and assumptions, a single-relation parser/renderer, three single-equation transformations, separately checked linear-system elimination and substitution rules, typed goals, verified bounded breadth-first search, a CLI, and a deterministic synthetic generator/evaluation pipeline with family-level splits. The two linear-system rules are available through system parsing and the `system-step` CLI. Each invocation applies exactly one independently checked row operation to exactly two affine-linear equations over Q; this is not a complete or multi-step system solver. The dependency-free MLP with sigmoid activations, mean-squared error, backpropagation, deterministic initialization, and XOR tests is part of the current package, but it is not connected to proof search. The latest listed main-branch Actions run (2026-12-06, commit `ff8b843bd1c545ba4c4984efcce33a79d159d321`) completed successfully. The project still lacks natural-language parsing, system goals and multi-step system solving, symbolic denominators, general rational equations, inequalities, a trained candidate-ranking policy, and an official Olympiad benchmark. The project still lacks natural-language parsing, system-aware parsing/goals, symbolic denominators, general rational equations, inequalities, a trained candidate-ranking policy, and an official Olympiad benchmark. It is not a general Olympiad algebra solver.

## 1. Purpose

AlphaAlgebra is an experimental system for solving and explaining algebra problems through explicit, inspectable mathematical reasoning.

The initial research target is Olympiad-style algebra, approached incrementally. The first implementation should establish a reliable symbolic foundation and an independent proof-step verifier. Learned guidance is a later, optional component whose value must be demonstrated experimentally.

The project is inspired by the search-and-learning structure of AlphaGeometry, but it is **not** a claim that AlphaGeometry's geometry-specific reasoning system transfers directly to general algebra.

## 2. Research question

The central question is:

> Can learned step-ranking improve the efficiency of symbolic algebra proof search while preserving independently verified mathematical correctness?

This is a hypothesis to test, not an assumed outcome.

Subquestions:

1. Which algebra problem families can a bounded symbolic engine solve reliably?
2. Does neural ranking reduce search effort compared with symbolic-only search?
3. Can an independent verifier reject invalid transformations, missing preconditions, and solution-set changes?
4. Does guidance trained on generated traces generalise to held-out problem families?

## 3. Initial scope

### Included in the first domain

- Polynomial expressions and identities
- Linear and quadratic equations
- Factorisation and expansion
- Substitution and elimination in small systems
- Rational expressions, with explicit denominator constraints
- Basic inequalities, with sign-sensitive transformations
- Elementary sequences and functional equations only after the core equation engine is stable

### Explicitly out of scope for the first milestone

- A general-purpose computer algebra system
- Unrestricted theorem proving
- Full coverage of IMO algebra
- Advanced abstract algebra (groups, rings, fields, ideals, modules)
- Geometry-specific constructions and deduction rules
- Neural generation of unchecked proof steps as an authority

## 4. Design principles

1. **Correctness before cleverness.** A small verified engine is preferable to a broad unreliable solver.
2. **Symbolic-first baseline.** Implement and measure symbolic search before introducing a neural policy.
3. **Independent verification.** The component proposing a transformation must not be the sole authority deciding whether it is valid.
4. **Explicit conditions.** Track domains, assumptions, nonzero conditions, and inequality sign conditions.
5. **Structured representations.** Parse expressions into an abstract syntax tree (AST); do not use raw string rewriting as the reasoning substrate.
6. **Provenance.** Every rule, dataset item, and reported result should have a traceable source and verification status.
7. **Reproducibility.** Pin dependencies, record configurations and seeds, preserve test fixtures, and distinguish measured results from intended work.

## 5. Proposed architecture

### 5.1 Problem interface

A normalized problem record should contain:

- Stable problem identifier
- Original statement and source
- Parsed goals and assumptions
- Variable declarations and domains
- Normalization version
- Parsing status and any unresolved ambiguity

The original statement must be preserved separately from its normalized representation. The relation parser handles one equation or order relation over the supported polynomial fragment. A separate `parse_system` interface accepts exactly two equations for the limited one-step linear-system operations; neither parser handles natural-language statements.

### 5.2 Algebra representation

Use a typed AST for expressions and relations. The initial node vocabulary should cover:

- Integer and rational constants
- Symbols with declared domains
- Addition, multiplication, powers
- Equality and inequality relations
- Fractions or division nodes with denominator conditions
- Finite conjunctions and disjunctions where needed

Each proof state should carry its assumptions and side conditions. The representation must distinguish syntactic equality from mathematical equivalence.

### 5.3 Symbolic transformation engine

Rules are explicit, named transformations with:

- Input pattern and output construction
- Preconditions
- Side conditions
- Semantic justification
- Rule version and tests

Initial rule families include normalization, expansion, factorization, substitution, equation balancing, and safe inequality transformations.

Rules must not silently divide by an expression that may be zero, cancel a potentially zero factor, or multiply an inequality by an expression of unknown sign.

### 5.4 Search

The first search implementation should be deterministic and symbolic-only. It should expose:

- Candidate rule applications
- Search depth and node budget
- Visited-state handling
- Termination conditions
- A complete or explicitly truncated search trace

Search heuristics may initially be hand-designed and must be documented. The baseline should be reproducible.

### 5.5 Independent verifier

The verifier checks each proposed transition against the rule's formal semantics and recorded preconditions.

It should detect, at minimum:

- Invalid algebraic identities
- Missing domain restrictions
- Division by zero or cancellation of an unconstrained zero factor
- Invalid inequality direction changes
- Extraneous solutions introduced by non-equivalent transformations
- Incorrect claims that two equations or systems have the same solution set

Where a transformation preserves only implication in one direction, the proof state and goal logic must record that distinction. The system must not label it as equivalence.

A computer algebra library such as SymPy may support parsing, simplification, and baseline checks. It must not be treated as an independent proof certificate merely because it returns a simplified expression. The verifier's guarantees and limitations must be documented.

### 5.6 Optional learned policy (later phase)

A neural model may rank legal candidate transformations or estimate search priorities.

It must not:

- Define mathematical validity
- Override failed verifier checks
- Convert an unverified natural-language explanation into a proof
- Be required for the initial symbolic baseline

The policy should consume structured problem/search-state features and return rankings or scores over candidate actions. The symbolic engine remains responsible for generating legal candidates; the verifier remains responsible for checking transitions.

### 5.7 Explanation renderer

Render verified traces into readable derivations. Every displayed step should map to a specific rule application and its conditions. If a step is heuristic, incomplete, or not independently verified, label it accordingly rather than presenting it as a proof.

## 6. Dataset and provenance

Create a dataset namespace named **IMO-Algebra** for problem indexing and evaluation, subject to source and redistribution review.

Each record should include:

- ID in the form `IMO-YYYY-Pn`
- Year and problem number
- Original statement and source URL/reference
- Algebra topic tags
- Normalized problem representation
- Solution source and attribution
- Proof trace, if available
- Verification status and verifier version
- License/redistribution status

Do not assume that an online solution is licensed for redistribution. Keep source text, normalized data, generated traces, and derived annotations distinguishable.

Official Olympiad problems should initially be treated primarily as evaluation material, not as a sufficient training corpus. Synthetic training traces may be generated by applying known valid rules to generated expressions, but every generated transition must pass the verifier.

Prevent leakage by splitting at the problem or template-family level. Near-duplicate generated examples must not cross train and test splits.

## 7. Evaluation plan

### Baselines

1. **Symbolic-only:** deterministic rule application and search.
2. **Neural-only (optional research comparison):** evaluated for proposal quality, never accepted as a correctness authority.
3. **Neural-guided symbolic search:** learned ranking over legal symbolic candidates, with the same verifier and resource budget.

### Metrics

- Problem solve rate by topic and difficulty
- Proof validity rate
- Per-step verifier acceptance/rejection
- Search nodes expanded
- Runtime and memory
- Search-budget sensitivity
- Constraint and solution-set preservation
- Generalisation to held-out problem families

Report denominators, timeout policy, hardware, software versions, random seeds, and confidence intervals where appropriate. Do not tune on the final held-out evaluation set.

## 8. Milestones and acceptance criteria

### M0 — Repository and provenance boundary

- Preserve upstream attribution and the existing Apache-2.0 license.
- Record the upstream commit from which the project begins.
- Keep geometry-specific files intact until their reuse or retirement is deliberately reviewed.
- Establish AlphaAlgebra documentation and a separate development branch.

**Acceptance:** origin and license are documented; no upstream files are silently removed or relabeled.

### M1 — Formal algebra core

- Define immutable AST nodes for exact rational constants, symbols, sums, products, and powers.
- Define explicit number-domain labels and symbol assumptions.
- Define typed equality and order relations.
- Add unit tests for construction invariants and invalid inputs.
- [x] Implement a small exact parser and renderer for single polynomial relations, including rational constants, decimal constants, implicit multiplication, and non-negative integer powers.

**Acceptance for this initial slice:** supported nodes enforce their basic type and construction invariants, and exact rational constants do not pass through floating-point representations.

### M2 — Symbolic rule kernel

- [x] Implement the exact polynomial equation-to-zero normalization rule.
- [x] Implement exact rational-root factorization for supported univariate quadratics.
- [x] Implement exact univariate linear-equation solving over the rational coefficient field.
- [x] Record rule identifiers, versions, equivalence semantics, and side-condition metadata.
- [x] Add separate registered checkers that compare exact polynomial residuals, expand proposed factors, or independently verify the unique linear root.
- [x] Preserve assumptions and enforce declared integer/natural domains plus nonzero/positive restrictions in the linear solver and its checker.
- [ ] Expand the rule library to multi-step systems, broader identities, general elimination, rational equations, and inequalities with explicit side conditions.
- [x] Add one verified elementary elimination step for exactly two affine-linear polynomial equations over Q, exposed through `parse_system` and `system-step`.
- [x] Add one verified substitution step for exactly two affine-linear polynomial equations over Q, exposed through `parse_system` and `system-step`.

**Acceptance boundary:** the implemented rules have focused positive, negative, unsupported-input, and tampering tests. The checkers are independent of the transformation producers, but share the exact AST-to-polynomial conversion substrate. This is a narrow trusted kernel, not a general proof verifier.
 
### M3 — Independent verification and symbolic search

- [x] Register a separate checker for every currently supported transformation rule.
- [x] Fail closed on unknown rules, checker exceptions, and rejected transitions.
- [x] Generate only candidates that match the requested source state and pass their registered checker.
- [x] Implement deterministic bounded breadth-first search with replayable successful paths.
- [x] Add typed exact equation-solution goals while retaining callable-goal compatibility.
- [x] Add an opt-in conservative polynomial state key that preserves assumptions and declared domains.
- [x] Add depth, expanded-node, and cooperative monotonic wall-clock budgets with explicit terminal statuses.
- [ ] Extend typed goals to identities, inequalities, systems, and multi-part Olympiad objectives.
- [ ] Measure baseline solve coverage and failure modes on generated problems.

The current search is incomplete beyond its rule library and resource budgets. The default state key is structural; the optional polynomial key only merges supported equations with identical exact normalized residuals and identical assumptions/domains. The wall-clock budget cannot interrupt one rule or checker call.

### M4 — Synthetic data and symbolic baseline evaluation

- [x] Define versioned synthetic problem records with generator family, seed, source kind, assumptions/domains, typed goal, and expected rule provenance.
- [x] Generate six deterministic linear and rational-root quadratic problem families.
- [x] Require each generated example to expose its expected independently checked first-step candidate.
- [x] Add family-level train/validation/test splitting with disjoint-family enforcement.
- [x] Evaluate bounded symbolic search and independently recheck every returned proof step.
- [x] Record solve status, proof validity, nodes, discovered states, runtime, rule versions, generator versions, seeds, and search budgets.
- [x] Expose the baseline through a JSON-emitting CLI command.

**Acceptance boundary:** the synthetic pipeline is implemented and covered by tests. It is intentionally matched to the current narrow rule set; its solve rate is not an Olympiad benchmark or evidence of generalization.

### M5 — External evaluation and broader mathematical coverage

- [ ] Extend the one-step linear-system interface into verified multi-step system solving; broaden rational equations and inequalities only with explicit preconditions and side conditions.
- [ ] Curate held-out Olympiad algebra problems with source and redistribution review.
- [ ] Define external topic/difficulty splits and report solve coverage, proof validity, resource use, and failure categories.

**Acceptance:** results are reproducible, denominators and timeouts are reported, and no training/evaluation leakage is introduced.

### M6 — Neural guidance experiment

- [x] Add an isolated, dependency-free MLP implementation with sigmoid activations, mean-squared error, backpropagation, deterministic initialization, and an XOR regression test.
- [ ] Define a leakage-resistant dataset of verified search states and legal candidate actions.
- [ ] Train a policy to rank legal candidate steps.
- [ ] Compare against symbolic-only search under matched budgets.
- Preserve verifier authority at every step.

**Acceptance:** report whether guidance improves measured search efficiency; a negative result is valid. The MLP implementation alone is not a learned search policy and does not demonstrate algebra-solving performance.

### M7 — Additional algebra domains

Expand only through separately specified and tested rule domains. Advanced abstract algebra is not part of the initial MVP.

## 9. Repository strategy

The existing repository is a geometry research codebase. Do not rename geometry modules in place or imply that their contents already implement algebra.

Initial strategy:

- Add AlphaAlgebra documentation in a dedicated `docs/` area.
- Build new algebra modules in a separate package namespace.
- Reuse generic neural/search infrastructure only after file-level review and tests.
- Treat geometry-specific graph, construction, rule, and dataset code as legacy/reference material until a reuse decision is documented.
- Keep the upstream LICENSE and notices intact; review attribution obligations before redistribution or substantial reuse.

A later repository separation may be considered after the provenance and dependency audit. Do not detach the fork network as part of this initial specification commit.

## 10. Risks and open decisions

- **Semantic soundness:** the exact formal semantics of each transformation must be specified.
- **Parser ambiguity:** natural-language Olympiad statements may require manual normalization and review.
- **Search explosion:** symbolic search may fail to scale; measure before adding a learned policy.
- **Dataset leakage:** generated templates can make evaluation deceptively easy.
- **Tool dependence:** CAS simplification is not equivalent to a proof certificate.
- **Scope creep:** advanced domains should not be mixed into the initial algebra kernel.
- **Licensing:** verify permissions for every external solution, dataset, and derived artifact.

Open decisions for implementation include the Python version and packaging layout, the initial AST serialization format, and whether a proof-assistant backend will be explored after the verifier prototype.

## 11. Current status

The v0.1.0 prototype contains immutable rational, symbol, sum, product, and power nodes; typed equations and order relations; exact sparse multivariate polynomial conversion; and proof states carrying assumptions and per-symbol number-domain declarations. Natural numbers are defined as non-negative integers. The relation parser and renderer handle one polynomial relation at a time; the separate system parser accepts exactly two equations for the supported one-step system interface.

The three transformations merged in v0.1.0 are polynomial equation-to-zero normalization, exact rational-root factorization of supported univariate quadratics, and exact univariate linear-equation solving. The linear-system interface provides one invertible elimination step and one substitution step for a pair of affine-linear polynomial equations over Q. Each replaces one equation by an exact rational row operation, retains the other equation, and has a separate checker that recomputes the proposed operation. Both are exposed through system parsing and the `system-step` CLI. There are no typed system goals or multi-step system search. Each has a separate checker. The polynomial checker compares exact source and target residuals; the factorization checker expands the proposed product; and the linear checker independently establishes the degree-one variable, checks the proposed rational root by substitution, and enforces declared domains and nonzero/positive assumptions. The checkers are independent of transformation producers but share the AST-to-polynomial conversion substrate.

Verified candidate generation and deterministic bounded breadth-first search support typed equation-solution, polynomial-identity, and quadratic-factorization goals. The package also includes conservative optional polynomial state keys, depth/node/cooperative-time budgets, a CLI, six deterministic synthetic problem families, family-level data splits, and an evaluation engine that rechecks returned proofs and records reproducibility metadata. The CI suite contains 133 tests. This is software validation and a synthetic regression baseline, not evidence of Olympiad-level solve coverage.

The prototype still lacks typed system goals and multi-step system solving, natural-language parsing, symbolic denominators, general rational equations, inequalities, a broad rule library, a trained candidate-ranking policy, and an official Olympiad benchmark. The inherited geometry implementation remains intact as provenance/reference material.
