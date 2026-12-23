#!/usr/bin/env python3
"""Check that a page which tells a reader to create a local identity says how it is stored.

AIP-SPEC.md Sections 3.3 and 12.1 require a private key to be encrypted at rest and
Section 3.3 gives each agent its own identity file. The published CLI does neither:
`opena2a-cli identity create` writes one identity.json per home directory, with the private
key in plain base64 under file mode 0600, and a run with a different `--name` in a home
directory that holds an identity returns that identity and creates no second one. Until the
CLI follows those sections, an identity it creates is fit for a demo and nothing else, and a
reader who is shown the command has to be told so where the command is shown.

Two rules, read from the files in FILES:

1. A section that shows `opena2a-cli identity create` in a fenced block states each of
   CAUTION: that the key is not encrypted at rest, what a different `--name` does, and that
   the identity is a throwaway. A section runs from a heading to the next heading; a line
   in a fenced block is not a heading.
2. The reference implementation status note of AIP-SPEC.md Section 3.3 states each of
   STATUS: where the CLI's storage differs from that section, the different `--name` case
   included.

Run in CI by scripts/validate_examples.py. Also runs on its own:
    python3 scripts/check_local_identity.py
python3 standard library only. Exit code 0 = both rules hold.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "AIP-SPEC.md"
FILES = [
    ROOT / name
    for name in (
        "AIP-SPEC.md",
        "README.md",
        "docs/specification-notes.md",
        "docs/interoperability.md",
        "docs/naming-and-prior-art.md",
        "docs/use-cases.md",
    )
]
COMMAND = re.compile(r"\bopena2a-cli\s+identity\s+create\b")
CAUTION = ("not encrypted at rest", "different `--name`", "throwaway")
STATUS_HEADING = "### 3.3 Identity File Format"
STATUS_OPENING = "> **Reference implementation status"
STATUS = ("identity.json", "secretKey", "0600", "not encrypted at rest", "different `--name`")


def sections(text: str) -> list[tuple[str, list[str]]]:
    """Return each section as (heading line, the lines under it), in order.

    The text before the first heading is a section with an empty heading. A line in a fenced
    block is not a heading.
    """
    found: list[tuple[str, list[str]]] = [("", [])]
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and re.match(r"#{1,6} ", line):
            found.append((line.strip(), []))
            continue
        found[-1][1].append(line)
    return found


def shows_command(lines: list[str]) -> bool:
    """Return whether a fenced block among the lines holds the identity create command."""
    fenced = False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced and COMMAND.search(line):
            return True
    return False


def caution_problems(text: str) -> list[str]:
    """Return one problem for each section that shows the command without a CAUTION statement."""
    problems = []
    for heading, lines in sections(text):
        if not shows_command(lines):
            continue
        body = re.sub(r"\s+", " ", " ".join(lines))
        missing = [term for term in CAUTION if term not in body]
        if missing:
            problems.append(
                f"{heading or 'the text before the first heading'!r} shows `identity create` "
                f"and does not say: {', '.join(missing)}"
            )
    return problems


def status_problems(spec: str) -> list[str]:
    """Return what the Section 3.3 status note fails to state, or that the note is missing."""
    lines = next((lines for heading, lines in sections(spec) if heading == STATUS_HEADING), None)
    if lines is None:
        return [f"no section {STATUS_HEADING!r}"]
    notes = [
        re.sub(r"\s+", " ", paragraph).strip()
        for paragraph in re.split(r"\n\s*\n", "\n".join(lines))
        if paragraph.strip().startswith(STATUS_OPENING)
    ]
    if len(notes) != 1:
        return [f"{STATUS_HEADING!r} has {len(notes)} reference implementation status notes, not 1"]
    missing = [term for term in STATUS if term not in notes[0]]
    return [f"the {STATUS_HEADING!r} status note does not say: {', '.join(missing)}"] if missing else []


def check() -> int:
    failures = 0
    for path in FILES:
        name = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"local identity FAIL {name}: cannot read the file: {exc.strerror or exc}")
            failures += 1
            continue
        problems = caution_problems(text)
        if path == SPEC:
            problems += status_problems(text)
        for problem in problems:
            print(f"local identity FAIL {name}: {problem}")
        failures += len(problems)
        if not problems:
            print(f"local identity OK   {name}")
    return failures


if __name__ == "__main__":
    sys.exit(1 if check() else 0)
