# Two-equation system interface

AlphaAlgebra supports verified row operations and bounded proof search for exactly two
affine-linear polynomial equations over the rationals. It also exposes a separate,
direct exact classifier for the unique / inconsistent / infinitely-many distinction.

## Input

Use exactly two equations separated by a semicolon:

```bash
alphaalgebra system-step "x + y = 5; x - y = 1" --rule eliminate
alphaalgebra system-step "x + y = 5; x - y = 1" --rule substitute
alphaalgebra system-solve "x + y = 5; x - y = 1"
alphaalgebra system-classify "x + y = 5; x - y = 1"
```

The separator is structural. A single equation, three equations, an empty
equation, or an inequality is rejected. Each equation uses the existing exact
polynomial parser; symbolic denominators and nonlinear terms are unsupported.

## Rules

- `--rule eliminate` applies the registered exact elimination row operation.
- `--rule substitute` applies the registered substitution row operation.
- The default is `eliminate`.

Both transformations retain the other equation that justifies the row operation.
The CLI independently checks the proposed `TransformationStep` using the
registered verifier before displaying it. A failed check is an error, not a
warning.

## Multi-step solving

`system-solve` runs bounded breadth-first search over registered, independently
verified transformations. The current narrow path can:

1. eliminate or substitute a shared variable using an exact rational row
   operation;
2. reach a pair of equations in which each equation contains one distinct
   variable; and
3. isolate both variables with a separate completion rule and independent
   checker.

For example:

```bash
alphaalgebra system-solve "x + y = 5; x - y = 1"
```

The expected exact assignments are `x = 3` and `y = 2`. The returned proof
contains the intermediate transformations, and every transition is checked
before search accepts it.

## Exact solution-set classification

The `system-classify` command calls
`alphaalgebra.search.classify_linear_system`, a direct exact classifier for
exactly two affine-linear equations in exactly two syntactically present
variables over the unrestricted rational domain. It distinguishes:

- `unique`: returns exact rational assignments;
- `inconsistent`: the equations have no common solution;
- `infinitely_many`: the equations are dependent and have infinitely many
  rational solutions.

For example:

```bash
alphaalgebra system-classify "x + y = 5; x - y = 1"
```

The result is `unique`, with `x = 3` and `y = 2`. The classifier uses exact
determinant and rank-consistency checks; it is not a bounded proof-search result
and does not produce a sequence of verified row operations.

The classifier rejects nonlinear expressions, systems without exactly two
syntactically present variables, and non-default assumptions. Classification
under integer, natural-number, positivity, or nonzero restrictions is not yet
implemented.

## Scope boundary

The bounded `system-solve` proof search still targets a narrow class of unique
2×2 affine-linear systems over the rationals. It is incomplete:
`frontier_exhausted`, `depth_limit_reached`, `node_budget_exhausted`, and
`time_limit_reached` must not be interpreted as a proof that no unique
solution exists. The direct classifier covers the three solution-set
categories only within its narrower documented contract; it does not expand
the proof-search rule set. The system interface is not included in the
synthetic single-equation benchmark. Its behavior is covered by parser,
classifier, rule-checker, search, and CLI unit tests.
