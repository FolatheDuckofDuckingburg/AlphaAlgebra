"""Exact elimination for pairs of linear polynomial equations.

The rule performs an invertible elementary row operation on a two-equation
system. It replaces E1 by c2*E1 - c1*E2, where c1 and c2 are the nonzero
rational coefficients of a shared variable. E2 is retained unchanged.
"""
from fractions import Fraction

from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Rational, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState, RelationSemantics, TransformationStep
from alphaalgebra.core.relations import Equation


RULE_ELIMINATE_LINEAR_VARIABLE = "eliminate_linear_variable"


def _linear_coefficients(polynomial: Polynomial) -> dict[str, Fraction] | None:
    """Return variable coefficients plus constant under a total-degree <= 1 contract."""
    coefficients: dict[str, Fraction] = {}
    for monomial, value in polynomial.terms:
        if not monomial:
            continue
        if len(monomial) != 1 or monomial[0][1] != 1:
            return None
        name = monomial[0][0]
        coefficients[name] = coefficients.get(name, Fraction(0)) + value
    return coefficients


def _polynomial_to_expr(polynomial: Polynomial) -> Expr:
    terms: list[Expr] = []
    for monomial, coefficient in polynomial.terms:
        factors: list[Expr] = []
        if coefficient != 1 or not monomial:
            factors.append(Rational(coefficient))
        for name, exponent in monomial:
            symbol = Symbol(name)
            factors.append(symbol if exponent == 1 else Power(symbol, Rational(exponent)))
        terms.append(factors[0] if len(factors) == 1 else Multiply(tuple(factors)))
    if not terms:
        return Rational(0)
    return terms[0] if len(terms) == 1 else Add(tuple(terms))


def _elimination_data(state: ProofState):
    if not isinstance(state, ProofState) or len(state.relations) != 2:
        return None
    first, second = state.relations
    if not isinstance(first, Equation) or not isinstance(second, Equation):
        return None
    try:
        p1 = polynomial_from_expr(first.left) + polynomial_from_expr(first.right) * Polynomial.constant(-1)
        p2 = polynomial_from_expr(second.left) + polynomial_from_expr(second.right) * Polynomial.constant(-1)
    except (TypeError, ValueError):
        return None
    c1 = _linear_coefficients(p1)
    c2 = _linear_coefficients(p2)
    if c1 is None or c2 is None:
        return None
    shared = sorted(name for name in c1.keys() & c2.keys() if c1[name] and c2[name])
    if not shared:
        return None
    variable = shared[0]
    eliminated = p1 * Polynomial.constant(c2[variable]) + p2 * Polynomial.constant(-c1[variable])
    return eliminated


class LinearVariableEliminationRule:
    """Eliminate one shared variable from a pair of linear equations exactly."""

    rule_id = RULE_ELIMINATE_LINEAR_VARIABLE
    version = "1.0.0"

    def is_applicable(self, state: ProofState) -> bool:
        return _elimination_data(state) is not None

    def apply(self, state: ProofState) -> TransformationStep:
        eliminated = _elimination_data(state)
        if eliminated is None:
            raise ValueError("state is not a supported pair of linear equations with a shared variable")
        after = ProofState(
            (Equation(_polynomial_to_expr(eliminated), Rational(0)), state.relations[1]),
            state.assumptions,
        )
        return TransformationStep(
            rule_id=self.rule_id,
            before=state,
            after=after,
            semantics=RelationSemantics.EQUIVALENCE,
            side_conditions=(),
        )
