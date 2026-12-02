import unittest

from alphaalgebra.learning import MLP


class TestMLP(unittest.TestCase):
    def test_forward_shapes(self):
        model = MLP((2, 3, 1), seed=4)
        activations = model.forward((0.25, 0.75))
        self.assertEqual(tuple(map(len, activations)), (2, 3, 1))
        self.assertTrue(all(0.0 < value < 1.0 for layer in activations for value in layer))

    def test_seeded_initialization_is_reproducible(self):
        first = MLP((2, 3, 1), seed=19)
        second = MLP((2, 3, 1), seed=19)
        self.assertEqual(first.predict((0.2, 0.8)), second.predict((0.2, 0.8)))

    def test_training_reduces_loss(self):
        examples = [
            ((0.0, 0.0), (0.0,)),
            ((0.0, 1.0), (1.0,)),
            ((1.0, 0.0), (1.0,)),
            ((1.0, 1.0), (0.0,)),
        ]
        model = MLP((2, 4, 1), seed=7)
        initial_loss = sum(
            (target[0] - model.predict(inputs)[0]) ** 2
            for inputs, target in examples
        ) / len(examples)
        losses = model.fit(examples, epochs=5_000, learning_rate=0.5, seed=7)
        final_loss = sum(
            (target[0] - model.predict(inputs)[0]) ** 2
            for inputs, target in examples
        ) / len(examples)
        self.assertEqual(len(losses), 5_000)
        self.assertLess(final_loss, initial_loss * 0.1)
        predictions = [model.predict(inputs)[0] for inputs, _ in examples]
        self.assertLess(predictions[0], 0.1)
        self.assertGreater(predictions[1], 0.9)
        self.assertGreater(predictions[2], 0.9)
        self.assertLess(predictions[3], 0.1)

    def test_forward_rejects_wrong_input_width(self):
        with self.assertRaises(ValueError):
            MLP((2, 1)).predict((0.5,))

    def test_fit_rejects_non_finite_values_before_training(self):
        model = MLP((1, 1), seed=2)
        before = model.predict((0.5,))
        with self.assertRaises(ValueError):
            model.fit([((float("nan"),), (1.0,))], epochs=1)
        self.assertEqual(model.predict((0.5,)), before)

    def test_invalid_architecture_is_rejected(self):
        with self.assertRaises(ValueError):
            MLP((2,))
        with self.assertRaises(ValueError):
            MLP((2, 0))


if __name__ == "__main__":
    unittest.main()
