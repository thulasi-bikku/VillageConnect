"""Prompt-ensemble text classifier with a keyword fall-back (Section 4.4)."""
from __future__ import annotations

import re
from typing import Callable, List, Optional, Sequence

from .fusion import FusionResult, fuse
from .prompts import CATEGORIES, MAX_INPUT_CHARS, PROMPTS

Completion = Callable[[str], str]

_KEYWORDS = {
    "Water": ("water", "borewell", "handpump", "tap", "pipeline", "tank"),
    "Roads": ("road", "pothole", "bridge", "culvert", "drain cover"),
    "Healthcare": ("hospital", "clinic", "doctor", "medicine", "ambulance", "phc"),
    "Electricity": ("electric", "power", "transformer", "street light", "voltage"),
    "Sanitation": ("garbage", "waste", "sewage", "toilet", "drain", "sanitation"),
}


def normalise_label(raw: str) -> str:
    """Map a raw model reply to one of the six categories (default: Other)."""
    token = re.sub(r"[^A-Za-z]", " ", raw).strip().split()
    for t in token:
        for c in CATEGORIES:
            if t.lower() == c.lower():
                return c
    return "Other"


def keyword_fallback(text: str) -> str:
    """Keyword-matching classifier used when the external API is unavailable."""
    low = text.lower()
    scores = {c: sum(k in low for k in kws) for c, kws in _KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"


class PromptEnsembleClassifier:
    """Three structurally distinct prompts, plurality vote, agreement score."""

    def __init__(self, complete: Completion):
        self._complete = complete

    def classify_text(self, complaint: str) -> List[str]:
        text = complaint[:MAX_INPUT_CHARS]
        labels = []
        for template in PROMPTS:
            try:
                labels.append(normalise_label(self._complete(template.format(complaint=text))))
            except Exception:  # network failure, timeout, quota
                return [keyword_fallback(text)] * len(PROMPTS)
        return labels

    def classify(self, complaint: str, image_label: Optional[str] = None) -> FusionResult:
        return fuse(self.classify_text(complaint), image_label)


def anthropic_completion(model: str = "claude-sonnet-4-5", timeout: float = 10.0) -> Completion:
    """Return a completion function backed by the Anthropic API.

    Requires ``pip install anthropic`` and the ANTHROPIC_API_KEY variable.
    Decoding parameters follow the manuscript (temperature 0, 20 tokens).
    """
    import anthropic  # imported lazily so that the package works offline

    client = anthropic.Anthropic(timeout=timeout)

    def _complete(prompt: str) -> str:
        msg = client.messages.create(
            model=model, max_tokens=20, temperature=0.0,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

    return _complete
