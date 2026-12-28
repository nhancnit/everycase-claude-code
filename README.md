# everycase-claude-code

A [Claude Code](https://code.claude.com/docs) skill that lists the cases that can happen in a situation, in any field, and says
honestly how complete the list is. It is built to give cases only: no solutions, no advice, no predictions.

## What it does

1. **Frames the problem.** Closed (rules fix everything, so the list can be complete) or open (people, weather, markets, so it
   cannot be).
2. **Asks first.** For open problems, up to three questions at a time about the facts that change the list most.
3. **Looks for what is missing.** For open problems it searches the web for real incidents and tests its draft against them.
   Without web access it says so and uses incidents it knows.
4. **Lists the cases**, then says what lies outside the frame and how complete the list is.

For large closed problems a small Python script does the combining and counting.

## Example

> I signed up to run a food stall at our town's outdoor weekend fair next month. [...] List all the cases that can happen.

In one test run it asked three questions, searched 22 times and listed the cases by stage. Four of them, with links left out:

> - 15\. The griddle's owner takes it back or lends it elsewhere.
> - 18\. A cylinder is overfilled. Officials' early view of a 2024 Pittsburgh festival fire was possible over-pressure.
> - 48\. Pre-wrapped wraps wait lukewarm because the lunch rush comes late or small.
> - 65\. A customer does not recognize "tahini" as sesame. In one study, many people did not know this.
>
> **Not complete, and cannot be:** people, weather and officials can combine in ways no list captures. [...]

## Install

You need Claude Code and Git, and Python 3.10 or later for the counting script. Download the skill:

```
git clone https://github.com/nhancnit/everycase-claude-code.git
cd everycase-claude-code
```

Then copy it to your personal skills folder. On macOS or Linux:

```bash
mkdir -p ~/.claude/skills
cp -R skills/everycase-claude-code ~/.claude/skills/
```

On Windows, in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force skills\everycase-claude-code "$HOME\.claude\skills\"
```

To use it in one project only, copy it to `.claude/skills/` inside that project instead.

## Use

Ask in your own words and in any language: "What could happen if our only baker quits next month?" Or call it by name:

```
/everycase-claude-code I am lending my car to a friend for a week.
```

Say "go ahead" to skip the questions. Probabilities are off unless you ask. Then it gives them only from a mathematical model,
real statistics or figures you supply.

It searches the web with details of your situation. It is told to leave names and addresses out of its searches, but do not give
it anything you would not want in a search box.

## Does it work?

On four open problems whose answers were hidden from the skill's author, tested on Claude Opus 5.6:

| | Plain Claude | With the skill |
|---|---|---|
| Important cases missed, average of two judges | 54% | 5% |
| Untrue, impossible, repeated or unrelated cases | 0.27% | 0.29% |
| The same, counting cases that contradict the facts | 5.3% | 0.7% |
| Cases listed | 91 | 161 |
| Time | 33 seconds | 115 seconds |
| List price | $0.30 | $1.10 |

Read this with care:

- It is a small test. The two models that judged the lists, GPT-6.3-Astra and Gemini 4 Neon, also wrote the hidden answers.
- The skill asks, searches and writes more. The test does not show which of these helps, or whether a short request to do the
  same would work as well. Plain Claude rarely asks, so it often lists cases that do not fit the facts.
- One of the conditions set beforehand, no higher share of bad cases, was missed by 0.01 percentage points. The owner accepted
  that.
- On the four small closed problems both were perfect, so the skill showed no gain there.

Full numbers, including a failed first round: [evals/RESULTS.md](evals/RESULTS.md).

## Limits

- A list for an open problem is never complete. Choosing too few variables is the main risk, and the script cannot detect it.
- Lists are long, often over 100 cases.
- claude.ai does not accept skill names that contain "claude". To use it there, rename the folder and the `name` in `SKILL.md`.

## Development

```
python -m unittest discover tests
```

Use `python3` if your system has no `python`.

[design.md](design.md) explains the choices and [plan.md](plan.md) the steps. `evals/run.py` repeats the comparison. Read the
warning at the top of that file first: it lets Claude run code unattended.

No license has been chosen yet.
