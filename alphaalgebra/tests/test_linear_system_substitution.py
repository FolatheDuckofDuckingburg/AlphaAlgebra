import unittest
from dataclasses import replace
from fractions import Fraction

from alphaalgebra.core.ast import Add, Multiply, Rational, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState, RelationSemantics
from alphaalgebra.core.relations import Equation
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.verification import verify_step


class LinearSystemSubstitutionTests(unittest.TestCase):
    def setUp(self):
        self.x, self.y = Symbol("x"), Symbol("y")
        self.registry = default_rule_registry()
        self.state = ProofState((
            Equation(Add((self.x, self.y)), Rational(5)),
            Equation(Add((self.x, Multiply((Rational(-1), self.y)))), Rational(1)),
        ))

    def test_substitutes_and_retains_the_equation_that_justifies_it(self):
        rule = self.registry.get("substitute_linear_variable")
        self.assertTrue(rule.is_applicable(self.state))
        step = rule.apply(self.state)
        self.assertTrue(verify_step(step, self.registry).valid)
        self.assertIs(step.semantics, RelationSemantics.EQUIVALENCE)
        self.assertEqual(step.after.relations[0], self.state.relations[0])
        residual = (
            polynomial_from_expr(step.after.relations[1].left)
            + polynomial_from_expr(step.after.relations[1].right) * Polynomial.constant(-1)
        )
        expected = polynomial_from_expr(
            Add((Multiply((Rational(-2), self.y)), Rational(4)))
        )
        self.assertEqual(residual, expected)

    def test_handles_non_unit_rational_coefficients_exactly(self):
        state = ProofState((
            Equation(Add((Multiply((Rational(Fraction(2, 3)), self.x)), self.y)), Rational(4)),
            Equation(Add((Multiply((Rational(Fraction(5, 7)), self.x)), self.y)), Rational(2)),
        ))
        step = self.registry.get("substitute_linear_variable").apply(state)
        self.assertTrue(verify_step(step, self.registry).valid)
        self.assertEqual(step.after.assumptions, state.assumptions)

    def test_checker_rejects_tampered_substitution(self):
        step = self.registry.get("substitute_linear_variable").apply(self.state)
        tampered = replace(step, after=ProofState((
            self.state.relations[0],
            Equation(self.y, Rational(999)),
        )))
        self.assertFalse(verify_step(tampered, self.registry).valid)

    def test_rejects_nonlinear_systems(self):
        nonlinear = ProofState((
            Equation(Multiply((self.x, self.y)), Rational(2)),
            self.state.relations[1],
        ))
        self.assertFalse(self.registry.get("substitute_linear_variable").is_applicable(nonlinear))

    def test_rejects_system_without_shared_variable(self):
        disjoint = ProofState((
            Equation(self.x, Rational(2)),
            Equation(self.y, Rational(3)),
        ))
        self.assertFalse(self.registry.get("substitute_linear_variable").is_applicable(disjoint))

    def test_rejects_wrong_relation_count(self):
        self.assertFalse(self.registry.get("substitute_linear_variable").is_applicable(
            ProofState((self.state.relations[0],))
        ))


if __name__ == "__main__":
    unittest.main()
