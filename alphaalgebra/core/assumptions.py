"""Explicit assumptions attached to a symbolic reasoning context."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from .domains import Domain


@dataclass(frozen=True, slots=True)
class Assumptions:
    """Declared facts about symbols; this class does not infer their truth.

    domains maps symbol names to ambient number domains. When no domain is
    declared, a rule may operate only under its own explicitly documented
    coefficient-field contract. Natural numbers are taken to include zero.
    """

    nonzero: frozenset[str] = field(default_factory=frozenset)
    positive: frozenset[str] = field(default_factory=frozenset)
    integer: frozenset[str] = field(default_factory=frozenset)
    domains: tuple[tuple[str, Domain], ...] = ()

    def __post_init__(self) -> None:
        for field_name in ("nonzero", "positive", "integer"):
            values = getattr(self, field_name)
            if not isinstance(values, frozenset):
                object.__setattr__(self, field_name, frozenset(values))
                values = getattr(self, field_name)
            if any(not isinstance(name, str) or not name.strip() for name in values):
                raise ValueError(f"{field_name} assumptions must contain non-empty symbol names")

        raw_domains = self.domains
        items = raw_domains.items() if isinstance(raw_domains, Mapping) else raw_domains
        normalized = []
        seen = set()
        for item in items:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                raise TypeError("domains must contain (symbol_name, Domain) pairs")
            name, domain = item
            if not isinstance(name, str) or not name.strip():
                raise ValueError("domain symbol names must be non-empty strings")
            if not isinstance(domain, Domain):
                raise TypeError("each declared symbol domain must be a Domain value")
            if name in seen:
                raise ValueError(f"duplicate domain declaration for symbol: {name}")
            seen.add(name)
            normalized.append((name, domain))
        object.__setattr__(self, "domains", tuple(sorted(normalized, key=lambda pair: pair[0])))

        # Positivity entails nonzeroness in the real-number setting.
        if not self.positive.issubset(self.nonzero):
            object.__setattr__(self, "nonzero", self.nonzero | self.positive)

    def domain_of(self, symbol_name: str) -> Domain | None:
        """Return the explicitly declared ambient domain, if one exists."""
        return dict(self.domains).get(symbol_name)

    def is_nonzero(self, symbol_name: str) -> bool:
        return symbol_name in self.nonzero

    def is_positive(self, symbol_name: str) -> bool:
        return symbol_name in self.positive

    def is_integer(self, symbol_name: str) -> bool:
        return (
            symbol_name in self.integer
            or self.domain_of(symbol_name) in (Domain.NATURAL, Domain.INTEGER)
        )
