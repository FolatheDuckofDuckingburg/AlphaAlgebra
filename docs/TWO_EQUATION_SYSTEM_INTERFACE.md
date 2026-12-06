# Two-equation system interface

AlphaAlgebra currently supports one deliberately narrow system operation at a time:
an exact transformation of a pair of affine-linear polynomial equations over the
rationals.

## Input

Use exactly two equations separated by a semicolon:

```bash
alphaalgebra system-step "x + y = 5; x - y = 1" --rule eliminate
alphaalgebra system-step "x + y = 5; x - y = 1" --rule substitute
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

## Scope boundary

This command applies and verifies **one step**. It does not isolate both
variables, classify inconsistent or underdetermined systems, or establish a
complete solution set. A successful verification establishes the correctness
of the displayed equivalence transformation under the current exact-polynomial
contract; it is not a claim that the system has been solved.

The system interface is not included in the synthetic benchmark. Its behavior
is covered by parser and CLI unit tests.
