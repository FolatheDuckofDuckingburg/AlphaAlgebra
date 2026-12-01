"""Deterministic, provenance-aware synthetic algebra problem generation."""

from dataclasses import dataclass
from fractions import Fraction
import random

from alphaalgebra.core.ast import Add, Multiply, Power, Rational, Symbol
from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.domains import Domain
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation
from alphaalgebra.problem.goals import EquationSolutionGoal, Goal, QuadraticFactorizationGoal
from alphaalgebra.problem.renderer import render_state
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.search.candidates import generate_candidates


GENERATOR_VERSION = "0.1.0"
LINEAR_RULE_ID = "solve_linear_equation"
QUADRATIC_RULE_ID = "factor_rational_quadratic"

DEFAULT_FAMILIES = (
    "linear_one_sided",
    "linear_both_sides",
    "linear_integer_domain",
    "linear_natural_domain",
    "quadratic_integer_roots",
    "quadratic_fractional_roots",
)


@dataclass(frozen=True, slots=True)
class SyntheticExample:
    """One generated problem with explicit family and generation provenance."""

    example_id: str
    family: str
    seed: int
    initial_state: ProofState
    goal: Goal
    expected_rule_id: str
    generator_version: str = GENERATOR_VERSION

    def to_record(self) -> dict:
        if isinstance(self.goal, EquationSolutionGoal):
            goal_record = {
                "type": "equation_solution",
                "variable": self.goal.variable,
                "value": str(self.goal.value.value),
            }
        elif isinstance(self.goal, QuadraticFactorizationGoal):
            goal_record = {
                "type": "quadratic_factorization",
                "variable": self.goal.variable,
            }
        else:
            raise TypeError("unsupported synthetic goal type")
        return {
            "id": self.example_id,
            "family": self.family,
            "seed": self.seed,
            "generator": "alphaalgebra.synthetic",
            "generator_version": self.generator_version,
            "source_kind": "synthetic",
            "redistribution": "generated",
            "initial_state": render_state(self.initial_state),
            "assumptions": {
                "nonzero": sorted(self.initial_state.assumptions.nonzero),
                "positive": sorted(self.initial_state.assumptions.positive),
                "integer": sorted(self.initial_state.assumptions.integer),
                "domains": {
                    name: domain.value
                    for name, domain in self.initial_state.assumptions.domains
                },
            },
            "goal": goal_record,
            "expected_rule_id": self.expected_rule_id,
        }


def _nonzero_integer(rng: random.Random, low: int = -5, high: int = 5) -> int:
    value = 0
    while value == 0:
        value = rng.randint(low, high)
    return value


def _rational_root(rng: random.Random, *, non_integer: bool = False) -> Fraction:
    if non_integer:
        denominator = rng.randint(2, 5)
        numerator = rng.randint(-8, 8)
        while numerator % denominator == 0:
            numerator = rng.randint(-8, 8)
        return Fraction(numerator, denominator)
    denominator = rng.randint(1, 4)
    numerator = rng.randint(-8, 8)
    return Fraction(numerator, denominator)


def _build_example(
    family: str,
    index: int,
    seed: int,
    rng: random.Random,
) -> SyntheticExample:
    x = Symbol("x")

    if family in ("linear_one_sided", "linear_integer_domain", "linear_natural_domain"):
        coefficient = _nonzero_integer(rng)
        if family == "linear_integer_domain":
            solution = Fraction(rng.randint(-8, 8), 1)
            assumptions = Assumptions(domains={"x": Domain.INTEGER})
        elif family == "linear_natural_domain":
            solution = Fraction(rng.randint(0, 8), 1)
            assumptions = Assumptions(domains={"x": Domain.NATURAL})
        else:
            solution = _rational_root(rng)
            assumptions = Assumptions()
        offset = Fraction(rng.randint(-8, 8), 1)
        result = coefficient * solution + offset
        state = ProofState(
            (Equation(
                Add((Multiply((Rational(coefficient), x)), Rational(offset))),
                Rational(result),
            ),),
            assumptions,
        )
        goal = EquationSolutionGoal("x", Rational(solution))
        expected_rule = LINEAR_RULE_ID

    elif family == "linear_both_sides":
        left_coefficient = _nonzero_integer(rng)
        right_coefficient = rng.randint(-5, 5)
        while right_coefficient == left_coefficient:
            right_coefficient = rng.randint(-5, 5)
        solution = _rational_root(rng)
        left_offset = Fraction(rng.randint(-8, 8), 1)
        right_offset = (
            left_coefficient - right_coefficient
        ) * solution + left_offset
        state = ProofState((
            Equation(
                Add((
                    Multiply((Rational(left_coefficient), x)),
                    Rational(left_offset),
                )),
                Add((
                    Multiply((Rational(right_coefficient), x)),
                    Rational(right_offset),
                )),
            ),
        ))
        goal = EquationSolutionGoal("x", Rational(solution))
        expected_rule = LINEAR_RULE_ID

    elif family in ("quadratic_integer_roots", "quadratic_fractional_roots"):
        if family == "quadratic_integer_roots":
            root_one = Fraction(rng.randint(-6, 6), 1)
            root_two = Fraction(rng.randint(-6, 6), 1)
        else:
            root_one = _rational_root(rng, non_integer=True)
            root_two = _rational_root(rng, non_integer=True)
        leading = Fraction(rng.randint(1, 3), 1)
        linear = -leading * (root_one + root_two)
        constant = leading * root_one * root_two
        polynomial = Add((
            Multiply((Rational(leading), Power(x, Rational(2)))),
            Multiply((Rational(linear), x)),
            Rational(constant),
        ))
        state = ProofState((Equation(polynomial, Rational(0)),))
        goal = QuadraticFactorizationGoal("x")
        expected_rule = QUADRATIC_RULE_ID

    else:
        raise ValueError(f"unknown synthetic problem family: {family}")

    return SyntheticExample(
        example_id=f"AA-SYN-{family}-{index:05d}",
        family=family,
        seed=seed,
        initial_state=state,
        goal=goal,
        expected_rule_id=expected_rule,
    )


def generate_synthetic_examples(
    count: int,
    *,
    seed: int = 0,
    families: tuple[str, ...] = DEFAULT_FAMILIES,
) -> tuple[SyntheticExample, ...]:
    """Generate balanced deterministic examples and verify each first-step rule.

    Count is the total number of examples. Families are assigned round-robin,
    so the result is balanced up to one example when count is not divisible by
    the number of selected families.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("count must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    if not isinstance(families, tuple) or not families:
        raise ValueError("families must be a non-empty tuple")
    if len(set(families)) != len(families):
        raise ValueError("families must not contain duplicates")
    unknown = set(families) - set(DEFAULT_FAMILIES)
    if unknown:
        raise ValueError(f"unknown synthetic families: {sorted(unknown)}")

    rng = random.Random(seed)
    registry = default_rule_registry()
    family_counts = {family: 0 for family in families}
    examples = []
    for index in range(count):
        family = families[index % len(families)]
        family_index = family_counts[family]
        family_counts[family] += 1
        example = _build_example(family, family_index, seed, rng)
        candidates = generate_candidates(example.initial_state, registry)
        if not any(step.rule_id == example.expected_rule_id for step in candidates.candidates):
            raise RuntimeError(
                f"generated example {example.example_id} has no verified "
                f"{example.expected_rule_id} candidate"
            )
        examples.append(example)
    return tuple(examples)
