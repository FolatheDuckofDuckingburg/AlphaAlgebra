import unittest

from alphaalgebra.core.ast import Add, Multiply, Power, Rational, Symbol
from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.domains import Domain
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation
from alphaalgebra.problem import EquationSolutionGoal, PolynomialIdentityGoal, QuadraticFactorizationGoal, SolvedVariableGoal
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.search import SearchStatus, bounded_symbolic_search


class EquationSolutionGoalTests(unittest.TestCase):
    def test_exact_goal_and_search_integration(self):
        x = Symbol("x")
        state = ProofState((Equation(Add((Multiply((Rational(2), x)), Rational(-6))), Rational(0)),))
        result = bounded_symbolic_search(
            state, EquationSolutionGoal("x", Rational(3)),
            default_rule_registry(), max_depth=2, max_expanded_nodes=20,
        )
        self.assertEqual(result.status, SearchStatus.SOLVED)
        self.assertEqual(result.proof[-1].rule_id, "solve_linear_equation")

    def test_wrong_value_variable_and_state_are_rejected(self):
        x = Symbol("x")
        state = ProofState((Equation(x, Rational(3)),))
        self.assertTrue(EquationSolutionGoal("x", Rational(3)).is_satisfied(state))
        self.assertFalse(EquationSolutionGoal("y", Rational(3)).is_satisfied(state))
        self.assertFalse(EquationSolutionGoal("x", Rational(4)).is_satisfied(state))
        self.assertFalse(EquationSolutionGoal("x", Rational(3)).is_satisfied(object()))

    def test_equation_solution_goal_respects_state_assumptions(self):
        x = Symbol("x")
        natural_zero = ProofState(
            (Equation(x, Rational(0)),),
            Assumptions(domains={"x": Domain.NATURAL}),
        )
        positive_zero = ProofState(
            (Equation(x, Rational(0)),),
            Assumptions(positive=frozenset({"x"})),
        )
        self.assertTrue(EquationSolutionGoal("x", Rational(0)).is_satisfied(natural_zero))
        self.assertFalse(EquationSolutionGoal("x", Rational(0)).is_satisfied(positive_zero))

    def test_polynomial_identity_goal_checks_exact_identity(self):
        x = Symbol("x")
        lhs = Power(Add((x, Rational(1))), Rational(2))
        rhs = Add((
            Power(x, Rational(2)),
            Multiply((Rational(2), x)),
            Rational(1),
        ))
        identity_state = ProofState((Equation(lhs, rhs),))
        false_state = ProofState((Equation(Power(x, Rational(2)), x),))
        self.assertTrue(PolynomialIdentityGoal().is_satisfied(identity_state))
        self.assertFalse(PolynomialIdentityGoal().is_satisfied(false_state))
        self.assertFalse(PolynomialIdentityGoal().is_satisfied(object()))

    def test_quadratic_factorization_goal_search_integration(self):
        x = Symbol("x")
        state = ProofState((
            Equation(
                Add((
                    Power(x, Rational(2)),
                    Multiply((Rational(-5), x)),
                    Rational(6),
                )),
                Rational(0),
            ),
        ))
        result = bounded_symbolic_search(
            state,
            QuadraticFactorizationGoal("x"),
            default_rule_registry(),
            max_depth=1,
            max_expanded_nodes=10,
        )
        self.assertEqual(result.status, SearchStatus.SOLVED)
        self.assertEqual(result.proof[0].rule_id, "factor_rational_quadratic")

    def test_quadratic_factorization_goal_rejects_unfactored_quadratic_product(self):
        x = Symbol("x")
        disguised = ProofState((
            Equation(
                Multiply((Rational(2), Power(x, Rational(2)))),
                Rational(0),
            ),
        ))
        self.assertFalse(QuadraticFactorizationGoal("x").is_satisfied(disguised))

    def test_solved_variable_goal_recognizes_isolated_exact_solution(self):
        x = Symbol("x")
        state = ProofState((Equation(x, Rational(3)),))
        self.assertTrue(SolvedVariableGoal("x").is_satisfied(state))
        self.assertFalse(SolvedVariableGoal("y").is_satisfied(state))
        self.assertFalse(SolvedVariableGoal("x").is_satisfied(
            ProofState((Equation(x, x),))
        ))

    def test_goal_validates_fields(self):
        with self.assertRaises(ValueError):
            EquationSolutionGoal(" ", Rational(1))
        with self.assertRaises(TypeError):
            EquationSolutionGoal("x", Symbol("y"))


if __name__ == "__main__":
    unittest.main()
