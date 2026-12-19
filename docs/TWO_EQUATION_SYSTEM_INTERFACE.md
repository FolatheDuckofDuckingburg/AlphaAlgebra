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

## Scope boundary

The solver currently targets unique 2×2 affine-linear systems over the
rationals. It is incomplete: it does not reliably classify inconsistent or
underdetermined systems, and `frontier_exhausted`, `depth_limit_reached`,
`node_budget_exhausted`, or `time_limit_reached` must not be interpreted as a
proof that no unique solution exists. The system interface is not included in
the synthetic single-equation benchmark. Its behavior is covered by parser,
rule-checker, search, and CLI unit tests.
