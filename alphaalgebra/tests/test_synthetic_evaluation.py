import unittest

from alphaalgebra.data import DEFAULT_FAMILIES, generate_synthetic_examples
from alphaalgebra.evaluation import (
    evaluate_synthetic_examples,
    split_examples_by_family,
)


class SyntheticSymbolicEvaluationTests(unittest.TestCase):
    def test_generation_is_deterministic_and_records_provenance(self):
        first = generate_synthetic_examples(12, seed=41)
        second = generate_synthetic_examples(12, seed=41)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 12)
        record = first[0].to_record()
        self.assertEqual(record["source_kind"], "synthetic")
        self.assertEqual(record["seed"], 41)
        self.assertIn("generator_version", record)
        self.assertEqual(set(example.family for example in first), set(DEFAULT_FAMILIES))
        integer_example = next(
            example for example in first
            if example.family == "linear_integer_domain"
        )
        self.assertEqual(
            integer_example.to_record()["assumptions"]["domains"],
            {"x": "integer"},
        )

    def test_generator_rejects_invalid_configuration(self):
        with self.assertRaises(ValueError):
            generate_synthetic_examples(0)
        with self.assertRaises(ValueError):
            generate_synthetic_examples(3, families=("not_a_family",))
        with self.assertRaises(ValueError):
            generate_synthetic_examples(3, families=("linear_one_sided", "linear_one_sided"))

    def test_family_split_has_no_cross_split_leakage(self):
        examples = generate_synthetic_examples(18, seed=7)
        split = split_examples_by_family(
            examples,
            train_families=("linear_one_sided", "linear_both_sides"),
            validation_families=("linear_integer_domain", "linear_natural_domain"),
            test_families=("quadratic_integer_roots", "quadratic_fractional_roots"),
        )
        family_sets = (
            {example.family for example in split.train},
            {example.family for example in split.validation},
            {example.family for example in split.test},
        )
        self.assertFalse(family_sets[0] & family_sets[1])
        self.assertFalse(family_sets[0] & family_sets[2])
        self.assertFalse(family_sets[1] & family_sets[2])
        self.assertEqual(sum(map(len, (split.train, split.validation, split.test))), 18)

    def test_family_split_rejects_overlap(self):
        examples = generate_synthetic_examples(2, seed=1, families=("linear_one_sided",))
        with self.assertRaises(ValueError):
            split_examples_by_family(
                examples,
                train_families=("linear_one_sided",),
                validation_families=("linear_one_sided",),
                test_families=(),
            )

    def test_symbolic_baseline_solves_and_rechecks_generated_proofs(self):
        examples = generate_synthetic_examples(24, seed=2026)
        report = evaluate_synthetic_examples(
            examples,
            max_depth=3,
            max_expanded_nodes=50,
        )
        self.assertEqual(report.summary.total, 24)
        self.assertEqual(report.summary.solved, 24)
        self.assertEqual(report.summary.valid_proofs, 24)
        self.assertEqual(report.summary.solve_rate, 1.0)
        self.assertEqual(report.summary.valid_proof_rate, 1.0)
        self.assertTrue(all(row.expected_rule_used for row in report.rows))
        self.assertEqual(len(report.summary.by_family), len(DEFAULT_FAMILIES))
        record = report.to_record()
        self.assertEqual(record["configuration"]["max_depth"], 3)
        self.assertEqual(record["seeds"], [2026])
        self.assertEqual(record["summary"]["valid_proofs"], 24)
        self.assertEqual(len(record["rows"]), 24)

    def test_evaluation_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            evaluate_synthetic_examples(())


if __name__ == "__main__":
    unittest.main()
