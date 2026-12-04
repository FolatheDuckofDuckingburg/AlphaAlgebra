# Verified linear-system substitution

## Scope

The rule `substitute_linear_variable` accepts exactly two polynomial equations whose normalized residuals are affine-linear over the rational coefficient field. It selects the lexicographically first variable with a nonzero rational coefficient in both equations.

Write the residual equations as

```text
E1: a*x + r = 0
E2: b*x + s = 0
```

where `a` and `b` are nonzero rational constants and `r` and `s` contain no occurrence of `x`. The rule retains E1 and replaces E2 with

```text
s - (b/a)*r = 0
```

which is obtained by computing `E2 - (b/a)*E1`. This is the exact result of substituting `x = -r/a` from E1 into E2.

## Why this preserves the solution set

The transformation on the ordered pair of residual equations is

```text
(E1, E2) -> (E1, E2 - (b/a)*E1)
```

with matrix

```text
[ 1       0 ]
[ -b/a    1 ]
```

whose determinant is 1. It is an invertible elementary row operation over Q. The original E2 can be recovered by adding `(b/a)*E1` to the transformed second equation. The division is only by the known nonzero rational coefficient `a`; no symbolic denominator or additional variable assumption is introduced.

## Verification boundary

The producer and checker are separate implementations. The checker independently:
- validates the two-equation input/output shape and unchanged assumptions;
- requires affine-linear residuals and a shared variable with nonzero rational coefficients;
- recomputes the exact substitution result from the source residuals; and
- checks that the first equation is retained exactly and the proposed second residual matches.

The producer and checker share the existing AST-to-polynomial conversion substrate. This is a separately implemented rule checker, not a formal proof assistant or a general theorem prover.

## Deliberate limitations

- Exactly two equations are accepted.
- Both equations must be polynomial and total degree at most one.
- A shared variable must have a nonzero rational coefficient in both equations.
- The rule performs one substitution step; it does not solve the system or express a final solution set.
- The parser, CLI and synthetic benchmark do not yet expose systems.
- The rule chooses the lexicographically first eligible variable; variable-selection heuristics are not learned or evaluated.
