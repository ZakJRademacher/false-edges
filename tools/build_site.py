"""Build the site: the Findings, Paper and Engineering pages.

    python tools/build_site.py

Every number comes from results/ and every commit time from `git log`. Nothing is typed in by hand: an unknown figure stops the build.
Each page is one self-contained file, with no outside scripts, fonts or images.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from webpages import figures, pages  # noqa: E402


def main() -> None:
    data = figures.gather()
    for page in pages.PAGES:
        out = ROOT / "site" / page
        out.write_text(pages.build(page, data), encoding="utf-8", newline="\n")
        print(f"wrote site/{page} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
