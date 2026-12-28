# everycase-claude-code Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Claude Code skill that systematically lists the cases that can happen in a situation, says how complete the list is, and gives no solutions.

**Architecture:** `SKILL.md` guides the agent through framing, interviewing, finding missing events and presenting. A Python script lists and checks combinations for the finite part. The evaluation lives outside the skill folder, so people who install the skill do not download it.

**Tech Stack:** Markdown, Python 3.10+ standard library, `unittest`; `claude -p`, `codex exec` and `agy` for the evaluation.

**Spec:** [design.md](design.md)

## Global Constraints

- Skill name and folder name: `everycase-claude-code`.
- Everything in the repo is in English. The skill answers in the user's language.
- No third-party packages.
- `description` at most 1,024 characters; `SKILL.md` under 500 lines, aiming for about 150.
- No solutions or advice. Probabilities off by default.
- The repo stays private until its owner decides otherwise.
- Commits use a GitHub noreply address, configured for this repo only.

## Review Focus

1. A misspelt field (`exclusion` for `exclusions`) must be an error, not a silently ignored rule.
2. Two variables with the same name in the JSON must be an error; Python would keep only the last.
3. Text outside the Windows code page, and input starting with a byte order mark, must work.
4. A huge number of combinations must be refused before any are generated.
5. An excluded case in the middle of a group must prevent `*`.

## File Structure

| File | Responsibility |
|---|---|
| `skills/everycase-claude-code/SKILL.md` | Instructions for the agent |
| `skills/everycase-claude-code/references/enumerate.md` | Script input format, read only when needed |
| `skills/everycase-claude-code/scripts/enumerate_cases.py` | List, exclude and group combinations |
| `tests/` | Tests for the script, the skill file and the scoring |
| `evals/cases.json` | Problems, hidden facts, answers |
| `evals/run.py` | Runs both arms, judges, prints the table |
| `evals/RESULTS.md` | The real results, including a loss |
| `README.md` | What it does, how to install it, its limits |

---

### Task 1: Enumeration script

**Interfaces - Produces:** `enumerate_cases(spec: dict) -> dict`, `class SpecError(ValueError)`, and `main() -> int`, which reads JSON from stdin, writes JSON to stdout, and on bad input writes `{"error": ...}` to stderr and returns 2.

- [x] Write failing tests: counts, a round trip against an independent enumeration, `*` only when every value is present, a hole in a group, three-way and overlapping exclusions, empty groups, equal labels, unmatched cases, `UNSAT`, limits, rejected input, UTF-8 and duplicate keys on the command line.
- [x] Write the script; all tests pass.
- [x] Review by both models. No silently wrong list was found. Fixed: a crash on broken characters, unclear overlap errors, slowness with thousands of values, and a blind spot in the round-trip test.

### Task 2: Problems and plain-Claude baseline

Done before the skill so that the answers cannot be shaped by it.

- [x] Write 4 closed problems; check their answers by a separate brute force in the tests.
- [x] Have both models write 6 open problems with hidden facts and 5 sourced key cases each, kept from the skill's author.
- [x] Have the models check each other's keys and sources.
- [x] Write `run.py` with tests for `score_closed`. Two messages per conversation; only facts that were asked for are revealed; both arms get the same tools; two blind judges.
- [x] Pilot: one plain run per open problem, keep the 4 hardest, lock them in a commit.
- [x] Baseline: 3 fresh runs per open problem, 1 per closed problem.

### Task 3: SKILL.md

- [x] Write failing tests: frontmatter, length, the example runs, links exist, no eval text in the skill.
- [x] Write `SKILL.md`; try it on two problems outside the set.
- [x] Review by both models, revise, and freeze it before the comparison.

### Task 4: Comparison and decision

- [x] Run the skill arm, then `grade`.
- [x] Read every key case judged missing and every case judged bad, plus 10 random hits.
- [x] Apply the pass conditions in design.md. A closed problem that comes out wrong is run twice more and counts as wrong if at least 2 of 3 runs are.
- [x] Test triggering with 5 prompts that should call the skill and 5 that should not.
- [x] Write `RESULTS.md` with numbers, cost, model, date and the limits of a small sample.
- [x] If it passes, write `README.md`. Round 1 failed, the skill was changed, and round 2 used new problems; it met three of
  the four conditions and missed the last by 0.01 percentage points. The owner accepted this on 2026-12-28.

If it does not pass: stop, record why, and tell the owner. Do not lower the bar or patch the skill to fit this set.

## Before going public (the owner decides)

- [x] Task 4 passes, or the owner accepts the result.
- [x] Install from the repo into a clean folder and run a real problem.
- [x] Scan the git history for real email addresses, keys and personal paths.
- [x] Choose a license: MIT.
- [ ] Decide whether claude.ai needs a different name.
