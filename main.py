#!/usr/bin/env python3
"""Write the cold-email subject-line formula to $OUTPUT_DIR/entry.txt.

Stage 2 (final): the tournament winner after its tightening pass.
"how did [similar peer] achieve [quantified result]?" became "how
[similar peer] [quantified result + timeframe]?" -- the slot now
demands the timeframe the example already carried, and "Example:"
shrank to "e.g." so the filled subject line itself reads at a glance:
a recent change at the recipient's company (why now), then how a
similar peer got a numbered result (why open). See TOURNAMENT.md for
the bracket.

The entry is fixed text: no generator, no randomness, no network.
It is validated against the 1-280 character gate and the brief's
under-40-words limit, then written atomically (temp file in the same
directory, chmod 0644 before the replace) so a reader never sees a
partial entry.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Formula: [recent change] at [company]: how [similar peer] "
    "[quantified result + timeframe]? e.g. \"3 new Austin clinics at "
    "Northwind: how BrightCare cut no-shows 18% in 60 days?\""
)
MAX_CHARS = 280
MAX_WORDS = 39  # the brief asks for under 40 words in total


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(entry)}")
    if not entry.strip():
        raise ValueError("entry must not be only white space")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    words = len(entry.split())
    if words > MAX_WORDS:
        raise ValueError(f"entry must be under 40 words, got {words}")
    entry.encode("utf-8")  # the gate requires UTF-8 text


def write_atomically(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    validate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    write_atomically(output_dir / "entry.txt", ENTRY)


if __name__ == "__main__":
    main()
