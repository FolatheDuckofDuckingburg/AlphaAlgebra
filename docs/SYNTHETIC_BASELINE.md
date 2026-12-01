# Synthetic symbolic baseline

**Status:** implemented engineering evaluation fixture for AlphaAlgebra v0.1.0. This is not an Olympiad benchmark.

## Purpose

The synthetic pipeline checks whether the current rule registry, typed goals, bounded search, and independent checkers work together on generated examples. The generator deliberately creates problems inside the implemented rule fragment. Results therefore measure implementation coverage on these templates, not general mathematical reasoning ability.

## Generated families

| Family | Generated task | Expected rule |
|---|---|---|
| `linear_one_sided` | One-variable linear equation with a rational solution | `solve_linear_equation` |
| `linear_both_sides` | Linear variable terms on both sides | `solve_linear_equation` |
| `linear_integer_domain` | Linear equation with an integer-declared variable and integer solution | `solve_linear_equation` |
| `linear_natural_domain` | Linear equation with a natural-declared variable and non-negative integer solution | `solve_linear_equation` |
| `quadratic_integer_roots` | Univariate quadratic with integer roots | `factor_rational_quadratic` |
| `quadratic_fractional_roots` | Univariate quadratic with non-integer rational roots | `factor_rational_quadratic` |

Coefficients and roots are generated with exact integers and fractions. No floating-point arithmetic is used in the algebra representation.

## Provenance

Each generated record includes:

- Stable synthetic example ID and generator family
- Global random seed and generator version
- Synthetic-source marker
- Rendered initial relation
- Declared assumptions and per-symbol domains
- Typed goal and expected first-step rule

The generator also checks that the expected first-step rule appears among the independently verified candidates before returning the example.

## Evaluation procedure

For every example, the evaluator:

1. Runs bounded breadth-first search with the default rule registry.
2. Records the search status, expanded nodes, discovered states, proof length, and elapsed time.
3. Rechecks every returned transition using the registered independent checker.
4. Checks that the proof path is chained from the original state and that its final state satisfies the typed goal.
5. Reports aggregate and per-family solve counts and proof-validity counts.

The JSON report includes the search budgets, registered rule IDs, generator versions, seeds, per-example rows, and aggregate metrics.

## Reproduction

From the repository root:

```bash
python -m pip install -e .
alphaalgebra benchmark --count 60 --seed 2026
```

For a smaller smoke run:

```bash
alphaalgebra benchmark --count 24 --seed 2026 --max-depth 3 --max-nodes 50
```

The test suite includes a 24-example smoke evaluation that asserts all generated examples are solved and every returned proof is independently rechecked under those limits. This is a regression test for the current synthetic templates, not a separately curated benchmark result.

## Family-aware splitting

Use `split_examples_by_family` to assign entire generator families to train, validation, or test partitions. The function rejects overlapping family assignments and examples whose families have not been assigned. This prevents the same named generator family from appearing in multiple partitions.

Example:

```python
from alphaalgebra.data import generate_synthetic_examples
from alphaalgebra.evaluation import split_examples_by_family

examples = generate_synthetic_examples(120, seed=2026)
split = split_examples_by_family(
    examples,
    train_families=("linear_one_sided", "linear_both_sides"),
    validation_families=("linear_integer_domain", "linear_natural_domain"),
    test_families=("quadratic_integer_roots", "quadratic_fractional_roots"),
)
```

This split is intentionally by family, not a random row split. It also means each partition tests different task families, so comparisons across partitions are not directly interchangeable.

## Limitations

- The generator is designed around the current three transformation rules.
- It does not generate substitution, elimination, systems, symbolic-denominator, inequality, functional-equation, or natural-language tasks.
- The expected rule is known from the generator construction.
- The benchmark does not measure generalization to unseen mathematical problem families.
- No neural policy is trained or evaluated.
- No official Olympiad problem or external solution corpus is included.

A strong score on these synthetic examples is evidence that the current software path works on its intended templates. It is not evidence that AlphaAlgebra solves Olympiad algebra broadly.
