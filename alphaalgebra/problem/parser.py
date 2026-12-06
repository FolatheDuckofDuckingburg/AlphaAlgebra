"""A deliberately small parser for exact polynomial algebra input.

Supported syntax: rational/decimal constants, identifiers, +, -, *, / by a
nonzero rational constant, non-negative integer powers, parentheses, and one
equation or order relation. Implicit multiplication such as 2x is supported.
This is not a parser for arbitrary rational expressions or Olympiad prose.
"""

import re
from fractions import Fraction

from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Rational, Symbol
from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import (
    Equation,
    GreaterEqual,
    GreaterThan,
    LessEqual,
    LessThan,
    Relation,
)


_TOKEN = re.compile(
    r"\s*(?:(?P<number>\d+(?:\.\d+)?)|"
    r"(?P<identifier>[A-Za-z_][A-Za-z0-9_]*)|"
    r"(?P<operator><=|>=|==|!=|[()+\-*/^=<>]))"
)


def _tokenize(source: str) -> list[str]:
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source must be a non-empty string")
    tokens = []
    position = 0
    while position < len(source):
        match = _TOKEN.match(source, position)
        if match is None:
            if source[position:].strip() == "":
                break
            raise ValueError(f"unsupported token at position {position}")
        tokens.append(match.group("number") or match.group("identifier") or match.group("operator"))
        position = match.end()
    return tokens


class _ExpressionParser:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.position = 0

    def peek(self) -> str | None:
        if self.position >= len(self.tokens):
            return None
        return self.tokens[self.position]

    def take(self) -> str:
        token = self.peek()
        if token is None:
            raise ValueError("unexpected end of expression")
        self.position += 1
        return token

    @staticmethod
    def _starts_atom(token: str | None) -> bool:
        return token is not None and (
            token == "("
            or token[0].isdigit()
            or token[0].isalpha()
            or token[0] == "_"
        )

    @staticmethod
    def _negate(expression: Expr) -> Expr:
        if isinstance(expression, Rational):
            return Rational(-expression.value)
        return Multiply((Rational(-1), expression))

    def parse_expression(self, minimum_binding_power: int = 0) -> Expr:
        token = self.take()
        if token == "+":
            left = self.parse_expression(25)
        elif token == "-":
            left = self._negate(self.parse_expression(25))
        elif token == "(":
            left = self.parse_expression()
            if self.take() != ")":
                raise ValueError("expected closing parenthesis")
        elif token[0].isdigit():
            left = Rational(Fraction(token))
        elif token[0].isalpha() or token[0] == "_":
            left = Symbol(token)
        else:
            raise ValueError(f"unexpected token in expression: {token}")

        while True:
            token = self.peek()
            implicit_multiplication = self._starts_atom(token) and token != ")"
            if implicit_multiplication:
                operator = "*"
                left_power, right_power = 20, 21
            elif token in ("+", "-"):
                operator = token
                left_power, right_power = 10, 11
            elif token in ("*", "/"):
                operator = token
                left_power, right_power = 20, 21
            elif token == "^":
                operator = token
                left_power, right_power = 30, 30
            else:
                break

            if left_power < minimum_binding_power:
                break
            if not implicit_multiplication:
                self.take()
            right = self.parse_expression(right_power)

            if operator == "+":
                left = Add((left, right))
            elif operator == "-":
                left = Add((left, self._negate(right)))
            elif operator == "*":
                left = Multiply((left, right))
            elif operator == "/":
                if not isinstance(right, Rational):
                    raise ValueError("division is supported only by a rational constant")
                if right.value == 0:
                    raise ZeroDivisionError("division by zero")
                left = Multiply((left, Rational(1 / right.value)))
            else:
                if not isinstance(right, Rational):
                    raise ValueError("polynomial exponents must be rational integers")
                if right.value.denominator != 1 or right.value < 0:
                    raise ValueError("polynomial exponents must be non-negative integers")
                left = Power(left, right)

        return left

    def parse_complete_expression(self) -> Expr:
        expression = self.parse_expression()
        if self.peek() is not None:
            raise ValueError(f"unexpected trailing token: {self.peek()}")
        return expression


def parse_expression(source: str) -> Expr:
    """Parse one exact polynomial expression into the immutable AST."""
    return _ExpressionParser(_tokenize(source)).parse_complete_expression()


def parse_relation(source: str) -> Relation:
    """Parse one equation or order relation between polynomial expressions."""
    parser = _ExpressionParser(_tokenize(source))
    left = parser.parse_expression()
    operator = parser.take()
    right = parser.parse_expression()
    if parser.peek() is not None:
        raise ValueError(f"unexpected trailing token: {parser.peek()}")

    relations = {
        "=": Equation,
        "==": Equation,
        "<": LessThan,
        "<=": LessEqual,
        ">": GreaterThan,
        ">=": GreaterEqual,
    }
    relation_type = relations.get(operator)
    if relation_type is None:
        raise ValueError(f"unsupported relation operator: {operator}")
    return relation_type(left, right)


def parse_problem(
    source: str,
    assumptions: Assumptions | None = None,
) -> ProofState:
    """Parse a single polynomial relation into a proof state."""
    if assumptions is None:
        assumptions = Assumptions()
    if not isinstance(assumptions, Assumptions):
        raise TypeError("assumptions must be an Assumptions value")
    return ProofState((parse_relation(source),), assumptions)


def parse_system(
    source: str,
    assumptions: Assumptions | None = None,
) -> ProofState:
    """Parse exactly two polynomial equations separated by one semicolon."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError("system must be a non-empty string")
    parts = source.split(";")
    if len(parts) != 2 or any(not part.strip() for part in parts):
        raise ValueError("system must contain exactly two equations separated by ';'")
    if assumptions is None:
        assumptions = Assumptions()
    if not isinstance(assumptions, Assumptions):
        raise TypeError("assumptions must be an Assumptions value")
    relations = tuple(parse_relation(part.strip()) for part in parts)
    if not all(isinstance(relation, Equation) for relation in relations):
        raise ValueError("system-step supports equations only, not inequalities")
    return ProofState(relations, assumptions)
