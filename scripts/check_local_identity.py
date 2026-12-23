#!/usr/bin/env python3
"""Check that a page which tells a reader to create a local identity says how it is stored.

AIP-SPEC.md Sections 3.3 and 12.1 require a private key to be encrypted at rest and
Section 3.3 gives each agent its own identity file. The published CLI does neither:
`opena2a-cli identity create` writes one identity.json per home directory, with the private
key in plain base64 under file mode 0600, and a run with a different `--name` in a home
directory that holds an identity returns that identity and creates no second one. Until the
CLI follows those sections, an identity it creates is fit for a demo and nothing else, and a
reader who is shown the command has to be told so where the command is shown.

A login is not what registration depends on either. `opena2a-cli` 0.10.13 registers an
identity with an identity provider when `identity create` is given `--server <url>` and
`--api-key <key>`, with no `opena2a login` before it, so a section that says what the command
does without a login and stops there tells the holder of an API key that the identity cannot
be registered.

Four rules, the last three read from the files in FILES:

1. registration_problems() reports each made-up section of LOGIN_ONLY and passes each of
   LOGIN_FREE, so rule 4 is read with a function that sees the fault.
2. A section that shows `opena2a-cli identity create` in a fenced block states each of
   CAUTION: that the key is not encrypted at rest, what a different `--name` does, and that
   the identity is a throwaway. A section runs from a heading to the next heading; a line
   in a fenced block is not a heading.
3. The reference implementation status note of AIP-SPEC.md Section 3.3 states each of
   STATUS: where the CLI's storage differs from that section, the different `--name` case
   included.
4. A section that shows the command in a fenced block and names `opena2a login` states each
   of REGISTRATION: the form of the command with `--server` and `--api-key`, and that it
   registers the identity without a login.

Run in CI by scripts/validate_examples.py. Also runs on its own:
    python3 scripts/check_local_identity.py
python3 standard library only. Exit code 0 = the four rules hold.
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
LOGIN = re.compile(r"\bopena2a login\b")
REGISTRATION = ("--server <url> --api-key <key>", "registers the identity", "without a login")

# Made-up sections. Each of LOGIN_ONLY is the fault: it shows the command and names
# `opena2a login` without the form that registers with an API key, the last of them with the
# form given and nothing said of what it does. Each of LOGIN_FREE names no login, shows no
# command, or states each of REGISTRATION.
_STEP = "## Pipeline\n\n```yaml\nrun: npx opena2a-cli identity create --name deploy-agent\n```\n\n"
LOGIN_ONLY = (
    _STEP + "Without `opena2a login`, the identity is not registered with an identity provider.\n",
    _STEP + "Run `opena2a login` first to register the identity.\n",
    _STEP + "Without `opena2a login`, the identity is not registered. The command also takes "
    "`--server <url> --api-key <key>`.\n",
)
LOGIN_FREE = (
    _STEP + "The identity is stored on the runner.\n",
    "## Pipeline\n\nWithout `opena2a login`, the identity is not registered.\n",
    _STEP + "With no `--server` option and without `opena2a login`, the identity is not "
    "registered. `identity create --name <name> --server <url> --api-key <key>` registers the "
    "identity without a login.\n",
)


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


def registration_problems(text: str) -> list[str]:
    """Return one problem for each section that shows the command, names `opena2a login` and
    lacks a REGISTRATION statement."""
    problems = []
    for heading, lines in sections(text):
        body = re.sub(r"\s+", " ", " ".join(lines))
        if not shows_command(lines) or not LOGIN.search(body):
            continue
        missing = [term for term in REGISTRATION if term not in body]
        if missing:
            problems.append(
                f"{heading or 'the text before the first heading'!r} shows `identity create`, "
                f"names `opena2a login` and does not say: {', '.join(missing)}"
            )
    return problems


def fixture_problems() -> list[str]:
    """Return each made-up section registration_problems() reads the wrong way."""
    problems = [
        f"registration_problems() passes LOGIN_ONLY[{index}]"
        for index, text in enumerate(LOGIN_ONLY)
        if not registration_problems(text)
    ]
    problems += [
        f"registration_problems() reports LOGIN_FREE[{index}]: {found[0]}"
        for index, text in enumerate(LOGIN_FREE)
        if (found := registration_problems(text))
    ]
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
    problems = fixture_problems()
    for problem in problems:
        print(f"local identity FAIL {problem}")
    failures += len(problems)
    if not problems:
        print(
            f"local identity OK   {len(LOGIN_ONLY)} login-only and {len(LOGIN_FREE)} login-free fixtures"
        )
    for path in FILES:
        name = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"local identity FAIL {name}: cannot read the file: {exc.strerror or exc}")
            failures += 1
            continue
        problems = caution_problems(text) + registration_problems(text)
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
