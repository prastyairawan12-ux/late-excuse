#!/usr/bin/env python3
"""late-excuse: write the funniest one-sentence late excuse to /output/entry.txt."""

import hashlib
import os
import sys

ENTRY = "Sorry I am late \u2014 my GPS took me to a parallel universe where the meeting started an hour earlier, and I had to argue my way back."

# Expected sha256 of /output/entry.txt (UTF-8 bytes of ENTRY, no trailing newline).
EXPECTED_SHA256 = "9f7b0fb88a9a7167bc0765b3f405bd4f09fcbb31427979de59586d95cb4acae2"

MIN_CHARS = 1
MAX_CHARS = 199


def main() -> None:
    text = ENTRY

    # Length guard: gate is 1-199 chars. Check the raw text, the stripped
    # text, and the encoded bytes (all must be in range / non-empty, and the
    # text must not gain or lose chars through whitespace handling).
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        print(f"FAIL: entry is {len(text)} chars, must be {MIN_CHARS}-{MAX_CHARS}", file=sys.stderr)
        sys.exit(1)
    if len(text.strip()) != len(text):
        print("FAIL: entry must not have leading/trailing whitespace", file=sys.stderr)
        sys.exit(1)
    if "\n" in text or "\r" in text:
        print("FAIL: entry must be a single line with no newline", file=sys.stderr)
        sys.exit(1)

    # Pre-write integrity check: the entry bytes must hash to the known value
    # before anything is written, so a typo can never reach /output.
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != EXPECTED_SHA256:
        print("FAIL: entry sha256 does not match EXPECTED_SHA256", file=sys.stderr)
        sys.exit(1)

    # Sentence guard: exactly 1 sentence (one terminal period, at the end).
    if text.count(".") != 1 or not text.rstrip().endswith("."):
        print("FAIL: entry must be exactly 1 sentence", file=sys.stderr)
        sys.exit(1)

    if not text.strip():
        print("FAIL: entry must not be only whitespace", file=sys.stderr)
        sys.exit(1)

    os.makedirs("/output", exist_ok=True)
    out_path = "/output/entry.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)

    # Verify after write: read back and compare byte-for-byte, and confirm
    # the file's sha256 matches EXPECTED_SHA256 with no trailing newline.
    with open(out_path, "rb") as f:
        written = f.read()
    expected = text.encode("utf-8")
    if written != expected:
        print("FAIL: /output/entry.txt does not match the entry byte-for-byte", file=sys.stderr)
        sys.exit(1)
    if written.endswith(b"\n") or written.endswith(b"\r"):
        print("FAIL: /output/entry.txt must not end with a newline", file=sys.stderr)
        sys.exit(1)
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("FAIL: /output/entry.txt sha256 does not match EXPECTED_SHA256", file=sys.stderr)
        sys.exit(1)

    print(f"OK: wrote {len(text)} chars to {out_path} (sha256 {EXPECTED_SHA256})")


if __name__ == "__main__":
    main()
