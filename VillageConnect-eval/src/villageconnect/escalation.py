"""Deadline-driven escalation engine (manuscript Section 4.5, Eq. 4).

The engine is a finite-state machine with states L1..L4 (Sarpanch, Mandal
Officer, MLA, District Collector) and the absorbing state CLOSED. Deadlines are
cumulative from submission: T = (7, 14, 21) days for levels 1..3.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import IntEnum
from typing import Iterable, List, Optional, Sequence

DEFAULT_DEADLINES_DAYS: Sequence[float] = (7.0, 14.0, 21.0)
SCHEDULER_INTERVAL_HOURS = 6.0


class Level(IntEnum):
    SARPANCH = 1
    MANDAL_OFFICER = 2
    MLA = 3
    DISTRICT_COLLECTOR = 4


LEVEL_LABEL = {
    Level.SARPANCH: "Sarpanch",
    Level.MANDAL_OFFICER: "Mandal Officer",
    Level.MLA: "MLA",
    Level.DISTRICT_COLLECTOR: "District Collector",
}


@dataclass
class Complaint:
    complaint_id: str
    submitted_at: datetime
    level: Level = Level.SARPANCH
    resolved_at: Optional[datetime] = None
    history: List[tuple] = field(default_factory=list)

    @property
    def closed(self) -> bool:
        return self.resolved_at is not None


def delta(level: Level, symbol: str) -> Optional[Level]:
    """Transition function delta: S x {resolve, escalate} -> S.

    Returns ``None`` for the absorbing state CLOSED.
    """
    if symbol == "resolve":
        return None
    if symbol == "escalate":
        return Level(min(int(level) + 1, int(Level.DISTRICT_COLLECTOR)))
    raise ValueError(f"unknown input symbol: {symbol!r}")


def level_at(elapsed_days: float, deadlines: Sequence[float] = DEFAULT_DEADLINES_DAYS) -> Level:
    """Level that an unresolved complaint must occupy after ``elapsed_days``.

    Implements the cumulative thresholds of Eq. (4): the complaint is escalated
    from level j when elapsed time exceeds T_j.
    """
    lvl = 1
    for t in deadlines:
        if elapsed_days > t:
            lvl += 1
    return Level(min(lvl, 4))


def evaluate(complaint: Complaint, now: datetime,
             deadlines: Sequence[float] = DEFAULT_DEADLINES_DAYS) -> List[Level]:
    """Apply every escalation that is due at ``now`` and return the new levels.

    A scheduler tick can cross more than one deadline (for example after an
    outage); all missed escalations are applied in order and logged.
    """
    if complaint.closed:
        return []
    elapsed = (now - complaint.submitted_at).total_seconds() / 86400.0
    target = level_at(elapsed, deadlines)
    applied: List[Level] = []
    while complaint.level < target:
        new = delta(complaint.level, "escalate")
        complaint.history.append((now, complaint.level, new))
        complaint.level = new  # type: ignore[assignment]
        applied.append(new)  # type: ignore[arg-type]
    return applied


def resolve(complaint: Complaint, now: datetime) -> None:
    complaint.resolved_at = now


def max_detection_delay(interval_hours: float = SCHEDULER_INTERVAL_HOURS) -> timedelta:
    """Upper bound on the delay between a deadline breach and its detection."""
    return timedelta(hours=interval_hours)


def level_shares(resolution_days: Iterable[float],
                 deadlines: Sequence[float] = DEFAULT_DEADLINES_DAYS) -> List[float]:
    """Share of complaints resolved at each level given resolution times.

    A complaint resolved at time t is attributed to the level occupied at t.
    """
    counts = [0, 0, 0, 0]
    n = 0
    for t in resolution_days:
        counts[int(level_at(t, deadlines)) - 1] += 1
        n += 1
    return [c / n for c in counts] if n else [0.0] * 4
