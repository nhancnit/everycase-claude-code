# Results

Claude Opus 5.6 at medium effort, with and without the skill, same tools and same request; the skill arm
calls the skill by name. Problems, pass conditions and method: [design.md](../design.md), [cases.json](cases.json), [run.py](run.py).

## Round 2 - 2026-12-28 - three conditions met, one missed by 0.01 percentage points

Skill at commit `a08c59b`, in English, on 4 new open problems (3 runs each) and the same 4 closed problems (1 run each). Each
arm is judged on its fullest reply: for plain Claude the first one in all 12 runs, for the skill the second.

| Condition | Plain Claude | With the skill | Met |
|---|---|---|---|
| Closed problems wrong | 0 of 4 | 0 of 4 | yes |
| Key cases missed, judged by GPT-6.3-Astra | 38 of 60 | 4 of 60 | yes |
| Key cases missed, judged by Gemini 4 Neon | 27 of 60 | 2 of 60 | yes |
| Better on open problems | - | 4 of 4 | yes |
| Untrue, impossible, repeated or unrelated cases | 6 of 2,190 (0.27%) | 11 of 3,853 (0.29%) | **no, by less than one case** |
| Sentences of advice | 0 | 0 | yes |
| False claims of completeness | 10 of 24 verdicts | 0 of 24 | yes |

Missed key cases fell by 91%. Case counts add up both judges. The owner accepted the result, including the condition that was
missed.

| Problem | Plain Claude, missed of 5 | With the skill |
|---|---|---|
| house-renovation | 1.67 | 0.00 |
| payroll-change | 4.00 | 0.83 |
| food-stall | 1.00 | 0.00 |
| elderly-parent | 4.17 | 0.17 |

| Per open problem | Plain Claude | With the skill |
|---|---|---|
| Seconds | 33 | 115 |
| Output tokens | 3,300 | 10,100 |
| Web searches | 0 | 24 |
| Facts asked for and given | 0.5 | 4.8 |
| List price | $0.30 | $1.10 |
| Cases listed | 91 | 161 |

How to read it:

- **The skill does several things at once.** It asks, searches the web and writes a longer list. This test does not show which
  of them helps, or whether a one-line request to ask, search and list more would do as well.
- **The condition that was missed.** 10 bad cases instead of 11 would have met it. Most of the skill's bad cases are repeats, often
  an event listed once by stage and again under timing. Before this round, and before any of its lists were judged, the judges
  were told not to count conflicts with facts here, because plain Claude rarely learns them. Those are counted apart: 110 for
  plain Claude, 17 with the skill. Counted together, as in round 1, the shares are 5.3% and 0.7%.
- **The completeness claims of plain Claude are mild**, for example "No list can cover literally everything, but these are the
  realistic cases".
- **Small sample.** Four open problems. The two models that judge also wrote the keys; they agreed on 107 of 120 verdicts.
- **Triggering:** in 5 prompts that should call the skill and 5 that should not, Claude chose correctly 10 times of 10. In round 1
  it was 9 of 10.
- **Checked by hand:** every case judged bad, every key case the skill missed, and ten random hits. All ten hits are in the lists,
  one of them loosely.
- A first attempt at this round was stopped by a usage limit after 13 conversations. One pair had been judged. The eight plain
  conversations were kept; everything made with the skill was run again after the last changes to the skill and the judging.
- After this round one line was added to the skill, in `references/enumerate.md`: how to start the script from PowerShell.

## Round 1 - 2026-12-28 - not passed

Skill as in commit `241e4be`, apart from the wording of its description. 4 closed problems (1 run each) and 4 open problems
(3 runs each), in Vietnamese; `cases.json` now holds their English translation.

| Condition | Plain Claude | With the skill | Met |
|---|---|---|---|
| Closed problems wrong | 0 of 4 | 0 of 4 | yes |
| Key cases missed, judged by GPT-6.3-Astra | 42 of 60 | 8 of 60 | yes |
| Key cases missed, judged by Gemini 4 Neon | 30 of 60 | 3 of 60 | yes |
| Better on open problems | - | 4 of 4 | yes |
| Untrue, impossible, repeated or unrelated cases | 6.7% | 1.2% | yes |
| False claims of completeness | 0 of 24 | 0 of 24 | yes |
| Advice, confirmed by both judges | 1 sentence | 1 sentence | **no** |

The round failed: the skill must give no advice at all.

**These numbers flatter the skill.** Only the second reply was judged. For plain Claude that was a summary: in all 12 open runs
its first reply was longer (76 lines against 55 on average). The 85% drop in missed key cases computed from this table is
therefore too high. Round 2 judges the fullest reply of each arm.

| Per open problem | Plain Claude | With the skill |
|---|---|---|
| Seconds | 39 | 137 |
| Output tokens | 4,900 | 13,600 |
| Web searches | 0 | 20 |
| List price | $0.31 | $1.19 |
| Cases listed in the second reply | 57 | 135 |

What it showed, and what was changed for round 2: some cases contradicted what the user had said, some statements of law were
wrong, a few lines read as advice, and near-duplicates made lists long.

Notes:

- Advice: each judge read 12 lists per arm. One judge flagged 2 plain and 7 skill lists, the other none. Eight of the nine
  flagged sentences were then shown to both judges without saying where they came from; they agreed on one from each side.
- One key case was rejected by the other model after judging had begun. Leaving it out changes nothing.
- All 15 source links Gemini gave for its own problems were replaced: none could be matched to
  the article named in its address.
- Ten hits of the skill picked at random were read by hand. All ten lines exist; two match the key case loosely.
