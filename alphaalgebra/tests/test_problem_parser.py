import unittest
from fractions import Fraction

from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.domains import Domain
from alphaalgebra.core.polynomial import polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation, LessEqual, LessThan
from alphaalgebra.problem import (
    parse_expression,
    parse_problem,
    parse_relation,
    render_expression,
    render_proof,
    render_relation,
)
from alphaalgebra.core.ast import Rational, Symbol
from alphaalgebra.core.transformations import apply_linear_equation_solution


class PolynomialProblemParserTests(unittest.TestCase):
    def test_parses_implicit_multiplication_and_precedence(self):
        expression = parse_expression("2x + 3(x - 1)")
        self.assertEqual(
            polynomial_from_expr(expression).terms,
            (
                ((), Fraction(-3)),
                ((("x", 1),), Fraction(5)),
            ),
        )

    def test_parses_exact_decimal_and_fraction_literals(self):
        expression = parse_expression("0.5x + 1/3")
        self.assertEqual(
            polynomial_from_expr(expression).terms,
            (
                ((), Fraction(1, 3)),
                ((("x", 1),), Fraction(1, 2)),
            ),
        )

    def test_parses_integer_powers_and_parentheses(self):
        expression = parse_expression("(x + 1)^2")
        self.assertEqual(
            polynomial_from_expr(expression).terms,
            (
                ((), Fraction(1)),
                ((("x", 1),), Fraction(2)),
                ((("x", 2),), Fraction(1)),
            ),
        )

    def test_rejects_symbolic_division_and_negative_powers(self):
        with self.assertRaises(ValueError):
            parse_expression("x/(y + 1)")
        with self.assertRaises(ValueError):
            parse_expression("x^-1")
        with self.assertRaises(ZeroDivisionError):
            parse_expression("x/0")

    def test_rejects_invalid_tokens_and_trailing_relations(self):
        with self.assertRaises(ValueError):
            parse_expression("x + @")
        with self.assertRaises(ValueError):
            parse_relation("x = 1 = 2")
        with self.assertRaises(ValueError):
            parse_relation("x != 0")

    def test_parses_equations_and_order_relations(self):
        self.assertIsInstance(parse_relation("x = 1"), Equation)
        self.assertIsInstance(parse_relation("x <= 1"), LessEqual)
        self.assertIsInstance(parse_relation("x < 1"), LessThan)

    def test_parse_problem_preserves_assumptions(self):
        assumptions = Assumptions(domains={"x": Domain.INTEGER})
        state = parse_problem("2x + 1 = 7", assumptions)
        self.assertEqual(state.assumptions, assumptions)
        self.assertIsInstance(state.relations[0], Equation)

    def test_expression_and_relation_rendering_round_trip(self):
        expression = parse_expression("x^2 - 2x + 1/2")
        reparsed = parse_expression(render_expression(expression))
        self.assertEqual(
            polynomial_from_expr(expression),
            polynomial_from_expr(reparsed),
        )
        relation = parse_relation("(x + 1)^2 >= 0")
        self.assertEqual(
            polynomial_from_expr(relation.left),
            polynomial_from_expr(parse_relation(render_relation(relation)).left),
        )

    def test_proof_trace_renderer_shows_verified_rule_steps(self):
        x = Symbol("x")
        state = ProofState((Equation(
            parse_expression("2x - 6"),
            Rational(0),
        ),))
        step = apply_linear_equation_solution(state)
        rendered = render_proof((step,))
        self.assertIn("Initial:", rendered)
        self.assertIn("solve_linear_equation", rendered)
        self.assertIn("x = 3", rendered)


if __name__ == "__main__":
    unittest.main()
