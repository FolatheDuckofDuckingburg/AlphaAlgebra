"""Independent mathematical checks for the initial registered algebra rules.

These checkers intentionally do not call the transformation producers or their
solver/factorization helpers. They validate the mathematical relationship
between the source and proposed output using exact polynomial arithmetic.
"""

from fractions import Fraction

from alphaalgebra.core.ast import Multiply, Rational, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import (
    ProofState,
    RelationSemantics,
    TransformationStep,
)
from alphaalgebra.core.relations import Equation


POLYNOMIAL_EQUATION_TO_ZERO = "polynomial_equation_to_zero"
FACTOR_RATIONAL_QUADRATIC = "factor_rational_quadratic"
SOLVE_LINEAR_EQUATION = "solve_linear_equation"


def _has_expected_header(step: TransformationStep, rule_id: str) -> bool:
    return (
        isinstance(step, TransformationStep)
        and step.rule_id == rule_id
        and step.semantics is RelationSemantics.EQUIVALENCE
        and step.side_conditions == ()
        and isinstance(step.before, ProofState)
        and isinstance(step.after, ProofState)
        and step.before.assumptions == step.after.assumptions
        and len(step.before.relations) == 1
        and len(step.after.relations) == 1
        and isinstance(step.before.relations[0], Equation)
        and isinstance(step.after.relations[0], Equation)
    )


def _difference(left: Polynomial, right: Polynomial) -> Polynomial:
    """Compute left - right without using the producer's difference helper."""
    negated = tuple((monomial, -coefficient) for monomial, coefficient in right.terms)
    return Polynomial(left.terms + negated)


def verify_polynomial_equation_to_zero(step: TransformationStep) -> bool:
    """Check that the output is exactly the source equation's zero residual."""
    if not _has_expected_header(step, POLYNOMIAL_EQUATION_TO_ZERO):
        return False
    source = step.before.relations[0]
    target = step.after.relations[0]
    if target.right != Rational(0):
        return False
    try:
        source_residual = _difference(
            polynomial_from_expr(source.left),
            polynomial_from_expr(source.right),
        )
        target_residual = polynomial_from_expr(target.left)
    except (TypeError, ValueError, AttributeError):
        return False
    return target_residual == source_residual


def _univariate_quadratic(polynomial: Polynomial) -> tuple[str, Fraction, Fraction, Fraction] | None:
    """Extract a genuine degree-two univariate polynomial over Q."""
    coefficients = {0: Fraction(0), 1: Fraction(0), 2: Fraction(0)}
    variable = None
    for monomial, coefficient in polynomial.terms:
        if not monomial:
            coefficients[0] += coefficient
            continue
        if len(monomial) != 1:
            return None
        name, exponent = monomial[0]
        if exponent not in coefficients or exponent == 0:
            return None
        if variable is None:
            variable = name
        elif variable != name:
            return None
        coefficients[exponent] += coefficient
    if variable is None or coefficients[2] == 0:
        return None
    return variable, coefficients[2], coefficients[1], coefficients[0]


def verify_rational_quadratic_factorization(step: TransformationStep) -> bool:
    """Verify a proposed factorization by expanding it and comparing polynomials."""
    if not _has_expected_header(step, FACTOR_RATIONAL_QUADRATIC):
        return False
    source = step.before.relations[0]
    target = step.after.relations[0]
    if target.right != Rational(0) or not isinstance(target.left, Multiply):
        return False
    try:
        original = _difference(
            polynomial_from_expr(source.left),
            polynomial_from_expr(source.right),
        )
        if _univariate_quadratic(original) is None:
            return False
        expanded_proposal = polynomial_from_expr(target.left)
    except (TypeError, ValueError, AttributeError):
        return False
    return expanded_proposal == original


def verify_linear_equation_solution(step: TransformationStep) -> bool:
    """Prove the proposed exact rational value is the unique root of a linear residual."""
    if not _has_expected_header(step, SOLVE_LINEAR_EQUATION):
        return False
    source = step.before.relations[0]
    target = step.after.relations[0]
    if not isinstance(target.left, Symbol) or not isinstance(target.right, Rational):
        return False
    try:
        residual = _difference(
            polynomial_from_expr(source.left),
            polynomial_from_expr(source.right),
        )
    except (TypeError, ValueError, AttributeError):
        return False

    coefficient = Fraction(0)
    constant = Fraction(0)
    variable_name = None
    for monomial, value in residual.terms:
        if not monomial:
            constant += value
            continue
        if len(monomial) != 1 or monomial[0][1] != 1:
            return False
        name = monomial[0][0]
        if variable_name is None:
            variable_name = name
        elif variable_name != name:
            return False
        coefficient += value

    if variable_name is None or coefficient == 0:
        return False
    if target.left.name != variable_name:
        return False
    value = target.right.value
    assumptions = step.before.assumptions
    domain = assumptions.domain_of(variable_name)
    if assumptions.is_integer(variable_name) and value.denominator != 1:
        return False
    if domain is not None and domain.value == "natural" and value < 0:
        return False
    if assumptions.is_nonzero(variable_name) and value == 0:
        return False
    if assumptions.is_positive(variable_name) and value <= 0:
        return False
    # Exact substitution proves the proposed value is a root. A nonzero
    # coefficient establishes that this degree-one polynomial has one root
    # over Q; declared integer/natural restrictions are checked above.
    return constant + coefficient * value == 0


ELIMINATE_LINEAR_VARIABLE = "eliminate_linear_variable"


def _linear_system_coefficients(polynomial: Polynomial) -> dict[str, Fraction] | None:
    """Extract coefficients only when every nonconstant monomial is linear."""
    coefficients: dict[str, Fraction] = {}
    for monomial, value in polynomial.terms:
        if not monomial:
            continue
        if len(monomial) != 1 or monomial[0][1] != 1:
            return None
        name = monomial[0][0]
        coefficients[name] = coefficients.get(name, Fraction(0)) + value
    return coefficients


def verify_linear_variable_elimination(step: TransformationStep) -> bool:
    """Verify an invertible elementary row operation on a two-equation system."""
    if not isinstance(step, TransformationStep):
        return False
    if (
        step.rule_id != ELIMINATE_LINEAR_VARIABLE
        or step.semantics is not RelationSemantics.EQUIVALENCE
        or step.side_conditions != ()
        or not isinstance(step.before, ProofState)
        or not isinstance(step.after, ProofState)
        or step.before.assumptions != step.after.assumptions
        or len(step.before.relations) != 2
        or len(step.after.relations) != 2
        or not all(isinstance(item, Equation) for item in step.before.relations)
        or not all(isinstance(item, Equation) for item in step.after.relations)
        or step.after.relations[1] != step.before.relations[1]
    ):
        return False

    first, second = step.before.relations
    proposed = step.after.relations[0]
    if proposed.right != Rational(0):
        return False
    try:
        p1 = _difference(polynomial_from_expr(first.left), polynomial_from_expr(first.right))
        p2 = _difference(polynomial_from_expr(second.left), polynomial_from_expr(second.right))
        c1 = _linear_system_coefficients(p1)
        c2 = _linear_system_coefficients(p2)
        if c1 is None or c2 is None:
            return False
        shared = sorted(name for name in c1.keys() & c2.keys() if c1[name] and c2[name])
        if not shared:
            return False
        variable = shared[0]
        expected = (
            p1 * Polynomial.constant(c2[variable])
            + p2 * Polynomial.constant(-c1[variable])
        )
        actual = polynomial_from_expr(proposed.left)
    except (TypeError, ValueError, AttributeError, ZeroDivisionError):
        return False
    return actual == expected



SUBSTITUTE_LINEAR_VARIABLE = "substitute_linear_variable"


def verify_linear_variable_substitution(step: TransformationStep) -> bool:
    """Verify substitution by an exact invertible row operation over Q."""
    if not isinstance(step, TransformationStep):
        return False
    if (
        step.rule_id != SUBSTITUTE_LINEAR_VARIABLE
        or step.semantics is not RelationSemantics.EQUIVALENCE
        or step.side_conditions != ()
        or not isinstance(step.before, ProofState)
        or not isinstance(step.after, ProofState)
        or step.before.assumptions != step.after.assumptions
        or len(step.before.relations) != 2
        or len(step.after.relations) != 2
        or not all(isinstance(item, Equation) for item in step.before.relations)
        or not all(isinstance(item, Equation) for item in step.after.relations)
        or step.after.relations[0] != step.before.relations[0]
    ):
        return False

    first, second = step.before.relations
    proposed = step.after.relations[1]
    if proposed.right != Rational(0):
        return False
    try:
        p1 = _difference(polynomial_from_expr(first.left), polynomial_from_expr(first.right))
        p2 = _difference(polynomial_from_expr(second.left), polynomial_from_expr(second.right))
        c1 = _linear_system_coefficients(p1)
        c2 = _linear_system_coefficients(p2)
        if c1 is None or c2 is None:
            return False
        shared = sorted(name for name in c1.keys() & c2.keys() if c1[name] and c2[name])
        if not shared:
            return False
        variable = shared[0]
        # If E1 is a*x + r = 0 and E2 is b*x + s = 0,
        # substitution gives s - (b/a)r = p2 - (b/a)p1.
        expected = p2 + p1 * Polynomial.constant(-c2[variable] / c1[variable])
        actual = polynomial_from_expr(proposed.left)
    except (TypeError, ValueError, AttributeError, ZeroDivisionError):
        return False
    return actual == expected


SOLVE_SEPARATED_LINEAR_SYSTEM = "solve_separated_linear_system"


def _single_variable_root(relation: Equation) -> tuple[str, Fraction] | None:
    """Independently extract the unique rational root of an affine equation."""
    try:
        residual = _difference(
            polynomial_from_expr(relation.left),
            polynomial_from_expr(relation.right),
        )
    except (TypeError, ValueError, AttributeError):
        return None
    coefficients: dict[str, Fraction] = {}
    constant = Fraction(0)
    for monomial, coefficient in residual.terms:
        if not monomial:
            constant += coefficient
        elif len(monomial) == 1 and monomial[0][1] == 1:
            name = monomial[0][0]
            coefficients[name] = coefficients.get(name, Fraction(0)) + coefficient
        else:
            return None
    coefficients = {name: value for name, value in coefficients.items() if value}
    if len(coefficients) != 1:
        return None
    name, coefficient = next(iter(coefficients.items()))
    return name, -constant / coefficient


def _root_respects_assumptions(state: ProofState, variable: str, value: Fraction) -> bool:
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


def verify_separated_linear_system_solution(step: TransformationStep) -> bool:
    """Verify both output assignments against their respective source equations."""
    if not isinstance(step, TransformationStep):
        return False
    if (
        step.rule_id != SOLVE_SEPARATED_LINEAR_SYSTEM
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
    roots = tuple(_single_variable_root(item) for item in step.before.relations)
    if any(root is None for root in roots) or roots[0][0] == roots[1][0]:
        return False
    for output, (name, value) in zip(step.after.relations, roots):
        if not isinstance(output.left, Symbol) or output.left.name != name:
            return False
        if not isinstance(output.right, Rational) or output.right.value != value:
            return False
        if not _root_respects_assumptions(step.before, name, value):
            return False
    return True
