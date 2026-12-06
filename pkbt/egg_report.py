"""Hatch totals shared by every slot in one script."""

import threading
import time


class EggReport:
    """Count attempts and hatched eggs, and print the totals every `every` attempts."""

    def __init__(self, every: int = 50):
        self.every = every
        self._started = time.monotonic()
        self._eggs = 0
        self._eggs_lock = threading.Lock()
        self._attempts = 0
        self._attempts_lock = threading.Lock()

    @property
    def eggs_hatched(self) -> int:
        with self._eggs_lock:
            return self._eggs

    @property
    def attempts(self) -> int:
        with self._attempts_lock:
            return self._attempts

    def egg_hatched(self) -> int:
        with self._eggs_lock:
            self._eggs += 1
            return self._eggs

    def count_attempt(self) -> None:
        """Count one attempt, and print the totals on every Nth one."""
        with self._attempts_lock:
            self._attempts += 1
            done = self._attempts
        if done % self.every == 0:
            self.print_totals()

    def print_totals(self, slot_idx: int | None = None) -> None:
        """Print the current attempt and hatch totals.

        slot_idx prefixes each line so the run logger copies them into that slot's log.
        """
        with self._attempts_lock:
            done = self._attempts
        hatched = self.eggs_hatched
        elapsed = time.monotonic() - self._started
        prefix = f"[{slot_idx}] " if slot_idx is not None else ""
        rate = f", Est. eggs per hour: {hatched / elapsed * 3600:.1f}" if hatched else ""
        print(f"{prefix}Attempts: {done}, Eggs hatched: {hatched}{rate}")
