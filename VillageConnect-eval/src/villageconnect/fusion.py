"""Agreement-based confidence and decision-level fusion (Eqs. 2 and 3)."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Optional, Sequence

TAU = 0.5
HUMAN_REVIEW = "HUMAN_REVIEW"


def agreement_score(labels: Sequence[str]) -> float:
    """Confidence rho of Eq. (2) from N prompt responses.

    rho = 1.0 if n_maj/N >= 0.80; 0.5 if 0.50 <= n_maj/N < 0.80; else 0.0.
    With N = 3 the score is 1 (all agree), 0.5 (two agree) or 0 (all differ).
    """
    n = len(labels)
    if n == 0:
        raise ValueError("at least one label is required")
    n_maj = Counter(labels).most_common(1)[0][1]
    share = n_maj / n
    if share >= 0.80:
        return 1.0
    if share >= 0.50:
        return 0.5
    return 0.0


def plurality(labels: Sequence[str]) -> str:
    """Plurality label; with no majority the first (direct-instruction) label."""
    counts = Counter(labels)
    top, top_n = counts.most_common(1)[0]
    if top_n == 1 and len(counts) == len(labels):
        return labels[0]
    return top


@dataclass(frozen=True)
class FusionResult:
    label: Optional[str]      # final category, or None when routed to review
    route: str                # "text", "image", or "human_review"
    rho: float
    text_label: str


def fuse(text_labels: Sequence[str], image_label: Optional[str] = None,
         tau: float = TAU) -> FusionResult:
    """Decision-level fusion rule of Eq. (3).

    The text label is accepted whenever rho >= tau. Below the threshold the
    image is consulted: agreement accepts the (shared) label, disagreement or an
    absent image routes the complaint to a human administrator.

    Note that the image channel never changes the text label; it only decides
    whether a low-agreement complaint is accepted automatically.
    """
    rho = agreement_score(text_labels)
    c_text = plurality(text_labels)
    if rho >= tau:
        return FusionResult(c_text, "text", rho, c_text)
    if image_label is not None and image_label == c_text:
        return FusionResult(image_label, "image", rho, c_text)
    return FusionResult(None, "human_review", rho, c_text)
