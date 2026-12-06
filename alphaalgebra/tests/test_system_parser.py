"""Tests for the explicit two-equation system parser."""

import unittest

from alphaalgebra.core.relations import Equation
from alphaalgebra.problem import parse_system


class ParseSystemTests(unittest.TestCase):
    def test_parses_exactly_two_equations(self):
        state = parse_system("x + y = 5; x - y = 1")
        self.assertEqual(len(state.relations), 2)
        self.assertTrue(all(isinstance(item, Equation) for item in state.relations))

    def test_accepts_exact_rational_coefficients(self):
        state = parse_system("2/3x + y = 4; 5/7x + y = 2")
        self.assertEqual(len(state.relations), 2)

    def test_rejects_one_or_three_equations(self):
        for source in ("x = 1", "x = 1; y = 2; z = 3"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_system(source)

    def test_rejects_empty_equations(self):
        for source in (";x = 1", "x = 1;", "x = 1;;y = 2"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_system(source)

    def test_rejects_inequalities(self):
        with self.assertRaisesRegex(ValueError, "equations only"):
            parse_system("x < 1; y = 2")

    def test_rejects_invalid_relation_syntax(self):
        with self.assertRaises(ValueError):
            parse_system("x + = 1; y = 2")


if __name__ == "__main__":
    unittest.main()
