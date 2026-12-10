#!/usr/bin/env python3
"""Your Session Has Expired: The One-Line Version That Hurts — program/v1 entry.

A deterministic program: it writes exactly one line to /output/entry.txt —
the "your session has expired, please log in again" notice, rewritten as
funny and as painful as possible. No randomness, no wall-clock, no network,
no environment reads. Two runs produce byte-identical output.

The line is 126 characters (127 with the trailing newline), inside the
gate's 1-199 character window. main() enforces that window before writing:
an out-of-gate line exits non-zero instead of producing an entry the grader
would reject unseen.

The joke: the session died mid-sentence and took three hours of unsaved
work with it — and the punchline lands on the last words, the "remember me"
checkbox that promised to remember and did not.
"""

import os

LINE = "Your session expired while you were typing \u2014 three hours of unsaved work, gone. Log in again. The 'remember me' box was lying."

OUTPUT_PATH = "/output/entry.txt"

# Gate bounds for this competition (program/v1, RULES.txt): the entry file
# must be a single line of 1-199 characters, trailing newline included —
# the sealed scorer counts the newline as part of the file.
MIN_CHARS = 1
MAX_CHARS = 199


def _check_single_line(line: str) -> None:
    """Reject a line that is not exactly one line of visible text.

    Surrounding whitespace would make the file start or end with a blank
    line, and an embedded newline or carriage return would split the entry
    into two lines — both break the "exactly one line" rule the scorer
    enforces.
    """
    if line != line.strip():
        raise SystemExit("entry out of gate: line must not have surrounding whitespace")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry out of gate: line must not contain a newline")
    if not line:
        raise SystemExit("entry out of gate: line must not be empty")


def _check_no_control_chars(line: str) -> None:
    """Reject any control character: the scorer reads the file as text."""
    if any(ord(ch) < 0x20 for ch in line):
        raise SystemExit("entry out of gate: line contains a control character")


def _check_length(text: str) -> None:
    """Enforce the 1-199 character gate on the exact text the scorer sees."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise SystemExit(
            f"entry out of gate: {len(text)} characters (need {MIN_CHARS}-{MAX_CHARS})"
        )


def validate(line: str) -> str:
    """Run every gate check on a candidate line; return the file text.

    Returns the exact bytes to write: the line plus one trailing newline.
    Raises SystemExit on the first failing check so a bad line never
    reaches the output file.
    """
    _check_single_line(line)
    _check_no_control_chars(line)
    text = line + "\n"
    _check_length(text)
    if text.count("\n") != 1:
        raise SystemExit("entry out of gate: must be exactly one line")
    if not text.strip():
        raise SystemExit("entry out of gate: only whitespace")
    return text


def write_entry(text: str) -> str:
    """Write text to OUTPUT_PATH and read it back; return what was read.

    The read-back catches a silent short write: if the file on disk does
    not match the validated text byte for byte, the entry is rejected
    instead of passing as a truncated line.
    """
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        written = f.read()
    if written != text:
        raise SystemExit("entry write mismatch: file content differs from the line")
    return written


def verify_written(written: str, expected: str) -> None:
    """Re-apply the gate to the file exactly as the sealed scorer sees it.

    The written bytes are checked against both the validated text and the
    1-199 character gate, instead of trusting that the write preserved the
    text. A mismatch here means the entry on disk is not the entry that
    was validated, so the run fails loudly rather than submitting a file
    the grader would reject.
    """
    if written != expected:
        raise SystemExit("entry write mismatch: file content differs from the line")
    _check_length(written)
    if not written.strip() or written.count("\n") != 1:
        raise SystemExit("entry out of gate: written file fails the gate the grader will apply")


def main() -> None:
    """Validate the line, write it, and verify the file on disk."""
    text = validate(LINE)
    written = write_entry(text)
    verify_written(written, text)


if __name__ == "__main__":
    main()
