"""Rule definitions and the conservative symbolic rule registry."""

from .base import TransformationRule
from .polynomial import (
    PolynomialEquationToZeroRule,
    RationalQuadraticFactorizationRule,
    LinearEquationSolvingRule,
)
from .systems import LinearVariableEliminationRule, LinearVariableSubstitutionRule
from .system_solution import (
    LinearSystemSolutionGoal,
    SolveSeparatedLinearSystemRule,
)
from .registry import RuleRegistry, default_rule_registry

__all__ = [
    "PolynomialEquationToZeroRule",
    "RationalQuadraticFactorizationRule",
    "LinearEquationSolvingRule",
    "LinearVariableEliminationRule",
    "LinearVariableSubstitutionRule",
    "LinearSystemSolutionGoal",
    "SolveSeparatedLinearSystemRule",
    "RuleRegistry",
    "TransformationRule",
    "default_rule_registry",
]
