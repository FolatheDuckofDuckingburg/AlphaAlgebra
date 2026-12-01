"""Reproducible evaluation utilities for the symbolic AlphaAlgebra baseline."""

from dataclasses import asdict, dataclass
from time import perf_counter

from alphaalgebra.data.synthetic import SyntheticExample
from alphaalgebra.rules import default_rule_registry
from alphaalgebra.search import SearchStatus, bounded_symbolic_search
from alphaalgebra.verification import verify_step


@dataclass(frozen=True, slots=True)
class EvaluationRow:
    example_id: str
    family: str
    status: str
    solved: bool
    proof_valid: bool
    expected_rule_used: bool
    expanded_nodes: int
    discovered_states: int
    proof_length: int
    elapsed_seconds: float


@dataclass(frozen=True, slots=True)
class FamilyMetrics:
    family: str
    total: int
    solved: int
    valid_proofs: int


@dataclass(frozen=True, slots=True)
class EvaluationSummary:
    total: int
    solved: int
    valid_proofs: int
    solve_rate: float
    valid_proof_rate: float
    mean_expanded_nodes: float
    by_family: tuple[FamilyMetrics, ...]


@dataclass(frozen=True, slots=True)
class EvaluationReport:
    rows: tuple[EvaluationRow, ...]
    summary: EvaluationSummary
    max_depth: int
    max_expanded_nodes: int
    max_seconds: float | None
    rule_ids: tuple[str, ...]
    generator_versions: tuple[str, ...]
    seeds: tuple[int, ...]

    def to_record(self) -> dict:
        """Return a JSON-compatible report with configuration and provenance."""
        return {
            "evaluation_version": "0.1.0",
            "configuration": {
                "max_depth": self.max_depth,
                "max_expanded_nodes": self.max_expanded_nodes,
                "max_seconds": self.max_seconds,
                "rule_ids": list(self.rule_ids),
            },
            "generator_versions": list(self.generator_versions),
            "seeds": list(self.seeds),
            "summary": {
                "total": self.summary.total,
                "solved": self.summary.solved,
                "valid_proofs": self.summary.valid_proofs,
                "solve_rate": self.summary.solve_rate,
                "valid_proof_rate": self.summary.valid_proof_rate,
                "mean_expanded_nodes": self.summary.mean_expanded_nodes,
                "by_family": [asdict(item) for item in self.summary.by_family],
            },
            "rows": [asdict(row) for row in self.rows],
        }


@dataclass(frozen=True, slots=True)
class DatasetSplit:
    train: tuple[SyntheticExample, ...]
    validation: tuple[SyntheticExample, ...]
    test: tuple[SyntheticExample, ...]


def split_examples_by_family(
    examples: tuple[SyntheticExample, ...],
    *,
    train_families: tuple[str, ...],
    validation_families: tuple[str, ...],
    test_families: tuple[str, ...],
) -> DatasetSplit:
    """Split by entire generator families to prevent family leakage."""
    if not isinstance(examples, tuple) or not examples:
        raise ValueError("examples must be a non-empty tuple")
    if not all(isinstance(example, SyntheticExample) for example in examples):
        raise TypeError("examples must contain SyntheticExample values")
    groups = (train_families, validation_families, test_families)
    flattened = tuple(family for group in groups for family in group)
    if len(set(flattened)) != len(flattened):
        raise ValueError("generator families must be disjoint across splits")
    assigned = set(flattened)
    present = {example.family for example in examples}
    if not present.issubset(assigned):
        missing = sorted(present - assigned)
        raise ValueError(f"every example family must be assigned to a split: {missing}")
    return DatasetSplit(
        train=tuple(example for example in examples if example.family in train_families),
        validation=tuple(example for example in examples if example.family in validation_families),
        test=tuple(example for example in examples if example.family in test_families),
    )


def evaluate_synthetic_examples(
    examples: tuple[SyntheticExample, ...],
    *,
    max_depth: int = 4,
    max_expanded_nodes: int = 100,
    max_seconds: float | None = None,
) -> EvaluationReport:
    """Run bounded symbolic search and independently recheck every returned proof."""
    if not isinstance(examples, tuple) or not examples:
        raise ValueError("examples must be a non-empty tuple")
    if not all(isinstance(example, SyntheticExample) for example in examples):
        raise TypeError("examples must contain SyntheticExample values")

    registry = default_rule_registry()
    rows = []
    for example in examples:
        started = perf_counter()
        result = bounded_symbolic_search(
            example.initial_state,
            example.goal,
            registry,
            max_depth=max_depth,
            max_expanded_nodes=max_expanded_nodes,
            max_seconds=max_seconds,
        )
        elapsed = perf_counter() - started

        previous = example.initial_state
        proof_valid = result.solved
        for step in result.proof:
            if step.before != previous or not verify_step(step, registry).valid:
                proof_valid = False
                break
            previous = step.after
        if proof_valid and not example.goal.is_satisfied(previous):
            proof_valid = False

        rows.append(EvaluationRow(
            example_id=example.example_id,
            family=example.family,
            status=result.status.value,
            solved=result.solved,
            proof_valid=proof_valid,
            expected_rule_used=(
                bool(result.proof)
                and result.proof[0].rule_id == example.expected_rule_id
            ),
            expanded_nodes=result.expanded_nodes,
            discovered_states=result.discovered_states,
            proof_length=len(result.proof),
            elapsed_seconds=elapsed,
        ))

    total = len(rows)
    solved = sum(row.solved for row in rows)
    valid = sum(row.proof_valid for row in rows)
    mean_nodes = sum(row.expanded_nodes for row in rows) / total
    family_metrics = []
    for family in sorted({row.family for row in rows}):
        family_rows = [row for row in rows if row.family == family]
        family_metrics.append(FamilyMetrics(
            family=family,
            total=len(family_rows),
            solved=sum(row.solved for row in family_rows),
            valid_proofs=sum(row.proof_valid for row in family_rows),
        ))

    summary = EvaluationSummary(
        total=total,
        solved=solved,
        valid_proofs=valid,
        solve_rate=solved / total,
        valid_proof_rate=valid / total,
        mean_expanded_nodes=mean_nodes,
        by_family=tuple(family_metrics),
    )
    return EvaluationReport(
        rows=tuple(rows),
        summary=summary,
        max_depth=max_depth,
        max_expanded_nodes=max_expanded_nodes,
        max_seconds=max_seconds,
        rule_ids=registry.rule_ids,
        generator_versions=tuple(sorted({example.generator_version for example in examples})),
        seeds=tuple(sorted({example.seed for example in examples})),
    )
