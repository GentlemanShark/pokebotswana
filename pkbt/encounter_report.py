"""Wild encounter totals shared by every slot in one script."""

import threading


class EncounterReport:
    """Count wild encounters by species, and print the totals every `every` encounters."""

    def __init__(self, every: int = 50):
        self.every = every
        self._lock = threading.Lock()
        self._counts: dict[str, int] = {}

    @property
    def total(self) -> int:
        with self._lock:
            return sum(self._counts.values())

    def seen(self, species_name: str) -> None:
        """Count one encounter of species_name, and print the totals on every Nth one."""
        name = species_name.strip() or "UNKNOWN"
        with self._lock:
            self._counts[name] = self._counts.get(name, 0) + 1
            total = sum(self._counts.values())
            counts = dict(self._counts)
        if total % self.every == 0:
            self.print_totals(counts, total)

    def print_totals(self, counts: dict[str, int] | None = None, total: int | None = None) -> None:
        """Print how many of each species have been seen, and the total."""
        if counts is None or total is None:
            with self._lock:
                counts = dict(self._counts)
                total = sum(counts.values())
        shown = ", ".join(f"{name} {count}" for name, count in sorted(counts.items()))
        print(f"Encounters: {total} ({shown})")
