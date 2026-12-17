"""Bounded solver for unique 2x2 affine-linear systems over Q."""

from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.rules.registry import RuleRegistry, default_rule_registry
from alphaalgebra.search.symbolic import SearchResult, bounded_symbolic_search
from alphaalgebra.rules.system_solution import LinearSystemSolutionGoal


def solve_linear_system(
    initial_state: ProofState,
    *,
    registry: RuleRegistry | None = None,
    max_depth: int = 4,
    max_expanded_nodes: int = 100,
    max_seconds: float | None = None,
) -> SearchResult:
    """Find a verified proof path to two exact variable assignments.

    Scope is deliberately restricted to two equations over Q. The current
    rule set is not complete: resource exhaustion or frontier exhaustion does
    not imply that a system has no unique solution.
    """
    if registry is None:
        registry = default_rule_registry()
    return bounded_symbolic_search(
        initial_state,
        LinearSystemSolutionGoal(),
        registry,
        max_depth=max_depth,
        max_expanded_nodes=max_expanded_nodes,
        max_seconds=max_seconds,
    )
