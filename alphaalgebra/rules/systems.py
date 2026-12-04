"""Exact substitution and elimination for pairs of linear polynomial equations.

Both rules operate over Q on exactly two affine-linear polynomial equations.
They retain an equation that justifies the transformation, so their row-operation
interpretations are invertible and preserve the system's solution set.
"""
from fractions import Fraction

from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Rational, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState, RelationSemantics, TransformationStep
from alphaalgebra.core.relations import Equation


RULE_ELIMINATE_LINEAR_VARIABLE = "eliminate_linear_variable"
RULE_SUBSTITUTE_LINEAR_VARIABLE = "substitute_linear_variable"


def _linear_coefficients(polynomial: Polynomial) -> dict[str, Fraction] | None:
    """Return variable coefficients under a total-degree <= 1 contract."""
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


def _system_residuals(state: ProofState):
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
    if _linear_coefficients(p1) is None or _linear_coefficients(p2) is None:
        return None
    return p1, p2


def _shared_variable_data(state: ProofState):
    residuals = _system_residuals(state)
    if residuals is None:
        return None
    p1, p2 = residuals
    c1 = _linear_coefficients(p1)
    c2 = _linear_coefficients(p2)
    shared = sorted(name for name in c1.keys() & c2.keys() if c1[name] and c2[name])
    if not shared:
        return None
    return p1, p2, c1, c2, shared[0]


class LinearVariableEliminationRule:
    """Eliminate one shared variable using an invertible rational row operation."""

    rule_id = RULE_ELIMINATE_LINEAR_VARIABLE
    version = "1.0.0"

    def is_applicable(self, state: ProofState) -> bool:
        return _shared_variable_data(state) is not None

    def apply(self, state: ProofState) -> TransformationStep:
        data = _shared_variable_data(state)
        if data is None:
            raise ValueError("state is not a supported pair of linear equations with a shared variable")
        p1, p2, c1, c2, variable = data
        eliminated = p1 * Polynomial.constant(c2[variable]) + p2 * Polynomial.constant(-c1[variable])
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


class LinearVariableSubstitutionRule:
    """Substitute the value isolated by E1 into E2 while retaining E1."""

    rule_id = RULE_SUBSTITUTE_LINEAR_VARIABLE
    version = "1.0.0"

    def is_applicable(self, state: ProofState) -> bool:
        return _shared_variable_data(state) is not None

    def apply(self, state: ProofState) -> TransformationStep:
        data = _shared_variable_data(state)
        if data is None:
            raise ValueError("state is not a supported pair of linear equations with a shared variable")
        p1, p2, c1, c2, variable = data
        # E1 is a*x + r = 0, hence x = -r/a. Substituting in E2
        # gives p2 - (b/a)*p1 = 0. The coefficient a is a known
        # nonzero rational, so no symbolic denominator or hidden condition occurs.
        substituted = p2 + p1 * Polynomial.constant(-c2[variable] / c1[variable])
        after = ProofState(
            (state.relations[0], Equation(_polynomial_to_expr(substituted), Rational(0))),
            state.assumptions,
        )
        return TransformationStep(
            rule_id=self.rule_id,
            before=state,
            after=after,
            semantics=RelationSemantics.EQUIVALENCE,
            side_conditions=(),
        )
