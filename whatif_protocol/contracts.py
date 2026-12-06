"""Data contracts and probability invariants for Zhihu-grounded life-decision scenarios."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List
from urllib.parse import urlparse

ALLOWED_ZHIHU_HOSTS = {"www.zhihu.com", "zhihu.com", "zhuanlan.zhihu.com"}


@dataclass(frozen=True)
class ZhihuCitation:
    citation_id: str
    question_title: str
    author_label: str
    excerpt: str
    url: str
    stance: str  # "pro_a" | "pro_b" | "tradeoff"

    def validate(self) -> None:
        if not self.citation_id.strip():
            raise ValueError("citation_id must not be empty")
        if not self.question_title.strip() or not self.excerpt.strip():
            raise ValueError(f"Citation {self.citation_id} missing title or excerpt")
        parsed = urlparse(self.url)
        if parsed.scheme != "https" or parsed.netloc not in ALLOWED_ZHIHU_HOSTS:
            raise ValueError(f"Citation URL must use https on zhihu.com, got: {self.url}")
        if self.stance not in {"pro_a", "pro_b", "tradeoff"}:
            raise ValueError(f"Invalid stance: {self.stance}")


@dataclass(frozen=True)
class OutcomeBranch:
    branch_id: str
    title: str
    probability_pct: int
    summary: str
    state_deltas: Dict[str, int] = field(default_factory=dict)
    supporting_citation_ids: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class DecisionBeat:
    beat_index: int
    prompt: str
    choice_a_label: str
    choice_b_label: str
    outcomes_a: List[OutcomeBranch]
    outcomes_b: List[OutcomeBranch]


@dataclass(frozen=True)
class ScenarioContract:
    slug: str
    domain: str
    title_zh: str
    title_en: str
    dilemma_summary: str
    citations: List[ZhihuCitation]
    beats: List[DecisionBeat]


def normalize_outcome_weights(raw_weights: List[float]) -> List[int]:
    """Normalize positive branch weights into integer percentages summing to exactly 100."""
    if not raw_weights or any(w < 0 for w in raw_weights):
        raise ValueError("Outcome weights must be non-empty and non-negative")
    total = sum(raw_weights)
    if total <= 0:
        raise ValueError("At least one outcome weight must be positive")
    scaled = [w * 100.0 / total for w in raw_weights]
    floors = [int(x) for x in scaled]
    remainder = 100 - sum(floors)
    order = sorted(range(len(scaled)), key=lambda i: (scaled[i] - floors[i]), reverse=True)
    for idx in range(remainder):
        floors[order[idx]] += 1
    return floors


def validate_scenario_contract(scenario: ScenarioContract) -> None:
    """Validate structural, probabilistic, and Zhihu provenance invariants."""
    if not scenario.slug.strip() or not scenario.title_zh.strip():
        raise ValueError("Scenario slug and title_zh are required")
    if len(scenario.citations) < 2:
        raise ValueError(f"Scenario {scenario.slug} requires at least 2 Zhihu citations")

    known_ids = set()
    for c in scenario.citations:
        c.validate()
        known_ids.add(c.citation_id)

    if not scenario.beats:
        raise ValueError(f"Scenario {scenario.slug} must define at least 1 DecisionBeat")

    for beat in scenario.beats:
        for side_name, branches in (("outcomes_a", beat.outcomes_a), ("outcomes_b", beat.outcomes_b)):
            if not branches:
                raise ValueError(f"Beat {beat.beat_index} {side_name} must not be empty")
            pct_sum = sum(b.probability_pct for b in branches)
            if pct_sum != 100:
                raise ValueError(
                    f"Beat {beat.beat_index} {side_name} probabilities must sum to 100, got {pct_sum}"
                )
            for b in branches:
                for cid in b.supporting_citation_ids:
                    if cid not in known_ids:
                        raise ValueError(f"Unknown citation_id referenced: {cid}")
