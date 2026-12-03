"""Validate the one-line office joke in entry.txt and copy it byte-identical
to the output directory.

The entry must be valid UTF-8, exactly one line, 1-200 characters, not blank,
with no leading or trailing whitespace and no control characters. On success
the identical bytes are written to $MAKEFUN_OUTPUT_DIR/entry.txt (or /output
when the variable is unset) and a short ok line is printed. Exits 0 on
success, 1 with an error message on failure. Python standard library only.
"""

import os
import sys

MAX_CHARS = 200


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print("error: {0}".format(message), file=sys.stderr)
    sys.exit(1)


def validate(text):
    """Check the decoded entry against every gate of the bounty contract.

    Returns an error message string when a gate fails, or None when the
    entry is a valid single line within the 200-character limit.
    """
    if "\n" in text or "\r" in text:
        return "entry must be exactly one line (no newline characters)"
    if not text:
        return "entry is empty"
    if len(text) > MAX_CHARS:
        return "entry is {0} characters, over the {1}-character limit".format(len(text), MAX_CHARS)
    if text != text.strip():
        return "entry must not have leading or trailing whitespace"
    if text.strip() == "":
        return "entry must not be blank"
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        return "entry must not contain control characters"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "entry.txt")

    try:
        with open(source_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        fail("cannot read entry.txt: {0}".format(exc))

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("entry.txt is not valid UTF-8")

    problem = validate(text)
    if problem is not None:
        fail(problem)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "entry.txt")
        with open(output_path, "wb") as handle:
            handle.write(raw)
        with open(output_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("cannot write output entry.txt: {0}".format(exc))

    if written != raw:
        fail("written output does not match entry.txt")

    print("ok: entry.txt is {0} characters, one line".format(len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
