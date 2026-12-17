"""Verified completion for a reduced pair of independent linear equations.

This rule is intentionally narrow: each equation must already contain exactly
one distinct variable with a nonzero rational coefficient. It then isolates
both variables in one independently checkable equivalence transition.
"""
from dataclasses import dataclass
from fractions import Fraction

from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Rational, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState, RelationSemantics, TransformationStep
from alphaalgebra.core.relations import Equation


RULE_SOLVE_SEPARATED_LINEAR_SYSTEM = "solve_separated_linear_system"


def _difference(left: Expr, right: Expr) -> Polynomial:
    return polynomial_from_expr(left) + polynomial_from_expr(right) * Polynomial.constant(-1)


def _coefficients(poly: Polynomial) -> tuple[dict[str, Fraction], Fraction] | None:
    variables: dict[str, Fraction] = {}
    constant = Fraction(0)
    for monomial, coefficient in poly.terms:
        if not monomial:
            constant += coefficient
        elif len(monomial) == 1 and monomial[0][1] == 1:
            name = monomial[0][0]
            variables[name] = variables.get(name, Fraction(0)) + coefficient
        else:
            return None
    return {name: value for name, value in variables.items() if value}, constant


def _isolated_value(relation: Equation) -> tuple[str, Fraction] | None:
    try:
        data = _coefficients(_difference(relation.left, relation.right))
    except (TypeError, ValueError, AttributeError):
        return None
    if data is None:
        return None
    variables, constant = data
    if len(variables) != 1:
        return None
    name, coefficient = next(iter(variables.items()))
    return name, -constant / coefficient


def _allowed_by_assumptions(state: ProofState, variable: str, value: Fraction) -> bool:
    assumptions = state.assumptions
    domain = assumptions.domain_of(variable)
    if assumptions.is_integer(variable) and value.denominator != 1:
        return False
    if domain is not None and domain.value == "natural" and value < 0:
        return False
    if assumptions.is_nonzero(variable) and value == 0:
        return False
    if assumptions.is_positive(variable) and value <= 0:
        return False
    return True


@dataclass(frozen=True, slots=True)
class LinearSystemSolutionGoal:
    """A pair of exact values for two distinct variables under the state assumptions."""

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 2:
            return False
        values = []
        for relation in state.relations:
            if not isinstance(relation, Equation) or not isinstance(relation.left, Symbol) or not isinstance(relation.right, Rational):
                return False
            values.append((relation.left.name, relation.right.value))
        if values[0][0] == values[1][0]:
            return False
        return all(_allowed_by_assumptions(state, name, value) for name, value in values)


class SolveSeparatedLinearSystemRule:
    """Isolate both variables after verified row operations separate the equations."""

    rule_id = RULE_SOLVE_SEPARATED_LINEAR_SYSTEM
    version = "1.0.0"

    def is_applicable(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 2:
            return False
        if not all(isinstance(relation, Equation) for relation in state.relations):
            return False
        first = _isolated_value(state.relations[0])
        second = _isolated_value(state.relations[1])
        return (
            first is not None
            and second is not None
            and first[0] != second[0]
            and _allowed_by_assumptions(state, first[0], first[1])
            and _allowed_by_assumptions(state, second[0], second[1])
        )

    def apply(self, state: ProofState) -> TransformationStep:
        if not self.is_applicable(state):
            raise ValueError("system must contain two separated, uniquely solvable linear equations")
        values = tuple(_isolated_value(relation) for relation in state.relations)
        after = ProofState(
            tuple(Equation(Symbol(name), Rational(value)) for name, value in values),
            state.assumptions,
        )
        return TransformationStep(
            rule_id=self.rule_id,
            before=state,
            after=after,
            semantics=RelationSemantics.EQUIVALENCE,
            side_conditions=(),
        )


def verify_separated_linear_system_solution(step: TransformationStep) -> bool:
    """Recompute both exact roots; reject altered values, variables, or metadata."""
    if not isinstance(step, TransformationStep):
        return False
    if (
        step.rule_id != RULE_SOLVE_SEPARATED_LINEAR_SYSTEM
        or step.semantics is not RelationSemantics.EQUIVALENCE
        or step.side_conditions != ()
        or not isinstance(step.before, ProofState)
        or not isinstance(step.after, ProofState)
        or step.before.assumptions != step.after.assumptions
        or len(step.before.relations) != 2
        or len(step.after.relations) != 2
        or not all(isinstance(item, Equation) for item in step.before.relations)
        or not all(isinstance(item, Equation) for item in step.after.relations)
    ):
        return False
    expected = tuple(_isolated_value(relation) for relation in step.before.relations)
    if any(value is None for value in expected):
        return False
    if expected[0][0] == expected[1][0]:
        return False
    for relation, (name, value) in zip(step.after.relations, expected):
        if not isinstance(relation.left, Symbol) or relation.left.name != name:
            return False
        if not isinstance(relation.right, Rational) or relation.right.value != value:
            return False
        if not _allowed_by_assumptions(step.before, name, value):
            return False
    return True
