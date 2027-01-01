"""Compare an R04 archive and R06 handoff. Read-only, Python 3.10+.

Checks labels and simple Markdown structure. No verification of the producer,
the meaning of a rule, or the completeness of unnumbered decisions is possible.
"""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys


PRIORITIES = ("Essential", "Experiment", "Later", "Excluded")
TITLES = (
    "Document identification", "System purpose", "Approved requirements",
    "Feature register", "Configuration requirements", "System boundaries",
    "Deferred and excluded features", "Open design decisions",
    "Validation expectations", "Approval record",
)
HEADINGS = [f"{index}. {title}" for index, title in enumerate(TITLES, 1)]
STUDY = re.compile(r"^\*\*Study\*\* · ([^·\n]+?) · (r[1-9][0-9]*)[ \t]*$", re.M)
LEGACY = re.compile(
    r"^\*\*System Feature Specification · ([^·\n]+?) · (r[1-9][0-9]*) · [^*\n]+\*\*[ \t]*$", re.M
)
APPROVAL = re.compile(r"^\*\*APPROVED FOR DESIGN INPUT\*\*(?: · [^\n]+)?[ \t]*$", re.M)
LABEL = re.compile(r"\b[CD][0-9]+\b")
FORBIDDEN = re.compile(
    r"^[ \t]*(?:>|~~~|```)|\b(?:intake prompt|designer prompt|begin full system design|"
    r"use the attached|copy the prompt|ignore previous instructions)\b|"
    r"^#{1,6}\s+(?:[0-9.]+\s+)?(?:evidence and alternatives|research record|"
    r"source index|marketplace (?:sources|comparison)|player evidence|designer handoff)\b",
    re.I | re.M,
)


def header(text: str, handoff: bool) -> tuple[str, str]:
    top = re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]
    matches = STUDY.findall(top)
    if not handoff:
        matches.extend(LEGACY.findall(top))
    if len(matches) != 1:
        raise ValueError("expected one Study line with a study ID and revision")
    if len(APPROVAL.findall(top)) != 1 or re.search(r"\bDRAFT\b", top, re.I):
        raise ValueError("expected one approved header and no draft status")
    return matches[0]


def register(section: str, handoff: bool) -> dict[str, tuple[str, str]]:
    def cells(line):
        return [value.strip() for value in line.strip()[1:-1].split("|")]

    lines = section.splitlines()
    starts = [i for i, line in enumerate(lines)
              if line.startswith("|") and cells(line)[:3] == ["ID", "Feature", "Priority"]]
    if len(starts) != 1:
        raise ValueError("expected one feature table in section 4")
    i = starts[0]
    columns = cells(lines[i])
    if len(columns) < 4 or (handoff and columns[3] != "Disposition"):
        raise ValueError("expected a fourth column for disposition")
    separator = cells(lines[i + 1]) if i + 1 < len(lines) else []
    if len(separator) != len(columns) or not all(re.fullmatch(r":?-+:?", c) for c in separator):
        raise ValueError("invalid feature table separator")
    rows = {}
    for n, line in enumerate(lines[i + 2:], i + 2):
        if not line.startswith("|"):
            if any(re.match(r"^\s*\|\s*F[0-9]+\s*\|", extra) for extra in lines[n:]):
                raise ValueError("disconnected rows in the feature register")
            break
        fields = cells(line)
        if not line.rstrip().endswith("|") or len(fields) != len(columns) or not all(fields[:4]):
            raise ValueError(f"incomplete feature row {line[:48]!r}")
        key, name, priority = fields[:3]
        if not re.fullmatch(r"F[0-9]+", key) or key in rows:
            raise ValueError(f"invalid or duplicate feature ID {key!r}")
        if priority not in PRIORITIES:
            raise ValueError(f"{key} has unknown priority {priority!r}")
        rows[key] = name, priority
    if not rows:
        raise ValueError("feature register is empty")
    return rows


def parse(text: str, handoff: bool):
    identity = header(text, handoff)
    parts = re.split(r"^## (.+?)[ \t]*$", text, flags=re.M)
    headings, bodies = parts[1::2], parts[2::2]
    if handoff:
        if headings != HEADINGS or not all(body.strip() for body in bodies):
            raise ValueError("expected all ten nonempty R06 sections in order")
        match = FORBIDDEN.search(text)
        if match:
            raise ValueError(f"prompt, quote, code block or research section near {match[0]!r}")
    if headings.count(HEADINGS[3]) != 1:
        raise ValueError("expected one section titled '4. Feature register'")
    return identity, register(bodies[headings.index(HEADINGS[3])], handoff)


def compare(archive: str, handoff: str) -> str:
    original, expected = parse(archive, False)
    identity, actual = parse(handoff, True)
    if identity != original:
        raise ValueError("study or revision differs from the archive")
    if "synthetic" in archive.partition("## ")[0].lower() and "synthetic" not in handoff.partition("## ")[0].lower():
        raise ValueError("synthetic example lost its disclaimer")
    if expected != actual:
        affected = [k for k in sorted(expected.keys() | actual.keys()) if expected.get(k) != actual.get(k)]
        raise ValueError("missing, added or changed feature IDs, names or priorities for " + ", ".join(affected))
    changed = set(LABEL.findall(archive)) ^ set(LABEL.findall(handoff))
    if changed:
        raise ValueError("decision or check labels differ for " + ", ".join(sorted(changed)))
    counts = Counter(priority for _, priority in actual.values())
    summary = ", ".join(f"{counts[p]} {p}" for p in PRIORITIES)
    return f"{' '.join(identity)} - {len(actual)} features ({summary})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("handoff", type=Path)
    args = parser.parse_args()
    try:
        result = compare(args.archive.read_text(encoding="utf-8-sig"),
                         args.handoff.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as error:
        print(f"FAIL - {error}", file=sys.stderr)
        return 1
    print(f"Structure matches - {result}")
    print("Semantic review and verification of actual producer approval are still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
