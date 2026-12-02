"""Operating-cost model (manuscript Section 8.6, Eq. 16 and Table 13)."""
from __future__ import annotations

from typing import Dict

PRICE_IN_PER_M = 3.0     # USD per million input tokens (Claude Sonnet 4.5 list price)
PRICE_OUT_PER_M = 15.0   # USD per million output tokens
CALLS = 3
TOKENS_IN_PER_CALL = 145
TOKENS_OUT_PER_CALL = 5
OVERHEAD = 0.30


def cost_per_complaint(calls: int = CALLS, t_in: int = TOKENS_IN_PER_CALL,
                       t_out: int = TOKENS_OUT_PER_CALL) -> float:
    """Eq. (16): model cost of one classification in USD (before overhead)."""
    return (calls * t_in * PRICE_IN_PER_M + calls * t_out * PRICE_OUT_PER_M) / 1e6


def monthly_table(volumes=(100, 1000, 10000, 50000)) -> Dict[int, Dict[str, float]]:
    """Table 13. Per-complaint cost is rounded to USD 0.002 as in the manuscript."""
    unit = round(cost_per_complaint() * (1 + OVERHEAD), 3)
    supabase = {100: 0.0, 1000: 0.0, 10000: 25.0, 50000: 35.0}
    out = {}
    for v in volumes:
        llm = unit * v
        out[v] = {"llm": round(llm, 2), "supabase": supabase[v],
                  "total": round(llm + supabase[v], 2)}
    return out
