"""Small dependency-free multilayer perceptron for experiments.

This implementation is intentionally narrow: fully connected layers, sigmoid
activations, mean-squared error, and online gradient descent. It is a learning
primitive, not a proof engine. A model trained with this module must never be
used to decide whether an algebraic transformation is valid.
"""

from __future__ import annotations

import math
import random
from collections.abc import Iterable, Sequence


def _finite_vector(values: Sequence[float], expected: int, name: str) -> list[float]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError(f"{name} must be a numeric sequence")
    if len(values) != expected:
        raise ValueError(f"{name} must contain exactly {expected} values")
    result: list[float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} values must be real numbers")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"{name} values must be finite")
        if not 0.0 <= number <= 1.0:
            raise ValueError(f"{name} values must be in the interval [0, 1]")
        result.append(number)
    return result


class MLP:
    """A fully connected sigmoid network trained with backpropagation.

    Args:
        layer_sizes: Number of neurons in each layer, including input/output.
            For example, (2, 4, 1) creates a 2-4-1 network.
        seed: Seed for deterministic weight initialization.

    All activations and targets are constrained to [0, 1]. The network uses
    mean-squared error and online gradient descent. It is intended for small
    experiments and education, not high-performance model training.
    """

    def __init__(self, layer_sizes: Sequence[int], *, seed: int = 0) -> None:
        if isinstance(layer_sizes, (str, bytes)) or not isinstance(layer_sizes, Sequence):
            raise TypeError("layer_sizes must be a sequence of integers")
        if len(layer_sizes) < 2:
            raise ValueError("layer_sizes must describe an input and output layer")
        sizes: list[int] = []
        for size in layer_sizes:
            if isinstance(size, bool) or not isinstance(size, int):
                raise TypeError("layer sizes must be integers")
            if size < 1:
                raise ValueError("layer sizes must be positive")
            sizes.append(size)
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an integer")

        self.layer_sizes = tuple(sizes)
        rng = random.Random(seed)
        # Each row stores one neuron's weights followed by its bias.
        self._weights = [
            [
                [rng.uniform(-1.0, 1.0) for _ in range(sizes[layer] + 1)]
                for _ in range(sizes[layer + 1])
            ]
            for layer in range(len(sizes) - 1)
        ]

    @staticmethod
    def _sigmoid(value: float) -> float:
        # Two branches avoid overflow for large-magnitude inputs.
        if value >= 0.0:
            exponential = math.exp(-value)
            return 1.0 / (1.0 + exponential)
        exponential = math.exp(value)
        return exponential / (1.0 + exponential)

    def _forward_activations(self, inputs: Sequence[float]) -> list[list[float]]:
        current = _finite_vector(inputs, self.layer_sizes[0], "inputs")
        activations = [current]
        for layer in self._weights:
            previous = activations[-1]
            current = [
                self._sigmoid(
                    sum(weight * value for weight, value in zip(neuron[:-1], previous))
                    + neuron[-1]
                )
                for neuron in layer
            ]
            activations.append(current)
        return activations

    def forward(self, inputs: Sequence[float]) -> tuple[tuple[float, ...], ...]:
        """Return activations for the input layer and every subsequent layer."""
        return tuple(tuple(layer) for layer in self._forward_activations(inputs))

    def predict(self, inputs: Sequence[float]) -> tuple[float, ...]:
        """Return the output-layer activations for one input vector."""
        return tuple(self._forward_activations(inputs)[-1])

    def train_step(
        self,
        inputs: Sequence[float],
        targets: Sequence[float],
        *,
        learning_rate: float = 0.5,
    ) -> float:
        """Apply one online backpropagation update and return pre-update MSE."""
        if isinstance(learning_rate, bool) or not isinstance(learning_rate, (int, float)):
            raise TypeError("learning_rate must be a real number")
        learning_rate = float(learning_rate)
        if not math.isfinite(learning_rate) or learning_rate <= 0.0:
            raise ValueError("learning_rate must be finite and positive")

        target_values = _finite_vector(targets, self.layer_sizes[-1], "targets")
        activations = self._forward_activations(inputs)
        outputs = activations[-1]
        loss = sum((target - output) ** 2 for target, output in zip(target_values, outputs)) / len(outputs)

        deltas: list[list[float] | None] = [None] * len(self._weights)
        deltas[-1] = [
            (2.0 * (target - output) / len(outputs)) * output * (1.0 - output)
            for target, output in zip(target_values, outputs)
        ]

        for layer_index in range(len(self._weights) - 2, -1, -1):
            next_layer = self._weights[layer_index + 1]
            next_deltas = deltas[layer_index + 1]
            assert next_deltas is not None
            deltas[layer_index] = [
                activation
                * (1.0 - activation)
                * sum(next_layer[next_neuron][neuron_index] * next_deltas[next_neuron]
                      for next_neuron in range(len(next_layer)))
                for neuron_index, activation in enumerate(activations[layer_index + 1])
            ]

        for layer_index, layer in enumerate(self._weights):
            previous = activations[layer_index]
            layer_deltas = deltas[layer_index]
            assert layer_deltas is not None
            for neuron_index, neuron in enumerate(layer):
                delta = layer_deltas[neuron_index]
                for weight_index, value in enumerate(previous):
                    neuron[weight_index] += learning_rate * delta * value
                neuron[-1] += learning_rate * delta

        return loss

    def fit(
        self,
        examples: Iterable[tuple[Sequence[float], Sequence[float]]],
        *,
        epochs: int = 1_000,
        learning_rate: float = 0.5,
        seed: int = 0,
    ) -> tuple[float, ...]:
        """Train over examples and return mean pre-update loss for each epoch.

        The input iterable is copied before shuffling, so caller-owned data is
        not reordered. Shuffling is deterministic for a fixed seed.
        """
        if isinstance(epochs, bool) or not isinstance(epochs, int):
            raise TypeError("epochs must be an integer")
        if epochs < 0:
            raise ValueError("epochs must be non-negative")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an integer")
        data = list(examples)
        if not data:
            raise ValueError("examples must not be empty")
        # Validate the complete dataset before mutating model parameters.
        validated: list[tuple[list[float], list[float]]] = []
        for index, example in enumerate(data):
            if not isinstance(example, (tuple, list)) or len(example) != 2:
                raise TypeError(f"example {index} must be an (inputs, targets) pair")
            validated.append((
                _finite_vector(example[0], self.layer_sizes[0], f"example {index} inputs"),
                _finite_vector(example[1], self.layer_sizes[-1], f"example {index} targets"),
            ))

        # Validate learning rate even when epochs is zero.
        if isinstance(learning_rate, bool) or not isinstance(learning_rate, (int, float)):
            raise TypeError("learning_rate must be a real number")
        learning_rate = float(learning_rate)
        if not math.isfinite(learning_rate) or learning_rate <= 0.0:
            raise ValueError("learning_rate must be finite and positive")

        rng = random.Random(seed)
        losses: list[float] = []
        for _ in range(epochs):
            rng.shuffle(validated)
            total_loss = 0.0
            for inputs, targets in validated:
                total_loss += self.train_step(inputs, targets, learning_rate=learning_rate)
            losses.append(total_loss / len(validated))
        return tuple(losses)
