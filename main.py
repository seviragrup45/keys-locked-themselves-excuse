#!/usr/bin/env python3
"""Emit the single-sentence competition excuse for keys locked inside."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
import unicodedata


@dataclass(frozen=True, slots=True)
class EntryBounds:
    """Character-count limits enforced by the competition rules."""

    minimum: int = 1
    maximum: int = 200


@dataclass(frozen=True, slots=True)
class CompetitionEntry:
    """Immutable excuse text paired with structural validation."""

    line: str
    bounds: EntryBounds = EntryBounds()

    def verify(self) -> bytes:
        """Confirm all constraints and return raw UTF-8 bytes (no newline)."""
        text = self.line
        if not text:
            raise ValueError("Entry must not be empty.")
        if text != text.strip():
            raise ValueError("Entry must not have leading or trailing whitespace.")
        if not (self.bounds.minimum <= len(text) <= self.bounds.maximum):
            raise ValueError(
                f"Entry length {len(text)} is outside "
                f"{self.bounds.minimum}..{self.bounds.maximum} characters."
            )
        if any(unicodedata.category(ch).startswith("C") for ch in text):
            raise ValueError("Entry must not contain control or newline characters.")
        if "  " in text:
            raise ValueError("Entry must not contain consecutive spaces.")
        if not ("A" <= text[0] <= "Z"):
            raise ValueError("Entry must begin with a capital ASCII letter.")
        if "!" in text or "?" in text:
            raise ValueError("Entry must not contain '!' or '?'.")
        if text.count(".") != 1 or not text.endswith("."):
            raise ValueError(
                "Entry must be exactly one sentence ending with a single period."
            )
        return text.encode("utf-8")


def parse_target_path(argv: list[str] | None = None) -> Path:
    """Read optional positional output path, defaulting to /output/entry.txt."""
    parser = argparse.ArgumentParser(
        description="Write the validated one-sentence key excuse as UTF-8."
    )
    parser.add_argument(
        "output_path",
        nargs="?",
        type=Path,
        default=Path("/output/entry.txt"),
        help="Destination file path (default: /output/entry.txt).",
    )
    return parser.parse_args(argv).output_path


def load_entry() -> CompetitionEntry:
    """Construct the finalized competition entry."""
    excuse = (
        "For 427 days you sawed packing tape with our brass teeth and dumped "
        "us in a mug of dead batteries; we threw the deadbolt, so pay the "
        "$185 locksmith: you're evicted."
    )
    return CompetitionEntry(line=excuse)


def emit_entry(destination: Path, payload: bytes) -> None:
    """Persist validated bytes to disk without appending a newline."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as handle:
        handle.write(payload)


def run(argv: list[str] | None = None) -> int:
    """Validate the embedded entry and write it to the requested path."""
    target = parse_target_path(argv)
    payload = load_entry().verify()
    emit_entry(target, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
