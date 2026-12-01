"""Problem parsing, typed goals, and explanation rendering for AlphaAlgebra."""

from .goals import EquationSolutionGoal, Goal, PolynomialIdentityGoal, QuadraticFactorizationGoal, SolvedVariableGoal
from .parser import parse_expression, parse_problem, parse_relation
from .renderer import render_expression, render_proof, render_relation, render_state

__all__ = [
    "EquationSolutionGoal",
    "Goal",
    "PolynomialIdentityGoal",
    "QuadraticFactorizationGoal",
    "SolvedVariableGoal",
    "parse_expression",
    "parse_problem",
    "parse_relation",
    "render_expression",
    "render_proof",
    "render_relation",
    "render_state",
]
