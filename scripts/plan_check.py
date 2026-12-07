"""Lint a plan document before anyone builds from it.

Reads a Markdown plan and checks for the things that kill plans:
no success criteria, vague wording, no verification step, no
rollback, steps written as questions, and no stated limits. Each
finding carries a rule id (PC001-PC006), a severity, and a line.

Exit codes: 0 = clean, 2 = findings, 1 = usage error.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

VAGUE_WORDS = (
    "maybe",
    "probably",
    "possibly",
    "somehow",
    "etc.",
    "and more",
    "and so on",
    "tbd",
)

HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$", re.MULTILINE)
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$", re.MULTILINE)


def headings(text: str) -> list[str]:
    return [m.group(1).strip().lower() for m in HEADING_RE.finditer(text)]


def has_section(text: str, *keywords: str) -> bool:
    names = headings(text)
    return any(any(k in name for k in keywords) for name in names)


def mentions(text: str, *keywords: str) -> bool:
    lowered = text.lower()
    return any(k in lowered for k in keywords)


def check_plan(text: str) -> list[dict]:
    findings: list[dict] = []

    if not has_section(text, "success", "acceptance", "definition of done", "done when"):
        findings.append(
            {
                "id": "PC001",
                "severity": "error",
                "line": 1,
                "message": "No success criteria: add a section that says when the plan is done.",
            }
        )

    if not has_section(text, "constraint", "limit", "out of scope", "non-goal", "non goal"):
        findings.append(
            {
                "id": "PC006",
                "severity": "warn",
                "line": 1,
                "message": "No constraints or out-of-scope section: state what the plan will not do.",
            }
        )

    if not mentions(text, "rollback", "contingency", "fallback", "revert"):
        findings.append(
            {
                "id": "PC004",
                "severity": "warn",
                "line": 1,
                "message": "No rollback or contingency: say what happens when a step fails.",
            }
        )

    if not mentions(text, "test", "verify", "verification", "check", "confirm"):
        findings.append(
            {
                "id": "PC003",
                "severity": "warn",
                "line": 1,
                "message": "No verification step: say how you will know each step worked.",
            }
        )

    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lowered = stripped.lower()
        for word in VAGUE_WORDS:
            if word in lowered:
                findings.append(
                    {
                        "id": "PC002",
                        "severity": "warn",
                        "line": number,
                        "message": f"Vague wording: {word!r} -- say exactly what happens.",
                    }
                )
                break
        item = LIST_ITEM_RE.match(stripped)
        if item and item.group(1).strip().endswith("?"):
            findings.append(
                {
                    "id": "PC005",
                    "severity": "warn",
                    "line": number,
                    "message": "A step is a question, not an action: decide it before building.",
                }
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="plan-check",
        description="Lint a Markdown plan before building from it.",
    )
    parser.add_argument("plan", help="path to the plan Markdown file")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    path = pathlib.Path(args.plan)
    if not path.is_file():
        print(f"plan-check: not a file: {args.plan}", file=sys.stderr)
        return 1
    findings = check_plan(path.read_text(errors="ignore"))

    if args.format == "json":
        print(json.dumps(findings, indent=2))
    else:
        for finding in findings:
            print(f"{finding['id']} [{finding['severity']}] line {finding['line']}: {finding['message']}")
        if findings:
            errors = sum(1 for f in findings if f["severity"] == "error")
            print(f"{len(findings)} finding(s), {errors} error(s)")
        else:
            print("Plan is clean.")
    return 2 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
