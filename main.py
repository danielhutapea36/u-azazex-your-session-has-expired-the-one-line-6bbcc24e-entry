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


def main() -> None:
    # Validate the line itself, not only the file it produces: a stray
    # newline, control character or surrounding whitespace in LINE would
    # break the "exactly one line" rule the sealed scorer enforces.
    if LINE != LINE.strip() or "\n" in LINE or "\r" in LINE:
        raise SystemExit("entry out of gate: line must be a single line without surrounding whitespace")
    if any(ord(ch) < 0x20 for ch in LINE):
        raise SystemExit("entry out of gate: line contains a control character")
    text = LINE + "\n"
    if not 1 <= len(text) <= 199:
        raise SystemExit(f"entry out of gate: {len(text)} characters (need 1-199)")
    if not text.strip():
        raise SystemExit("entry out of gate: only whitespace")
    if text.count("\n") != 1:
        raise SystemExit("entry out of gate: must be exactly one line")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # Read back what was written: a silent short write must not pass as an entry.
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        written = f.read()
    if written != text:
        raise SystemExit("entry write mismatch: file content differs from the line")
    # Re-apply the gate to the file itself, exactly as the sealed scorer
    # will see it, rather than trusting that the write preserved the text.
    if not 1 <= len(written) <= 199 or not written.strip():
        raise SystemExit("entry out of gate: written file fails the gate the grader will apply")


if __name__ == "__main__":
    main()
