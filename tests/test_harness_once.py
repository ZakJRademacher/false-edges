import subprocess
import sys
from datetime import date

import pytest

from harness.once import AlreadyRun, NotWrittenDown, OneRun, Sealed, Window


def git(where, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=where, check=True, capture_output=True)


@pytest.fixture(scope="module")
def saved(tmp_path_factory):
    where = tmp_path_factory.mktemp("repo")
    git(where, "init", "-q")
    (where / "plan.md").write_text("Buy low. Pass: above zero.", encoding="utf-8")
    git(where, "add", "plan.md")
    git(where, "commit", "-qm", "plan")
    return where


@pytest.fixture
def repo(saved):
    """The same small repository each time, with no run used up and the plan as it was saved."""
    yield saved
    git(saved, "checkout", "-q", "--", "plan.md")
    for marker in saved.glob("used*.txt"):
        marker.unlink()


def test_the_first_run_counts_and_the_second_is_refused(repo):
    run = OneRun("round 1", repo / "plan.md", repo / "used.txt")
    assert run.score(lambda: 42) == 42
    with pytest.raises(AlreadyRun):
        run.score(lambda: 43)


def test_a_crash_still_uses_up_the_run(repo):
    """Otherwise a run could be stopped after a look at its output and tried again."""
    run = OneRun("round 1", repo / "plan.md", repo / "used.txt")
    with pytest.raises(ZeroDivisionError):
        run.score(lambda: 1 / 0)
    with pytest.raises(AlreadyRun):
        run.score(lambda: 42)


def test_a_rehearsal_shows_nothing_and_costs_nothing(repo, capsys):
    run = OneRun("round 1", repo / "plan.md", repo / "used.txt")
    assert run.rehearse(lambda: (print("the rule made 50%"), print("the rule made 50%", file=sys.stderr))) is None
    shown = capsys.readouterr()
    assert "50%" not in shown.out + shown.err and run.score(lambda: 1) == 1


def test_a_plan_that_was_not_saved_first_is_refused(repo):
    run = OneRun("round 1", repo / "plan.md", repo / "used.txt")
    (repo / "plan.md").write_text("Buy high.", encoding="utf-8")                        # changed after it was saved
    with pytest.raises(NotWrittenDown):
        run.score(lambda: 42)
    with pytest.raises(NotWrittenDown):
        OneRun("round 2", repo / "new.md", repo / "used2.txt").score(lambda: 42)


def test_the_marker_names_the_plan_version_it_ran_on(repo):
    OneRun("round 1", repo / "plan.md", repo / "used.txt").score(lambda: 1)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
    assert head in (repo / "used.txt").read_text(encoding="utf-8")


def test_sealed_days_cannot_be_asked_for():
    window = Window(sealed_from=date(2023, 1, 1))
    window.check(date(2022, 12, 31))
    with pytest.raises(Sealed):
        window.check(date(2023, 1, 1))
