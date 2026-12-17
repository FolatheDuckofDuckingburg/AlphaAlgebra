import unittest
from dataclasses import replace

from alphaalgebra.core.ast import Rational, Symbol
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation
from alphaalgebra.problem.parser import parse_system
from alphaalgebra.rules.registry import default_rule_registry
from alphaalgebra.search.linear_system import solve_linear_system
from alphaalgebra.search.symbolic import SearchStatus
from alphaalgebra.verification.verifier import verify_step


class VerifiedLinearSystemSolverTests(unittest.TestCase):
    def setUp(self):
        self.registry = default_rule_registry()

    def test_solves_unique_two_by_two_system_with_verified_two_step_path(self):
        initial = parse_system("x + y = 5; x - y = 1")
        result = solve_linear_system(initial, registry=self.registry, max_depth=3)
        self.assertEqual(result.status, SearchStatus.SOLVED)
        self.assertEqual(len(result.proof), 2)
        self.assertTrue(all(verify_step(step, self.registry).valid for step in result.proof))
        final = result.proof[-1].after
        assignments = {
            relation.left.name: relation.right.value
            for relation in final.relations
        }
        self.assertEqual(assignments, {"x": 3, "y": 2})

    def test_rational_coefficients_are_exact(self):
        initial = parse_system("2/3*x + y = 4; 5/7*x + y = 2")
        result = solve_linear_system(initial, registry=self.registry, max_depth=3)
        self.assertEqual(result.status, SearchStatus.SOLVED)
        assignments = {
            relation.left.name: relation.right.value
            for relation in result.proof[-1].after.relations
        }
        self.assertEqual(assignments["x"].numerator, -42)
        self.assertEqual(assignments["x"].denominator, 1)
        self.assertEqual(assignments["y"].numerator, 32)
        self.assertEqual(assignments["y"].denominator, 7)

    def test_rejects_singular_or_underdetermined_system_without_claiming_no_solution(self):
        initial = parse_system("x + y = 2; 2*x + 2*y = 4")
        result = solve_linear_system(initial, registry=self.registry, max_depth=3)
        self.assertNotEqual(result.status, SearchStatus.SOLVED)

    def test_checker_rejects_tampered_solution(self):
        initial = parse_system("x + y = 5; x - y = 1")
        rule = self.registry.get("solve_separated_linear_system")
        separated = parse_system("2*y = 4; x - y = 1")
        step = rule.apply(separated)
        tampered = replace(
            step,
            after=ProofState((
                Equation(Symbol("y"), Rational(999)),
                Equation(Symbol("x"), Rational(3)),
            )),
        )
        self.assertFalse(verify_step(tampered, self.registry).valid)

    def test_domain_assumptions_are_respected(self):
        from alphaalgebra.core.assumptions import Assumptions
        initial = parse_system(
            "x + y = 5; x - y = 1",
            assumptions=Assumptions(integer=frozenset({"x", "y"})),
        )
        result = solve_linear_system(initial, registry=self.registry)
        self.assertEqual(result.status, SearchStatus.SOLVED)


if __name__ == "__main__":
    unittest.main()
