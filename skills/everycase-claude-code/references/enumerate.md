# Checked enumeration

`scripts/enumerate_cases.py` lists every combination of discrete variables, removes excluded ones and sorts the
rest into groups. It needs Python 3.10+ and nothing else. It proves the arithmetic; it cannot see a missing
variable.

Write the variables to a file, for example `cases.json`:

```json
{
  "variables": {
    "owner may rent it out": ["yes", "no"],
    "handover": ["on time", "late", "never"],
    "power at handover": ["on", "off", "not applicable"]
  },
  "exclusions": [
    {"when": {"handover": ["never"], "power at handover": ["on", "off"]}, "reason": "nothing was handed over"},
    {"when": {"handover": ["on time", "late"], "power at handover": ["not applicable"]}, "reason": "it was handed over"}
  ],
  "groups": [
    {"when": {"handover": ["never"]}, "label": "no room"},
    {"when": {"handover": ["on time", "late"]}, "label": "room received"}
  ]
}
```

Run it with the command given in SKILL.md (`python3` where `python` is missing). PowerShell has no `<`; there, use
`cmd /c 'python "<path to the script>" < cases.json'`. This example returns, among other fields:

```json
{"status": "OK", "raw": 18, "excluded": 8, "valid": 10}
```

- Conditions inside one `when` must all hold. `*` in the output means every value of that variable.
- `unmatched`: valid cases no group covers. Give them a group or report them as undetermined.
- `UNSAT`: the rules leave no case at all. That is a result; report it.
- An error names the faulty part. For `max_raw`, split the problem instead of sampling it.
