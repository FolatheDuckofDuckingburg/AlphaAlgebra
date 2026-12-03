# Experimental neural core

## Purpose

The first neural component is a small, dependency-free multilayer perceptron
(MLP) implemented in alphaalgebra.learning. It exists to establish a
transparent, testable neural-computation primitive before any attempt to guide
symbolic proof search.

## Current implementation

- Fully connected feed-forward layers
- Sigmoid activation at every layer
- Mean-squared error
- Online backpropagation and gradient descent
- Deterministic initialization and example shuffling from explicit seeds
- Input/target validation for finite values in [0, 1]
- No third-party runtime dependencies

A small XOR experiment is included in the unit tests. XOR is a software
correctness demonstration for the neural implementation, not evidence that
AlphaAlgebra can solve algebra problems.

## Safety and architecture boundary

The MLP does not parse expressions, propose proof steps, or verify mathematics.
It must not be treated as a source of mathematical authority. Future learned
guidance may rank candidates that the symbolic engine has already generated;
the existing independent verifier must still accept every transition before
it can enter search.

## Limitations

This implementation is intentionally educational and small. It has no
automatic differentiation, batching, GPU support, serialization format,
optimizer variants, regularization, or benchmark claim. It is not intended to
compete with mature machine-learning frameworks.

## Next research step

Before connecting a neural policy to proof search, define a leakage-resistant
training/evaluation dataset of verified search states and candidate actions.
Measure the symbolic-only baseline, specify a candidate-ranking target, and
compare neural guidance under matched search budgets. The learned model must
only affect ordering; it must never remove the verifier or accept a rejected
step.
