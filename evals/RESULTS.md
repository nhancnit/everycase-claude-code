# Results

Claude Opus 5.6 at medium effort, with and without the skill, same tools and same two messages. Problems, pass conditions
and method: [design.md](../design.md), [cases.json](cases.json), [run.py](run.py).

## Round 1 - 2026-12-28 - not passed

Skill as in commit `241e4be`, apart from the wording of its description, 4 closed problems (1 run each) and 4 open problems (3 runs each), in Vietnamese; `cases.json` now
holds their English translation.

| Condition | Plain Claude | With the skill | Met |
|---|---|---|---|
| Closed problems wrong | 0 of 4 | 0 of 4 | yes |
| Key cases missed, judged by GPT-6.3-Astra | 42 of 60 | 8 of 60 | yes |
| Key cases missed, judged by Gemini 4 Neon | 30 of 60 | 3 of 60 | yes |
| Better on open problems | - | 4 of 4 | yes |
| Untrue, impossible, repeated or unrelated cases | 6.7% | 1.2% | yes |
| False claims of completeness | 0 of 24 | 0 of 24 | yes |
| Advice, confirmed by both judges | 1 sentence | 1 sentence | **no** |

Missed key cases fell by 85%. The round still failed: the skill must give no advice at all.

| Per conversation | Plain Claude | With the skill |
|---|---|---|
| Seconds | 31 | 106 |
| Output tokens | 3,900 | 10,500 |
| Web searches | 0 | 15 |
| Cases per open list | 57 | 135 |

What it showed, and what was changed for round 2: some cases contradicted what the user had said, some statements of law were
wrong, a few lines read as advice, and near-duplicates made lists long.

Notes:

- Advice: one judge flagged 2 plain and 7 skill verdicts of 24. The first 8 flagged sentences were then shown to both judges
  without saying where they came from; they agreed on one from each side.
- One key case was rejected by the other model after judging had begun. Without it the drop is still 85%.
- All 15 source links Gemini gave for its own problems were replaced: none could be matched to
  the article named in its address.
- Ten hits of the skill picked at random were read by hand. All ten lines exist; two match the key case loosely.
