# everycase-claude-code

A [Claude Code](https://code.claude.com/docs) skill that lists what can happen in a situation, in any field, and says how
complete the list is. It lists cases only: no solutions, no advice.

> **You:** I signed up to run a food stall at our town's weekend fair. List all the cases that can happen.
>
> **Claude, after three questions and 22 searches** (shortened from a real run):
> - The griddle's owner takes it back or lends it elsewhere.
> - Pre-wrapped wraps wait lukewarm because the lunch rush comes late or small.
> - A customer does not recognize "tahini" as sesame.
> - ... and many more, grouped by stage, ending with what the list cannot cover.

## How it works

```mermaid
flowchart TD
    A([You describe a situation]) --> B{Do fixed rules<br/>decide everything?}
    B -->|Yes, like a price table| C[List every case<br/>the rules allow]
    B -->|No, like a trip or a sale| D[Ask you a few questions]
    D --> E[Draft the cases:<br/>before, during, after]
    E --> F[Search the web<br/>for real incidents]
    F --> G{Anything the<br/>draft missed?}
    G -->|Yes| E
    G -->|No, or search limit reached| H([The cases, and how complete the list is])
    C --> H
```

## Install

You need Claude Code, Git, and Python 3.10 or later (only for counting large sets).

macOS or Linux:

```bash
git clone https://github.com/nhancnit/everycase-claude-code.git
mkdir -p ~/.claude/skills
cp -R everycase-claude-code/skills/everycase-claude-code ~/.claude/skills/
```

Windows PowerShell:

```powershell
git clone https://github.com/nhancnit/everycase-claude-code.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force everycase-claude-code\skills\everycase-claude-code "$HOME\.claude\skills\"
```

## Use

Just ask, in any language: "What could happen if our only baker quits next month?" Or call it by name:

```
/everycase-claude-code I am lending my car to a friend for a week.
```

Say "go ahead" to skip the questions. It searches the web about your situation, so leave out private details.

## Results

Four real-life situations, three runs each, on Claude Opus 5.6:

| | Without the skill | With the skill |
|---|---|---|
| Important cases missed | 54% | 5% |
| Wrong, repeated or unrelated cases | 0.27% | 0.29% |
| Time | 33 seconds | 115 seconds |

This is a small test, and the two AI models that judged it also wrote the answer key. The skill asks, searches and writes longer
lists; the test does not show which of these helps. One goal, no higher rate of wrong or repeated cases, was narrowly missed.
[Full results](evals/RESULTS.md), including a failed first round.

## Limits

- A list about real life is never complete. The skill says so instead of claiming "all cases".
- Lists are long, often over 100 cases.
- claude.ai does not accept skill names containing "claude". To use it there, rename the folder and the `name` in `SKILL.md`.

## More

[Design](design.md) · [Plan](plan.md) · Tests: `python -m unittest discover tests` · License: [MIT](LICENSE)
