# Verified linear-system elimination

## Scope

The rule `eliminate_linear_variable` accepts exactly two polynomial equations whose normalized residuals are both affine-linear over the rational coefficient field. It selects the lexicographically first variable whose coefficients are nonzero in both residuals.

Write the equations as

```text
E1: p1(x, ...) = 0
E2: p2(x, ...) = 0
```

and let `a` and `b` be the rational coefficients of the selected variable in `p1` and `p2), respectively. The rule replaces the first equation with

```text
b * p1 - a * p2 = 0
```

and retains the second equation unchanged.

## Why this preserves the solution set

The coefficient `b` is required to be nonzero. The transformation from the ordered pair `(E1, E2)` to `(b E1 - a E2, E2)` is represented by

```text
[ b  -a ]
[ 0   1 ]
```

whose determinant is `b != 0`. It is therefore an invertible row operation over the rational coefficient field. The original first equation can be recovered from the transformed pair by adding `a E2` and dividing by the known nonzero rational `b`. No symbolic expression is divided by, and no variable-domain assumption is needed.

## Verification boundary

The producer and checker are separate implementations. The checker independently:
- validates the two-equation input/output shape and unchanged assumptions;
- rejects nonlinear residuals and missing shared nonzero coefficients;
- recomputes the exact rational row operation from the source equations;
- compares the resulting canonical polynomial with the proposed first equation; and
- confirms that the second equation is retained exactly.

The producer and checker share the existing AST-to-polynomial conversion substrate. This is an independently implemented rule checker, not a formal proof assistant or a general theorem prover.

## Deliberate limitations

- Exactly two equations are accepted.
- Both equations must be polynomial and total degree at most one.
- A variable must have a nonzero coefficient in both equations.
- The rule performs one elimination step; it does not solve the system.
- The current parser and CLI still accept one relation at a time.
- The rule is not yet part of the synthetic benchmark families.

The implementation is developed on `feat/verified-linear-system-elimination`. It must pass the full CI suite and review before being described as part of a released version.
