import unittest
from fractions import Fraction

from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.problem.parser import parse_system
from alphaalgebra.search.linear_system_classification import (
    LinearSystemKind,
    classify_linear_system,
)


class LinearSystemClassificationTests(unittest.TestCase):
    def test_unique_solution_uses_exact_rational_arithmetic(self):
        result = classify_linear_system(parse_system("x + y = 5; x - y = 1"))
        self.assertEqual(result.kind, LinearSystemKind.UNIQUE)
        self.assertEqual(result.assignments, {"x": Fraction(3), "y": Fraction(2)})

    def test_unique_solution_can_be_fractional(self):
        result = classify_linear_system(parse_system("2*x + y = 1; x - y = 0"))
        self.assertEqual(result.kind, LinearSystemKind.UNIQUE)
        self.assertEqual(result.assignments, {"x": Fraction(1, 3), "y": Fraction(1, 3)})

    def test_inconsistent_parallel_equations(self):
        result = classify_linear_system(parse_system("x + y = 2; 2*x + 2*y = 5"))
        self.assertEqual(result.kind, LinearSystemKind.INCONSISTENT)
        self.assertIsNone(result.assignments)

    def test_dependent_equations_have_infinitely_many_solutions(self):
        result = classify_linear_system(parse_system("x + y = 2; 2*x + 2*y = 4"))
        self.assertEqual(result.kind, LinearSystemKind.INFINITE)

    def test_two_zero_equations_have_infinitely_many_solutions(self):
        result = classify_linear_system(parse_system("x - x = 0; y - y = 0"))
        self.assertEqual(result.kind, LinearSystemKind.INFINITE)

    def test_nonzero_constant_equation_is_inconsistent(self):
        result = classify_linear_system(parse_system("x - x = 1; y - y = 0"))
        self.assertEqual(result.kind, LinearSystemKind.INCONSISTENT)

    def test_rejects_non_default_assumptions(self):
        state = parse_system(
            "x + y = 5; x - y = 1",
            assumptions=Assumptions(integer=frozenset({"x", "y"})),
        )
        with self.assertRaisesRegex(ValueError, "unrestricted rational domain"):
            classify_linear_system(state)

    def test_rejects_system_without_two_variables(self):
        for source in ("x = 1; x = 2", "x = 1; y = 2"):
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    classify_linear_system(parse_system(source))


if __name__ == "__main__":
    unittest.main()
