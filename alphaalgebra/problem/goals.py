"""Typed, inspectable goal specifications for supported algebra problems."""

from dataclasses import dataclass
from typing import Protocol

from alphaalgebra.core.ast import Multiply, Rational, Symbol
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.polynomial import polynomial_from_expr
from alphaalgebra.core.relations import Equation


class Goal(Protocol):
    """A mathematical objective that can be evaluated against a proof state."""

    def is_satisfied(self, state: ProofState) -> bool:
        """Return whether the state establishes this goal."""


def _rational_satisfies_assumptions(state: ProofState, variable: str, value) -> bool:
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
class EquationSolutionGoal:
    """Goal asserting that one variable has one exact rational solution."""

    variable: str
    value: Rational

    def __post_init__(self) -> None:
        if not isinstance(self.variable, str) or not self.variable.strip():
            raise ValueError("variable must be a non-empty string")
        if not isinstance(self.value, Rational):
            raise TypeError("value must be a Rational expression")

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not (
            isinstance(relation, Equation)
            and isinstance(relation.left, Symbol)
            and relation.left.name == self.variable
            and relation.right == self.value
        ):
            return False

        return _rational_satisfies_assumptions(
            state, self.variable, self.value.value
        )


@dataclass(frozen=True, slots=True)
class PolynomialIdentityGoal:
    """Goal asserting that one polynomial equation is an identity."""

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not isinstance(relation, Equation):
            return False
        try:
            return (
                polynomial_from_expr(relation.left)
                == polynomial_from_expr(relation.right)
            )
        except (TypeError, ValueError, AttributeError):
            return False


@dataclass(frozen=True, slots=True)
class QuadraticFactorizationGoal:
    """Goal asserting that a univariate quadratic equation is in product form."""

    variable: str | None = None

    def __post_init__(self) -> None:
        if self.variable is not None and (
            not isinstance(self.variable, str) or not self.variable.strip()
        ):
            raise ValueError("variable must be None or a non-empty string")

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not (
            isinstance(relation, Equation)
            and isinstance(relation.left, Multiply)
            and relation.right == Rational(0)
        ):
            return False
        try:
            polynomial = polynomial_from_expr(relation.left)
        except (TypeError, ValueError, AttributeError):
            return False
        variables = {
            name
            for monomial, _ in polynomial.terms
            for name, _ in monomial
        }
        if len(variables) != 1:
            return False
        variable = next(iter(variables))
        if self.variable is not None and variable != self.variable:
            return False
        degree = max(
            sum(exponent for _, exponent in monomial)
            for monomial, _ in polynomial.terms
        ) if polynomial.terms else 0
        if degree != 2:
            return False

        linear_factor_count = 0
        for factor in relation.left.factors:
            try:
                factor_polynomial = polynomial_from_expr(factor)
            except (TypeError, ValueError, AttributeError):
                return False
            if not factor_polynomial.terms:
                return False
            factor_variables = {
                name
                for monomial, _ in factor_polynomial.terms
                for name, _ in monomial
            }
            if factor_variables - {variable}:
                return False
            factor_degree = max(
                sum(exponent for _, exponent in monomial)
                for monomial, _ in factor_polynomial.terms
            )
            if factor_degree == 1:
                linear_factor_count += 1
            elif factor_degree != 0:
                return False
        return linear_factor_count == 2


@dataclass(frozen=True, slots=True)
class SolvedVariableGoal:
    """Goal asserting that a variable has been isolated at an exact value."""

    variable: str

    def __post_init__(self) -> None:
        if not isinstance(self.variable, str) or not self.variable.strip():
            raise ValueError("variable must be a non-empty string")

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not (
            isinstance(relation, Equation)
            and isinstance(relation.left, Symbol)
            and relation.left.name == self.variable
            and isinstance(relation.right, Rational)
        ):
            return False
        return _rational_satisfies_assumptions(
            state, self.variable, relation.right.value
        )
