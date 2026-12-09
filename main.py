#!/usr/bin/env python3
"""Describe Your Cat in One Line — make.fun entry.

Writes one line describing the street cat that adopted our porch to
/output/entry.txt.

The line carries one exact, unmistakable detail — the nightly slipper
theft, returned by the gate at 4 a.m. — plus the cat's looks (orange),
its beat (our porch), and a joke only this cat could wear.

Standard library only. Deterministic. No network, no secrets, no input.

``python3 main.py --check`` validates the line against the entry gate
(1-200 chars, single line, valid UTF-8) without writing any file.
"""

import os
import sys

# The entry: one line describing the cat.
LINE = (
    "The orange street cat on our porch steals one slipper a night and "
    "leaves it by the gate at 4 a.m., like rent paid in the wrong currency."
)


def candidate_paths():
    """Output locations, in preference order."""
    paths = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(os.path.join(env_dir, "entry.txt"))
    paths.append("/output/entry.txt")
    paths.append(os.path.join(os.getcwd(), "out", "entry.txt"))
    return paths


def validate(line):
    """Check the line against the entry gate.

    Returns None on pass, or an error message on fail. Pure: writes
    nothing and never touches the filesystem.
    """
    if not (1 <= len(line) <= 200):
        return f"entry line is {len(line)} chars, must be 1-200"
    if "\n" in line or "\r" in line:
        return "entry line must be a single line"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return "entry line is not valid UTF-8"
    return None


def check():
    """Validate the line against the entry gate without writing a file."""
    line = LINE.strip()
    error = validate(line)
    if error is not None:
        print(f"gate failed: {error}", file=sys.stderr)
        return 1
    print(
        f"gate ok: {len(line)} chars, single line, valid UTF-8 "
        f"(limit 1-200 chars)"
    )
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        return check()
    line = LINE.strip()
    error = validate(line)
    if error is not None:
        print(error, file=sys.stderr)
        return 1

    data = (line + "\n").encode("utf-8")
    last_error = None
    for path in candidate_paths():
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            # Read back what was written: a silent partial write must not
            # pass as a valid entry.
            with open(path, "rb") as f:
                written = f.read().decode("utf-8").rstrip("\n")
            if written != line:
                print(f"read-back mismatch at {path}", file=sys.stderr)
                return 1
            print(f"wrote {len(line)} chars to {path} (read-back verified)")
            return 0
        except (OSError, UnicodeDecodeError) as exc:
            last_error = exc
    print(f"could not write entry.txt: {last_error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
