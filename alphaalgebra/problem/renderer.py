"""Readable rendering for parsed algebra and verified transformation traces."""

from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Rational, Symbol
from alphaalgebra.core.proof_state import TransformationStep
from alphaalgebra.core.relations import (
    Equation,
    GreaterEqual,
    GreaterThan,
    LessEqual,
    LessThan,
    Relation,
)


def _render_expression(expression: Expr, parent_precedence: int = 0) -> str:
    if isinstance(expression, Rational):
        value = expression.value
        return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    if isinstance(expression, Symbol):
        return expression.name
    if isinstance(expression, Add):
        pieces = []
        for index, term in enumerate(expression.terms):
            sign = 1
            positive_term = term
            if isinstance(term, Rational) and term.value < 0:
                sign = -1
                positive_term = Rational(-term.value)
            elif (
                isinstance(term, Multiply)
                and term.factors
                and isinstance(term.factors[0], Rational)
                and term.factors[0].value < 0
            ):
                sign = -1
                coefficient = -term.factors[0].value
                factors = term.factors[1:]
                if coefficient != 1:
                    factors = (Rational(coefficient),) + factors
                if len(factors) == 1:
                    positive_term = factors[0]
                elif len(factors) > 1:
                    positive_term = Multiply(factors)
            rendered = _render_expression(positive_term, 10)
            if index == 0:
                pieces.append("-" + rendered if sign < 0 else rendered)
            else:
                pieces.append((" - " if sign < 0 else " + ") + rendered)
        result = "".join(pieces)
        return f"({result})" if parent_precedence > 10 else result
    if isinstance(expression, Multiply):
        result = "*".join(_render_expression(factor, 20) for factor in expression.factors)
        return f"({result})" if parent_precedence > 20 else result
    if isinstance(expression, Power):
        base = _render_expression(expression.base, 30)
        exponent = _render_expression(expression.exponent, 0)
        result = f"{base}^{exponent}"
        return f"({result})" if parent_precedence > 30 else result
    raise TypeError(f"unsupported expression node: {type(expression).__name__}")


def render_expression(expression: Expr) -> str:
    """Render an AST expression in parser-compatible polynomial syntax."""
    if not isinstance(expression, Expr):
        raise TypeError("expression must be an Expr")
    return _render_expression(expression)


def render_relation(relation: Relation) -> str:
    """Render an equation or order relation."""
    if isinstance(relation, Equation):
        operator = "="
    elif isinstance(relation, LessThan):
        operator = "<"
    elif isinstance(relation, LessEqual):
        operator = "<="
    elif isinstance(relation, GreaterThan):
        operator = ">"
    elif isinstance(relation, GreaterEqual):
        operator = ">="
    else:
        raise TypeError(f"unsupported relation type: {type(relation).__name__}")
    return (
        f"{render_expression(relation.left)} {operator} "
        f"{render_expression(relation.right)}"
    )


def render_state(state) -> str:
    """Render all relations in a proof state."""
    from alphaalgebra.core.proof_state import ProofState

    if not isinstance(state, ProofState):
        raise TypeError("state must be a ProofState")
    return ", ".join(render_relation(relation) for relation in state.relations)


def render_proof(steps: tuple[TransformationStep, ...]) -> str:
    """Render a replayable sequence of verified transformation records."""
    if not isinstance(steps, tuple):
        steps = tuple(steps)
    if not all(isinstance(step, TransformationStep) for step in steps):
        raise TypeError("proof must contain TransformationStep values")
    if not steps:
        return "No transformation steps."
    lines = [f"Initial: {render_state(steps[0].before)}"]
    for index, step in enumerate(steps, start=1):
        lines.append(
            f"{index}. {step.rule_id}: {render_state(step.after)} "
            f"[{step.semantics.value}]"
        )
    return "\n".join(lines)
