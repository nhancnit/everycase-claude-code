# Design: `everycase-claude-code`

Status: approved 2026-12-27, updated 2026-12-28 with what the build and its reviews showed.

The name works in Claude Code. claude.ai and the Skills API reject names containing "claude"; to upload it there,
change the name in `SKILL.md` and the folder name.

## Purpose

From the context of a problem in any field, list the cases that can happen, and say honestly how complete the list is.

- **Does:** interview, research, find missing variables, list, state the limits.
- **Does not:** give solutions or advice, choose an option, predict the most likely outcome.
- **Has failed if:** it claims completeness it does not have, or the list is unreadable.

## Approaches considered

| Approach | Gains | Costs |
|---|---|---|
| `SKILL.md` only | Simplest | No checked count for large closed problems |
| **`SKILL.md` + one small script (chosen)** | The finite part can be verified | Needs Python when the script is used |
| Several agents, probabilities, simulation | Looks powerful | Many tokens; guessed inputs give guessed outputs |

## How it works

1. **Frame.** Decide what makes two situations different cases and at what moment to look. Classify on two axes: closed or
   open, and shape (table, tree, ranges). Anything carried out by people is open, including how a contract plays out.
2. **Interview.** Up to 3 questions before listing, the most influential first, normally at most 2 rounds. Skipped if the
   conversation already answers them. Unknowns become branches or named gaps.
3. **Find what is missing.** Draft along the timeline, then test the draft against real incidents found on the web: an
   incident the draft cannot describe shows a missing kind of event. Stop when two different searches or angles add nothing.
4. **List.** Concrete cases only. Nothing is dropped for being unlikely.
5. **Answer.** Scope, cases, what lies outside the frame, how complete the list is.

Subagents are optional, for large open problems only.

## Probabilities: off by default

Only on request, after the list is final, and only from a known mathematical model, statistics with a real denominator, or
figures the user supplies. Otherwise "not enough data". News stories say nothing about frequency.

## The script

`scripts/enumerate_cases.py`: standard-library Python, JSON in and out.

- Input: `variables`, `exclusions` (`when`, `reason`), `groups` (`when`, `label`), `max_raw`.
- A group is shown as one row only if it is exactly a product of value lists; `*` appears only if every value is present.
- Valid combinations that fit no group are listed as `unmatched`. No valid combination at all is a result (`UNSAT`).
- Misspelt fields, duplicate keys, unknown names and values, overlapping groups and oversized problems are errors.

It proves the arithmetic. It cannot see a missing variable.

## What the build changed

- **The script matters less than planned.** In an informal trial (not kept here) Claude Opus 5.6 listed 243 combinations with
  four three-way constraints without a mistake, so the script is suggested from about 200 combinations, not 12.
- **Real incidents matter more.** Both reviewers found the first draft too heavy on combinations and too light on events
  nobody thinks of. Searching for incidents became a required test of the draft.
- **"Hold every variable fixed and look for a different outcome"** was once meant to be the core. In a first trial it did
  not clearly beat asking "what is missing?" (one run, not kept here), so it is one step among several.

## How it is tested

8 problems, with and without the skill, same model and tools.

- 4 closed problems with known answers, checked by code.
- 4 open problems, each with 5 key cases taken from real incidents. The problems and keys were written by GPT-6.3-Astra and
  Gemini 4 Neon, checked by the other one, kept from the author of the skill, and locked before the runs. 3 fresh runs each.
- Both arms start from the same request and are asked for a final list; the skill arm calls the skill by name. The model is
  only told the facts it actually asks for.
- Both models judge the lists without being told which arm they come from; their scores are averaged. Each arm is judged on
  its fullest reply, because plain Claude often lists everything at once and then only sums up.
- Sentences either judge calls advice are shown to both again, without their origin. They count if both confirm.

**The skill passes only if all four hold:** no closed problem wrong; at least 30% fewer key cases missed, and better on at
least 3 of the 4 open problems; no higher share of bad cases; no advice and no false claim of completeness.

This is a screening test, not proof: a handful of problems, and the two models that judge also wrote the keys. After a failed
round the skill may be changed, but then it is tested on new problems.

## Not certain

- Choosing too few variables remains the main risk, and nothing here removes it.
- The thresholds (200 combinations, 25 rows, 2 rounds, 30%) are estimates.
