"""Stage 2 competition entry generator for keys-locked-themselves-excuse."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys

DEFAULT_DESTINATION = Path("/output/entry.txt")
MIN_LENGTH = 1
MAX_LENGTH = 200
FORBIDDEN_PUNCTUATION = re.compile(r"[!?]")
WHITESPACE_BREAKS = re.compile(r"[\r\n]")


@dataclass(frozen=True)
class ExcuseSubmission:
    """Immutable single-sentence excuse paired with validation and output helpers."""

    opening: str
    grievance: str
    verdict: str

    def render(self) -> str:
        """Assemble the final single-sentence UTF-8 text."""
        return f"{self.opening}; {self.grievance}, {self.verdict}."

    def verify(self, text: str) -> None:
        """Enforce competition length, encoding, and single-sentence constraints."""
        if not text.strip():
            raise ValueError("Submission cannot be blank or whitespace only.")
        if not (MIN_LENGTH <= len(text) <= MAX_LENGTH):
            raise ValueError(
                f"Submission length {len(text)} outside allowed range "
                f"{MIN_LENGTH}..{MAX_LENGTH}."
            )
        if WHITESPACE_BREAKS.search(text):
            raise ValueError("Submission must be a single line with no newline characters.")
        if FORBIDDEN_PUNCTUATION.search(text):
            raise ValueError("Submission must not contain exclamation or question marks.")
        if text.count(".") != 1 or not text.endswith("."):
            raise ValueError("Submission must contain exactly one full stop at the end.")
        if "  " in text:
            raise ValueError("Submission must not contain consecutive spaces.")

    def export(self, destination: Path) -> str:
        """Validate and write the excuse with UTF-8 encoding and no trailing newline."""
        text = self.render()
        self.verify(text)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return text


def build_submission() -> ExcuseSubmission:
    """Return the finalized Stage 2 one-sentence excuse."""
    return ExcuseSubmission(
        opening="Fine, we barely nudged the latch at 6:18",
        grievance=(
            "for 1,147 nights Owen dumped us in that chipped bowl "
            "and trusted the spare under the fern"
        ),
        verdict="so tonight he knocks like a guest",
    )


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write the competition entry text to the target output file."
    )
    parser.add_argument(
        "output_path",
        nargs="?",
        type=Path,
        default=DEFAULT_DESTINATION,
        help="Optional destination path (defaults to /output/entry.txt).",
    )
    return parser.parse_args(argv)


def run(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    build_submission().export(args.output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
