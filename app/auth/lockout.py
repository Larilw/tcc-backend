from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class LockoutPolicy:
    """Regra do bloqueio de login por tentativas (RN-17)."""

    max_failures: int
    window: timedelta
    duration: timedelta

    def is_blocked(self, failures: Sequence[datetime], now: datetime) -> bool:
        # Tentativa durante o bloqueio não é registrada (D-34), então bastam as mais recentes.
        latest = sorted(failures, reverse=True)[: self.max_failures]
        if len(latest) < self.max_failures:
            return False
        last, first = latest[0], latest[-1]
        return last - first < self.window and now - last < self.duration
