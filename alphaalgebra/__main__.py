"""Command-line interface for the supported AlphaAlgebra prototype."""

import argparse
import json
import sys

from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.domains import Domain
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation
from alphaalgebra.core.transformations import normalize_polynomial_equation
from alphaalgebra.data import DEFAULT_FAMILIES, generate_synthetic_examples
from alphaalgebra.evaluation import evaluate_synthetic_examples
from alphaalgebra.problem import (
    QuadraticFactorizationGoal,
    SolvedVariableGoal,
    parse_relation,
    render_proof,
    render_relation,
    render_state,
    parse_system,
)
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.search import bounded_symbolic_search, classify_linear_system
from alphaalgebra.rules.system_solution import LinearSystemSolutionGoal
from alphaalgebra.verification import verify_step


def _variable_in_equation(state: ProofState) -> str:
    if len(state.relations) != 1 or not isinstance(state.relations[0], Equation):
        raise ValueError("solve requires exactly one equation")
    residual = normalize_polynomial_equation(state.relations[0]).residual
    variables = {
        name
        for monomial, _ in residual.terms
        for name, _ in monomial
    }
    if len(variables) != 1:
        raise ValueError("solve currently requires exactly one variable")
    return next(iter(variables))


def _add_search_limits(command: argparse.ArgumentParser) -> None:
    command.add_argument("--max-depth", type=int, default=4)
    command.add_argument("--max-nodes", type=int, default=100)
    command.add_argument("--max-seconds", type=float, default=None)


def _run_search(state, goal, args) -> int:
    result = bounded_symbolic_search(
        state,
        goal,
        default_rule_registry(),
        max_depth=args.max_depth,
        max_expanded_nodes=args.max_nodes,
        max_seconds=args.max_seconds,
    )
    if result.solved:
        if result.proof:
            print(render_proof(result.proof))
        else:
            print(f"Already established: {render_state(state)}")
        return 0
    print(f"Search ended: {result.status.value}")
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alphaalgebra",
        description="Exact polynomial parsing, bounded symbolic solving, and synthetic evaluation.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    parse_command = commands.add_parser("parse", help="parse and render one polynomial relation")
    parse_command.add_argument("relation")

    solve_command = commands.add_parser("solve", help="solve a supported univariate linear equation")
    solve_command.add_argument("relation")
    solve_command.add_argument("--domain", choices=[domain.value for domain in Domain])
    _add_search_limits(solve_command)

    factor_command = commands.add_parser("factor", help="factor a supported rational-root quadratic")
    factor_command.add_argument("relation")
    _add_search_limits(factor_command)

    system_command = commands.add_parser(
        "system-step",
        help="apply and independently verify one step on exactly two linear equations",
    )
    system_command.add_argument("system", help="two equations separated by ';'")
    system_command.add_argument(
        "--rule",
        choices=["eliminate", "substitute"],
        default="eliminate",
        help="verified row operation to apply (default: eliminate)",
    )

    system_solve_command = commands.add_parser(
        "system-solve",
        help="find a verified solution for a supported unique 2x2 rational linear system",
    )
    system_solve_command.add_argument("system", help="two equations separated by ';'")
    _add_search_limits(system_solve_command)

    system_classify_command = commands.add_parser(
        "system-classify",
        help="classify a two-variable affine-linear system over the rationals",
    )
    system_classify_command.add_argument("system", help="two equations separated by ';'")

    benchmark_command = commands.add_parser("benchmark", help="run the synthetic symbolic baseline")
    benchmark_command.add_argument("--count", type=int, default=60)
    benchmark_command.add_argument("--seed", type=int, default=0)
    benchmark_command.add_argument("--families", nargs="+", choices=DEFAULT_FAMILIES)
    benchmark_command.add_argument("--max-depth", type=int, default=4)
    benchmark_command.add_argument("--max-nodes", type=int, default=100)
    benchmark_command.add_argument("--max-seconds", type=float, default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "parse":
            print(render_relation(parse_relation(args.relation)))
            return 0

        if args.command == "solve":
            relation = parse_relation(args.relation)
            if not isinstance(relation, Equation):
                raise ValueError("solve requires an equation, not an inequality")
            variable = _variable_in_equation(ProofState((relation,)))
            assumptions = Assumptions(
                domains={variable: Domain(args.domain)}
            ) if args.domain else Assumptions()
            state = ProofState((relation,), assumptions)
            return _run_search(state, SolvedVariableGoal(variable), args)

        if args.command == "factor":
            relation = parse_relation(args.relation)
            if not isinstance(relation, Equation):
                raise ValueError("factor requires an equation, not an inequality")
            state = ProofState((relation,))
            return _run_search(state, QuadraticFactorizationGoal(), args)

        if args.command == "system-step":
            state = parse_system(args.system)
            rule_id = (
                "eliminate_linear_variable"
                if args.rule == "eliminate"
                else "substitute_linear_variable"
            )
            registry = default_rule_registry()
            rule = registry.get(rule_id)
            if not rule.is_applicable(state):
                raise ValueError(
                    "system is outside the supported fragment: expected exactly "
                    "two affine-linear equations with a shared variable"
                )
            step = rule.apply(state)
            verification = verify_step(step, registry)
            if not verification.valid:
                raise ValueError("proposed system transformation failed independent verification")
            print(render_proof((step,)))
            print("Verification: passed")
            return 0

        if args.command == "system-solve":
            state = parse_system(args.system)
            return _run_search(state, LinearSystemSolutionGoal(), args)

        if args.command == "system-classify":
            result = classify_linear_system(parse_system(args.system))
            print(f"Classification: {result.kind.value}")
            if result.assignments is not None:
                for variable, value in result.assignments.items():
                    print(f"{variable} = {value}")
            return 0

        if args.command == "benchmark":
            families = tuple(args.families) if args.families else DEFAULT_FAMILIES
            examples = generate_synthetic_examples(
                args.count,
                seed=args.seed,
                families=families,
            )
            report = evaluate_synthetic_examples(
                examples,
                max_depth=args.max_depth,
                max_expanded_nodes=args.max_nodes,
                max_seconds=args.max_seconds,
            )
            print(json.dumps(report.to_record(), indent=2, sort_keys=True))
            return 0

    except (ValueError, TypeError, ZeroDivisionError) as error:
        print(f"AlphaAlgebra: {error}", file=sys.stderr)
        return 2

    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
