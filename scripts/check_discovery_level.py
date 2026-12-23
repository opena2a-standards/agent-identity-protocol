#!/usr/bin/env python3
"""Check that a discovery document shown in this repository declares a level it supports.

AIP-SPEC.md Section 10.1 lets an identity provider declare `conformanceLevel` 2 or higher in
its `/.well-known/aip` document only when three conditions hold: a `did:web` `providerDid`
whose DID Document resolves and holds the document's `publicKey`, every listed endpoint
served, and a complete authenticated Section 5.1 exchange with an isolated partner identity.
A document that declares Level 2 under a `did:aip` `providerDid`, as the reference provider's
captured document does, makes a claim that nothing behind it supports, and a reader who is
shown that document has to be told so where it is shown.

Part of the rule shows in the document itself, and unsupported() reads that part: the
`providerDid` method, the `publicKey` member and the `challenge` and `verify` endpoints.
Whether the DID Document resolves, the endpoints answer and a partner exchange was completed
is a question for the deployed provider, which this check does not call.

Four rules:

1. unsupported() reports each made-up document of UNSUPPORTED and passes SUPPORTED, so the
   rules below are read with a function that sees the fault.
2. AIP-SPEC.md Section 10.1 states the rule: one paragraph opening RULE_OPENING, which with
   the list under it states each of RULE.
3. The Section 10.1 sample is the target form, so unsupported() finds nothing in it, and the
   note under it on the reference provider states each of NOTE.
4. A section of FILES that shows, in a fenced json block, a discovery document unsupported()
   reports states each of CAUTION. A section runs from a heading to the next heading.

Run in CI by scripts/validate_examples.py. Also runs on its own:
    python3 scripts/check_discovery_level.py
python3 standard library only. Exit code 0 = the four rules hold.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from check_local_identity import sections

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
HEADING = "### 10.1 Well-Known Endpoint"
RULE_OPENING = "**Declared conformance level.**"
RULE = (
    "relying party MUST NOT treat it as evidence",
    "MUST NOT declare `conformanceLevel` 2 or higher unless",
    "`did:web` identifier",
    "/.well-known/did.json",
    "`publicKey`",
    "serves every endpoint",
    "complete authenticated challenge",
    "partner identity",
    "isolated",
    "authenticated as Section 5.4 specifies",
    "declares `conformanceLevel` 1",
)
NOTE_OPENING = "The sample shows the target form"
NOTE = ("declares `conformanceLevel` 2", "does not meet Level 2", "partner identity")
CAUTION = ("provider's own claim", "does not meet Level 2", "Section 10.1")

# Made-up documents. The first three are the fault: Level 2 declared with a `providerDid`
# outside `did:web`, without a `publicKey`, or without the endpoints of the Section 5.1
# exchange. The last two are supported as far as a document shows.
_ENDPOINTS = {"challenge": "/agents/{agentId}/challenge", "verify": "/agents/{agentId}/verify"}
_KEY = {"algorithm": "Ed25519", "publicKeyMultibase": "z6MkExampleKeyOfNoProvider"}
UNSUPPORTED = (
    {"providerDid": "did:aip:provider_example", "conformanceLevel": 2, "endpoints": _ENDPOINTS},
    {"providerDid": "did:web:idp.example", "conformanceLevel": 2, "endpoints": _ENDPOINTS},
    {"providerDid": "did:web:idp.example", "conformanceLevel": 3, "endpoints": {}, "publicKey": _KEY},
)
SUPPORTED = (
    {"providerDid": "did:aip:provider_example", "conformanceLevel": 1, "endpoints": _ENDPOINTS},
    {"providerDid": "did:web:idp.example", "conformanceLevel": 2, "endpoints": _ENDPOINTS, "publicKey": _KEY},
)


def unsupported(document: dict) -> list[str]:
    """Return why the document does not support the level it declares, as far as it shows.

    A document that declares Level 1 supports it. One that declares Level 2 or 3 needs a
    `did:web` `providerDid`, a `publicKey` and the `challenge` and `verify` endpoints.
    """
    level = document.get("conformanceLevel")
    if isinstance(level, bool) or level not in (1, 2, 3):
        return [f"`conformanceLevel` is {json.dumps(level)}, not 1, 2 or 3"]
    if level == 1:
        return []
    reasons = []
    provider = document.get("providerDid")
    if not (isinstance(provider, str) and re.fullmatch(r"did:web:[^:\s]+", provider)):
        reasons.append(f"`providerDid` {json.dumps(provider)} is not a provider's `did:web` identifier")
    key = document.get("publicKey")
    if not (isinstance(key, dict) and key.get("publicKeyMultibase")):
        reasons.append("it has no `publicKey`")
    endpoints = document.get("endpoints")
    missing = [name for name in ("challenge", "verify") if not (isinstance(endpoints, dict) and endpoints.get(name))]
    if missing:
        reasons.append(f"`endpoints` lists no {' or '.join(f'`{name}`' for name in missing)}")
    return [f"declares `conformanceLevel` {level}: {reason}" for reason in reasons]


def documents(lines: list[str]) -> list[dict]:
    """Return each discovery document a fenced json block among the lines holds.

    A discovery document is a JSON object with a `providerDid` and a `conformanceLevel`.
    """
    found = []
    block: list[str] | None = None
    for line in lines:
        if block is None:
            if line.strip() == "```json":
                block = []
        elif line.strip() == "```":
            try:
                value = json.loads("\n".join(block))
            except json.JSONDecodeError:
                value = None
            if isinstance(value, dict) and "providerDid" in value and "conformanceLevel" in value:
                found.append(value)
            block = None
        else:
            block.append(line)
    return found


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def fixture_problems() -> list[str]:
    """Return each made-up document unsupported() reads wrongly."""
    problems = [f"fixture {json.dumps(doc)} is not reported" for doc in UNSUPPORTED if not unsupported(doc)]
    problems += [f"fixture {json.dumps(doc)} is reported: {unsupported(doc)[0]}" for doc in SUPPORTED if unsupported(doc)]
    return problems


def spec_problems(spec: str) -> list[str]:
    """Return what Section 10.1 fails to state of the rule, its sample and its note."""
    lines = next((lines for heading, lines in sections(spec) if heading == HEADING), None)
    if lines is None:
        return [f"no section {HEADING!r}"]
    problems = []
    paragraphs = [paragraph for paragraph in re.split(r"\n\s*\n", "\n".join(lines)) if paragraph.strip()]

    opening = [index for index, paragraph in enumerate(paragraphs) if paragraph.startswith(RULE_OPENING)]
    if len(opening) != 1:
        problems.append(f"{HEADING!r} has {len(opening)} paragraphs opening {RULE_OPENING!r}, not 1")
    else:
        # The rule is its opening paragraph, the numbered list under it and the paragraph
        # after the list; it ends where the note on the sample starts.
        end = next(
            (index for index in range(opening[0] + 1, len(paragraphs)) if paragraphs[index].startswith(NOTE_OPENING)),
            len(paragraphs),
        )
        rule = flat(" ".join(paragraphs[opening[0]:end]))
        missing = [term for term in RULE if term not in rule]
        if missing:
            problems.append(f"the {RULE_OPENING!r} rule does not say: {', '.join(missing)}")

    samples = documents(lines)
    if len(samples) != 1:
        problems.append(f"{HEADING!r} shows {len(samples)} discovery documents, not 1")
    else:
        problems += [f"the {HEADING!r} sample {reason}" for reason in unsupported(samples[0])]

    notes = [flat(paragraph) for paragraph in paragraphs if paragraph.startswith(NOTE_OPENING)]
    if len(notes) != 1:
        problems.append(f"{HEADING!r} has {len(notes)} notes opening {NOTE_OPENING!r}, not 1")
    else:
        missing = [term for term in NOTE if term not in notes[0]]
        if missing:
            problems.append(f"the {NOTE_OPENING!r} note does not say: {', '.join(missing)}")
    return problems


def caution_problems(text: str) -> list[str]:
    """Return one problem for each section that shows an unsupported document without a CAUTION statement."""
    problems = []
    for heading, lines in sections(text):
        reasons = [reason for document in documents(lines) for reason in unsupported(document)]
        if not reasons:
            continue
        body = flat(" ".join(lines))
        missing = [term for term in CAUTION if term not in body]
        if missing:
            problems.append(
                f"{heading or 'the text before the first heading'!r} shows a discovery document that "
                f"{reasons[0]}, and does not say: {', '.join(missing)}"
            )
    return problems


def check() -> int:
    failures = 0
    problems = fixture_problems()
    for problem in problems:
        print(f"discovery level FAIL {problem}")
    failures += len(problems)
    if not problems:
        print(f"discovery level OK   {len(UNSUPPORTED)} unsupported and {len(SUPPORTED)} supported fixtures")
    for path in FILES:
        name = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"discovery level FAIL {name}: cannot read the file: {exc.strerror or exc}")
            failures += 1
            continue
        problems = spec_problems(text) if path == SPEC else []
        problems += caution_problems(text)
        for problem in problems:
            print(f"discovery level FAIL {name}: {problem}")
        failures += len(problems)
        if not problems:
            print(f"discovery level OK   {name}")
    return failures


if __name__ == "__main__":
    sys.exit(1 if check() else 0)
