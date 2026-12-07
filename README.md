# agent-skill-plan-check

A portable agent skill for challenging a plan before anyone builds
from it. It lints the plan document for missing success criteria,
vague wording, no verification step, no rollback, steps written as
questions, and no stated limits, then asks the five questions that
kill bad plans. It works in Claude Code, Codex, and Gemini CLI as a
skill, and in ChatGPT or Gemini chat as a pasted playbook.

The step most people skip when they use AI well is the one between
"build this" and building: a plan that says what done means, what
will not happen, and what to do when a step fails.

## Install

```bash
git clone https://github.com/Gamttae/agent-skill-plan-check.git
```

Then copy the directory into your agent's skills folder (same `SKILL.md`
format works in all of them):

| Tool | Skills folder |
| --- | --- |
| Claude Code | `~/.claude/skills/plan-check` |
| Codex | `~/.codex/skills/plan-check` |
| Gemini CLI | `~/.gemini/skills/plan-check` |
| ChatGPT / Gemini chat | paste `SKILL.md` into a Custom GPT's or Gem's instructions, or attach it and say "follow this skill" |

`SKILL.md` at the repo root is the skill; `scripts/` holds its tool.

## Use the script directly

No Claude needed — the script is plain Python 3.9+, zero dependencies.

```bash
python scripts/plan_check.py plan.md
python scripts/plan_check.py plan.md --format json
```

It prints one line per finding (`PC001 [error] line 1: ...`) and a
summary. Exit codes: `0` clean, `2` findings, `1` usage error.

## The five questions

The linter catches what is missing. These catch what is wrong —
answer each in one line before building:

1. What breaks first?
2. What did you assume?
3. How will you know it worked?
4. What is the rollback?
5. What is out of scope?

If any answer is "I don't know", the plan is not ready.

## Development

Tests need pytest (`pip install pytest`); `python -m unittest` finds
0 tests because the suite is plain test functions, not unittest.TestCase classes.

```bash
python -m pytest          # 18 tests
```

## License

MIT
