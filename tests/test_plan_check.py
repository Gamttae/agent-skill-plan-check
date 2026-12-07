"""Tests for plan-check: every rule, positive and negative."""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from plan_check import check_plan  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"

CLEAN_PLAN = """# Build a quiz page

## Goal
A single HTML page with 5 questions.

## Constraints
No backend. No external fonts. Out of scope: user accounts.

## Steps
1. Write the questions in Markdown.
2. Generate the HTML and verify it opens in a browser.
3. Test the score calculation with the sample answers.

## Success criteria
- All 5 questions render.
- The score matches the sample answers.

## Rollback
If the page breaks, revert to the previous commit.
"""

MISSING_SUCCESS = """# Plan

## Steps
1. Do the thing and verify it works.
"""


def ids(findings):
    return sorted(f["id"] for f in findings)


def test_clean_plan_has_no_findings():
    assert check_plan(CLEAN_PLAN) == []


def test_missing_success_criteria_is_pc001_error():
    findings = check_plan(MISSING_SUCCESS)
    pc001 = [f for f in findings if f["id"] == "PC001"]
    assert len(pc001) == 1
    assert pc001[0]["severity"] == "error"


def test_missing_constraints_is_pc006():
    findings = check_plan("# Plan\n\n## Success criteria\n- Done.\n\n## Steps\n1. Test it.\n")
    assert "PC006" in ids(findings)


def test_missing_rollback_is_pc004():
    findings = check_plan("# Plan\n\n## Success criteria\n- Done.\n\n## Constraints\nNone.\n")
    assert "PC004" in ids(findings)


def test_missing_verification_is_pc003():
    findings = check_plan("# Plan\n\n## Success criteria\n- Done.\n\n## Constraints\nNone.\n\n## Rollback\nRevert.\n")
    assert "PC003" in ids(findings)


def test_vague_word_flagged_with_line(tmp_path):
    findings = check_plan("# Plan\n\nMaybe we add a search box etc.\n")
    pc002 = [f for f in findings if f["id"] == "PC002"]
    assert len(pc002) == 1
    assert pc002[0]["line"] == 3


def test_vague_words_each_checked():
    for word in ("probably", "possibly", "somehow", "and more", "and so on", "TBD"):
        findings = check_plan(f"# Plan\n\nDo the thing {word}.\n")
        assert "PC002" in ids(findings), word


def test_heading_not_flagged_as_vague():
    findings = check_plan("# Maybe later\n\n## Success criteria\n- Done.\n")
    assert "PC002" not in ids(findings)


def test_question_step_flagged_pc005():
    findings = check_plan("# Plan\n\n## Steps\n- Should we use SQLite?\n- Write the code and test it.\n")
    pc005 = [f for f in findings if f["id"] == "PC005"]
    assert len(pc005) == 1
    assert pc005[0]["line"] == 4


def test_numbered_question_step_flagged():
    findings = check_plan("# Plan\n\n1. Which framework?\n")
    assert "PC005" in ids(findings)


def test_acceptance_counts_as_success_criteria():
    findings = check_plan("# Plan\n\n## Acceptance\n- It works.\n\n## Steps\n1. Test it.\n")
    assert "PC001" not in ids(findings)


def test_out_of_scope_counts_as_constraints():
    findings = check_plan("# Plan\n\n## Out of scope\n- Accounts.\n\n## Success criteria\n- Done.\n")
    assert "PC006" not in ids(findings)


def test_fallback_counts_as_rollback():
    findings = check_plan("# Plan\n\n## Fallback\nUse the old page.\n")
    assert "PC004" not in ids(findings)


def test_verify_counts_as_verification():
    findings = check_plan("# Plan\n\n## Steps\n1. Verify the output.\n")
    assert "PC003" not in ids(findings)


def test_cli_clean_plan_exits_zero(tmp_path):
    plan = tmp_path / "plan.md"
    plan.write_text(CLEAN_PLAN)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "plan_check.py"), str(plan)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Plan is clean." in result.stdout


def test_cli_findings_exit_two(tmp_path):
    plan = tmp_path / "plan.md"
    plan.write_text(MISSING_SUCCESS)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "plan_check.py"), str(plan)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "PC001" in result.stdout


def test_cli_json_output(tmp_path):
    plan = tmp_path / "plan.md"
    plan.write_text(MISSING_SUCCESS)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "plan_check.py"), str(plan), "--format", "json"],
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    assert any(f["id"] == "PC001" for f in data)


def test_cli_missing_file_exits_one(tmp_path):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "plan_check.py"), str(tmp_path / "nope.md")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
