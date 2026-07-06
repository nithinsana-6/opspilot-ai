from __future__ import annotations

import re
from collections import Counter

from .models import Runbook, RunbookMatch


TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")
STOP_WORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "this",
    "that",
    "are",
    "was",
    "were",
    "into",
    "before",
    "after",
    "using",
    "service",
}


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text) if token.lower() not in STOP_WORDS]


def rank_runbooks(query: str, services: list[str], runbooks: list[Runbook], limit: int = 3) -> list[RunbookMatch]:
    query_tokens = Counter(tokenize(query))
    service_set = {service.lower() for service in services}
    matches: list[RunbookMatch] = []

    for runbook in runbooks:
        corpus = " ".join([runbook.title, runbook.service, *runbook.symptoms, *runbook.actions, *runbook.tags])
        rb_tokens = Counter(tokenize(corpus))
        overlap = sorted(set(query_tokens) & set(rb_tokens))
        lexical_score = sum(min(query_tokens[token], rb_tokens[token]) for token in overlap)
        service_bonus = 4 if runbook.service.lower() in service_set else 0
        score = lexical_score + service_bonus + (len(overlap) * 0.25)
        if score > 0:
            matches.append(
                RunbookMatch(
                    runbook_id=runbook.id,
                    title=runbook.title,
                    service=runbook.service,
                    score=round(score, 2),
                    matched_terms=overlap[:12],
                    actions=runbook.actions,
                    rollback_steps=runbook.rollback_steps,
                )
            )

    return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]
