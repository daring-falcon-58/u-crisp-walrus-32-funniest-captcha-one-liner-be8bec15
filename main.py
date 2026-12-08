#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner — make.fun entry.

Writes one line, the funniest line a CAPTCHA challenge could say to a human
proving they are not a robot, to $MAKEFUN_OUTPUT_DIR/entry.txt (falling back
to /output/entry.txt).

The line (61 characters, 61 bytes, no trailing newline):
    Please click the checkbox to continue. Slowly. Like a mammal.

Chosen from 36 candidates scored 0-5 against each of the five published judge
criteria (see candidates.md in the work dir; full table and notes there).
Winner scored 24/25; six runner-ups scored 22/25. No live-judge A/B was run:
the shared OpenRouter key returns HTTP 402, so selection is structured manual
scoring against the published brief — stated honestly in README.md, with no
judge numbers claimed.

Why this line: it IS the CAPTCHA speaking to the human (criterion 1) — fake
polite ("Please"), suspicious (you clicked too fast to be trusted), faintly
smug — and the sting lands in the very last word, "mammal", reducing the
human to a slow, clumsy animal. No traffic-light grid, no bus, no crosswalk:
the joke is the machine judging your species.

Deterministic, no network, no randomness: two runs produce byte-identical
output. See README.md for the methodology.
"""

import hashlib
import os
import re

ENTRY = "Please click the checkbox to continue. Slowly. Like a mammal."

# sha256 of ENTRY encoded as UTF-8 (61 bytes, no trailing newline). The
# write-back check below recomputes the digest of the bytes on disk and
# compares it to this value, so even a silent one-byte change fails loudly.

EXPECTED_SHA256 = "366afffa51ef58d38c6411f9a74d0c1aa41533cb9862eea5a207028736d5ef33"

# The competition gate is 1-200 characters, one line, not only whitespace.
# The brief's own constraints, enforced here at import time so a bad edit
# fails loudly instead of silently writing an entry the grader rejects.
MAX_CHARS = 200
MAX_SENTENCES = 3
BANNED_PATTERNS = (
    re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"),  # control characters
    re.compile(r"https?://"),                        # links: the line stands alone
    re.compile(r"[*#`_~]"),                         # markdown formatting
    re.compile(r"\[[^\]]*\]"),                      # stage directions like [sighs]
)


def validate(entry: str) -> None:
    """Reject any entry that breaks the brief's constraints, with a clear error."""
    if not entry or not entry.strip():
        raise ValueError("entry is empty or only whitespace: gate needs 1-200 characters")
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, outside the 1-{MAX_CHARS} gate"
        )
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be one line: it contains a newline")
    sentences = [s for s in re.split(r"[.!?]+", entry) if s.strip()]
    if len(sentences) > MAX_SENTENCES:
        raise ValueError(
            f"entry has {len(sentences)} sentences, over the {MAX_SENTENCES} cap"
        )
    for pattern in BANNED_PATTERNS:
        match = pattern.search(entry)
        if match:
            raise ValueError(
                f"entry contains a banned pattern {pattern.pattern!r}: {match.group(0)!r}"
            )


validate(ENTRY)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Verify the write: read the file back, compare bytes, then compare the
    # sha256 digest of the read-back bytes against the expected digest, so a
    # partial write, encoding surprise, or one-byte corruption fails loudly
    # instead of submitting a corrupted entry.
    written = open(path, "rb").read()
    if written != ENTRY.encode("utf-8"):
        raise OSError(f"entry.txt at {path} does not match the entry")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise OSError(
            f"entry.txt sha256 {digest} != expected {EXPECTED_SHA256}"
        )


if __name__ == "__main__":
    main()
