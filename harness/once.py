"""Runs that count once, on a plan saved beforehand, and years that stay shut."""
import contextlib
import io
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path


class Sealed(RuntimeError):
    """Someone asked for data from the sealed years."""


class AlreadyRun(RuntimeError):
    """This round has had its one run."""


class NotWrittenDown(RuntimeError):
    """The plan wasn't saved in version control before the run."""


@dataclass(frozen=True)
class Window:
    """Every request for data goes through `check`, so a mistake stops the program instead of spoiling the sealed years."""
    sealed_from: date

    def check(self, last_day: date) -> None:
        if last_day >= self.sealed_from:
            raise Sealed(f"{last_day} is on or after {self.sealed_from}: those years are sealed")


def _git(where: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=where, capture_output=True, text=True, check=True).stdout.strip()


@dataclass(frozen=True)
class OneRun:
    name: str
    plan: Path
    marker: Path

    def _plan_version(self) -> str:
        """The commit the plan was last saved in. Refuses a plan that is new, or changed since."""
        where, name = self.plan.parent, self.plan.name
        if not self.plan.exists() or _git(where, "status", "--porcelain", "--", name) or not _git(where, "ls-files", "--", name):
            raise NotWrittenDown(f"{self.plan} must be committed, unchanged, before {self.name} is scored")
        return _git(where, "log", "-1", "--format=%H", "--", name)

    def rehearse(self, work: Callable[[], object]) -> None:
        """Run it all and throw the output away, so that crashes are found before the run that counts."""
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            work()

    def score[T](self, work: Callable[[], T]) -> T:
        """Run it for real. The marker is written first: a crash halfway still uses up the run."""
        version = self._plan_version()
        try:
            with self.marker.open("x", encoding="utf-8") as f:
                f.write(f"{self.name}: run {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC on plan {version}\n")
        except FileExistsError:
            raise AlreadyRun(f"{self.name} has already been run: {self.marker.read_text(encoding='utf-8').strip()}") from None
        return work()
