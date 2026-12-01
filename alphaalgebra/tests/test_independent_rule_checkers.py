import unittest
from dataclasses import replace

from alphaalgebra.core.ast import Add, Multiply, Power, Rational, Symbol
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.verification import verify_step


class IndependentRuleCheckerTests(unittest.TestCase):
    def setUp(self):
        self.x = Symbol("x")
        self.registry = default_rule_registry()

    def test_registered_checkers_live_outside_transformation_producers(self):
        for rule_id in self.registry.rule_ids:
            with self.subTest(rule_id=rule_id):
                checker = self.registry.checker_for(rule_id)
                self.assertEqual(
                    checker.__module__,
                    "alphaalgebra.verification.rule_checkers",
                )

    def test_all_initial_rules_are_checked_and_tampering_is_rejected(self):
        linear = ProofState((
            Equation(Add((Multiply((Rational(2), self.x)), Rational(-6))), Rational(0)),
        ))
        quadratic = ProofState((
            Equation(
                Add((
                    Power(self.x, Rational(2)),
                    Multiply((Rational(-5), self.x)),
                    Rational(6),
                )),
                Rational(0),
            ),
        ))
        normalization = ProofState((
            Equation(Add((Multiply((Rational(3), self.x)), Rational(2))), Rational(7)),
        ))

        proposals = (
            ("solve_linear_equation", linear, Equation(self.x, Rational(3))),
            (
                "factor_rational_quadratic",
                quadratic,
                Equation(
                    Multiply((
                        Add((self.x, Rational(-3))),
                        Add((self.x, Rational(-2))),
                    )),
                    Rational(0),
                ),
            ),
            (
                "polynomial_equation_to_zero",
                normalization,
                Equation(Add((Multiply((Rational(3), self.x)), Rational(-5))), Rational(0)),
            ),
        )

        for rule_id, state, expected_relation in proposals:
            with self.subTest(rule_id=rule_id):
                rule = self.registry.get(rule_id)
                step = rule.apply(state)
                if rule_id != "polynomial_equation_to_zero":
                    self.assertEqual(step.after.relations, (expected_relation,))
                self.assertTrue(verify_step(step, self.registry).valid)

                if rule_id == "factor_rational_quadratic":
                    wrong_relation = Equation(Multiply((self.x, self.x)), Rational(0))
                elif rule_id == "solve_linear_equation":
                    wrong_relation = Equation(self.x, Rational(99))
                else:
                    wrong_relation = Equation(self.x, Rational(0))
                tampered = replace(
                    step,
                    after=ProofState((wrong_relation,), state.assumptions),
                )
                self.assertFalse(verify_step(tampered, self.registry).valid)


if __name__ == "__main__":
    unittest.main()
