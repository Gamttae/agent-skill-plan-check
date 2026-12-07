---
name: plan-check
description: Challenge a plan before anyone builds from it. Lint the plan document for missing success criteria, vague wording, no verification step, no rollback, steps written as questions, and no stated limits, then ask the five questions that kill bad plans. Works in Claude Code, Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini chat as a pasted playbook. Use when someone says "build this" and there is no plan yet, before a big change, or when a plan keeps failing in the middle.
---

# Plan check

The step most people skip when they use AI well is the one between
"build this" and building: a plan that says what done means, what
will not happen, and what to do when a step fails. This skill is
that step. It does not write the plan for you -- it challenges the
plan you have until it can survive contact with reality.

## When to use it

- Someone says "build this" and there is no plan yet.
- Before a big change, a migration, or a release.
- When a plan keeps failing in the middle.
- When you catch yourself (or the agent) building before thinking.

## How it works

### 1. Write the plan, short

One page, six sections. Copy this template and fill it in:

```markdown
# <what you are building>

## Goal
One sentence: what exists when this is done.

## Constraints
What you will not do. Budget, time, tools, out of scope.

## Steps
1. First concrete action.
2. Next concrete action.

## Success criteria
- How you will know it is done. Numbers, not adjectives.

## Verification
How you will check each step worked.

## Rollback
What you do when a step fails.
```

### 2. Lint it

```bash
python scripts/plan_check.py plan.md
```

The linter checks six rules:

| Rule | What it catches | Severity |
| --- | --- | --- |
| PC001 | No success criteria section | error |
| PC002 | Vague wording: maybe, probably, possibly, somehow, etc., and more, and so on, TBD | warn |
| PC003 | No verification step anywhere | warn |
| PC004 | No rollback or contingency | warn |
| PC005 | A step written as a question | warn |
| PC006 | No constraints or out-of-scope section | warn |

Exit codes: `0` clean, `2` findings, `1` usage error.
`--format json` prints the findings as JSON.

### 3. Answer the five questions

The linter catches what is missing. These questions catch what is
wrong. Answer each in one line before building:

1. **What breaks first?** Name the riskiest step, not the hardest one.
2. **What did you assume?** List every fact the plan treats as true
   without checking it.
3. **How will you know it worked?** One observable check per step.
4. **What is the rollback?** The exact undo for the riskiest step.
5. **What is out of scope?** The one thing you will be tempted to
   add mid-way, and will not.

If any answer is "I don't know", the plan is not ready. Fix the
plan, not the build.

### 4. Re-lint, then build

```bash
python scripts/plan_check.py plan.md
```

Build only when the linter is clean and the five questions have
answers. A plan that survives this check is short, concrete, and
checkable -- and the build that follows it is usually boring, which
is the point.

## Rules

- Never build from a plan with a PC001 error. "Done" has to mean
  something checkable.
- Never fix a vague word by deleting it. Replace it with the exact
  thing that happens.
- A question in the steps is a decision that has not been made.
  Make it before building, not during.
- Do not lint someone else's plan and call it reviewed. The five
  questions need a human (or the agent) to actually answer them.
- If the plan is longer than a page, it is not a plan, it is a
  document. Cut it until the six sections fit on one page.

## Scripts

- `scripts/plan_check.py` -- stdlib-only plan linter, rules
  PC001-PC006, `--format json`, exit `0`/`2`/`1`.

Runs on Python 3.9+ with no dependencies. Tests live in `tests/`
and use pytest.

## Using this skill outside Claude Code

The skill is plain Markdown plus one standalone script, so it works
anywhere:

- **Claude Code:** copy this directory to `~/.claude/skills/plan-check/`
- **Codex:** copy it to `~/.codex/skills/plan-check/`
- **Gemini CLI:** copy it to `~/.gemini/skills/plan-check/`
- **ChatGPT / Gemini chat:** paste this file into a Custom GPT's or a
  Gem's instructions (or attach it and say "follow this skill"), then
  run the script in a terminal.
