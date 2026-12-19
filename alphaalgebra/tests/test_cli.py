import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from alphaalgebra.__main__ import main


class AlphaAlgebraCliTests(unittest.TestCase):
    def run_cli(self, arguments):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = main(arguments)
        return status, stdout.getvalue(), stderr.getvalue()

    def test_parse_command(self):
        status, output, error = self.run_cli(["parse", "2x + 1 = 7"])
        self.assertEqual(status, 0)
        self.assertIn("2*x + 1 = 7", output)
        self.assertEqual(error, "")

    def test_solve_command_returns_verified_derivation(self):
        status, output, error = self.run_cli(["solve", "2x + 1 = 7"])
        self.assertEqual(status, 0)
        self.assertIn("solve_linear_equation", output)
        self.assertIn("x = 3", output)
        self.assertEqual(error, "")

    def test_factor_command_returns_verified_factorization(self):
        status, output, error = self.run_cli(["factor", "x^2 - 5x + 6 = 0"])
        self.assertEqual(status, 0)
        self.assertIn("factor_rational_quadratic", output)
        self.assertIn("x - 3", output)
        self.assertEqual(error, "")

    def test_system_step_elimination_is_verified(self):
        status, output, error = self.run_cli([
            "system-step", "x + y = 5; x - y = 1",
        ])
        self.assertEqual(status, 0)
        self.assertIn("eliminate_linear_variable", output)
        self.assertIn("-4 + 2*y = 0", output)
        self.assertIn("Verification: passed", output)
        self.assertEqual(error, "")

    def test_system_step_substitution_is_verified(self):
        status, output, error = self.run_cli([
            "system-step", "x + y = 5; x - y = 1", "--rule", "substitute",
        ])
        self.assertEqual(status, 0)
        self.assertIn("substitute_linear_variable", output)
        self.assertIn("Verification: passed", output)
        self.assertEqual(error, "")

    def test_system_step_rejects_nonlinear_input(self):
        status, output, error = self.run_cli([
            "system-step", "x*y = 5; x - y = 1",
        ])
        self.assertEqual(status, 2)
        self.assertIn("shared variable", error)

    def test_system_step_requires_exactly_two_equations(self):
        status, output, error = self.run_cli([
            "system-step", "x + y = 5",
        ])
        self.assertEqual(status, 2)
        self.assertIn("exactly two equations", error)

    def test_system_step_rejects_inequalities(self):
        status, output, error = self.run_cli([
            "system-step", "x + y < 5; x - y = 1",
        ])
        self.assertEqual(status, 2)
        self.assertIn("equations only", error)

    def test_system_classify_reports_unique_exact_solution(self):
        status, output, error = self.run_cli([
            "system-classify", "x + y = 5; x - y = 1",
        ])
        self.assertEqual(status, 0)
        self.assertIn("Classification: unique", output)
        self.assertIn("x = 3", output)
        self.assertIn("y = 2", output)
        self.assertEqual(error, "")

    def test_system_classify_reports_inconsistent_system(self):
        status, output, error = self.run_cli([
            "system-classify", "x + y = 2; 2*x + 2*y = 5",
        ])
        self.assertEqual(status, 0)
        self.assertIn("Classification: inconsistent", output)
        self.assertEqual(error, "")

    def test_system_classify_reports_dependent_system(self):
        status, output, error = self.run_cli([
            "system-classify", "x + y = 2; 2*x + 2*y = 4",
        ])
        self.assertEqual(status, 0)
        self.assertIn("Classification: infinitely_many", output)
        self.assertEqual(error, "")

    def test_system_solve_returns_verified_multistep_derivation(self):
        status, output, error = self.run_cli([
            "system-solve", "x + y = 5; x - y = 1",
        ])
        self.assertEqual(status, 0)
        self.assertIn("eliminate_linear_variable", output)
        self.assertIn("substitute_linear_variable", output)
        self.assertIn("x = 3", output)
        self.assertIn("y = 2", output)
        self.assertEqual(error, "")

    def test_benchmark_command_emits_reproducible_metadata(self):
        status, output, error = self.run_cli([
            "benchmark", "--count", "6", "--seed", "12",
        ])
        self.assertEqual(status, 0)
        record = json.loads(output)
        self.assertEqual(record["summary"]["total"], 6)
        self.assertEqual(record["seeds"], [12])
        self.assertEqual(error, "")

    def test_unsupported_symbolic_division_is_reported(self):
        status, output, error = self.run_cli(["solve", "x/(x + 1) = 0"])
        self.assertEqual(status, 2)
        self.assertIn("division is supported only", error)


if __name__ == "__main__":
    unittest.main()
