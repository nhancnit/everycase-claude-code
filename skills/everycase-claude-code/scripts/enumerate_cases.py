"""List every combination of discrete variables, minus excluded ones, sorted into groups.

Reads a JSON spec from stdin and writes JSON to stdout:
  variables   {name: [value, ...]}            at least 2 distinct strings each
  exclusions  [{when, reason}]                optional
  groups      [{when, label}]                 optional; a valid case may match only one
  max_raw     refuse larger products          optional, default 10000, at most 1000000
`when` is {name: [value, ...]}: a case matches if every named variable has a listed value.

It proves the arithmetic, not the model: it cannot tell that a variable is missing.
"""
import json
import math
import sys
from itertools import product


class SpecError(ValueError):
    pass


def _check_fields(obj, required, optional, where):
    if not isinstance(obj, dict):
        raise SpecError(f"{where} must be an object")
    for name in required:
        if name not in obj:
            raise SpecError(f'{where} is missing "{name}"')
    for name in obj:
        if name not in required | optional:
            raise SpecError(f'{where} has unknown field "{name}"')


def _check_values(values, where):
    if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
        raise SpecError(f"{where} must be a list of strings")
    if len(set(values)) != len(values):
        raise SpecError(f"{where} has a repeated value")


def _check_rules(rules, text_field, where, variables):
    if not isinstance(rules, list):
        raise SpecError(f"{where} must be a list")
    for i, rule in enumerate(rules):
        here = f"{where}[{i}]"
        _check_fields(rule, {"when", text_field}, set(), here)
        if not isinstance(rule[text_field], str) or not rule[text_field].strip():
            raise SpecError(f'{here} needs a non-empty "{text_field}"')
        if not isinstance(rule["when"], dict) or not rule["when"]:
            raise SpecError(f'{here} needs a non-empty "when" object')
        for name, values in rule["when"].items():
            if name not in variables:
                raise SpecError(f'{here} uses unknown variable "{name}"')
            _check_values(values, f'{here} "{name}"')
            if not values:
                raise SpecError(f'{here} "{name}" lists no value')
            known = set(variables[name])
            for value in values:
                if value not in known:
                    raise SpecError(f'{here} uses unknown value "{value}" for "{name}"')


def _matches(rule, case):
    return all(case[name] in values for name, values in rule["when"].items())


def _compress(cases, variables):
    """One row if the cases are exactly a product of value lists, otherwise one row per case."""
    if not cases:
        return []
    used = {name: {c[name] for c in cases} for name in variables}
    seen = {name: [v for v in values if v in used[name]] for name, values in variables.items()}
    if math.prod(len(v) for v in seen.values()) != len(cases):
        return [{name: [value] for name, value in case.items()} for case in cases]
    return [{name: "*" if values == variables[name] else values for name, values in seen.items()}]


def enumerate_cases(spec):
    _check_fields(spec, {"variables"}, {"exclusions", "groups", "max_raw"}, "spec")
    variables = spec["variables"]
    exclusions, groups = spec.get("exclusions", []), spec.get("groups", [])
    max_raw = spec.get("max_raw", 10000)

    if not isinstance(variables, dict) or not variables:
        raise SpecError("variables must be a non-empty object")
    for name, values in variables.items():
        _check_values(values, f'variable "{name}"')
        if len(values) < 2:
            raise SpecError(f'variable "{name}" needs at least 2 values')
        if "*" in values:
            raise SpecError(f'variable "{name}" uses "*", which is reserved for "any value"')
    if type(max_raw) is not int or not 1 <= max_raw <= 1_000_000:  # every case is held in memory
        raise SpecError("max_raw must be a whole number from 1 to 1000000")
    _check_rules(exclusions, "reason", "exclusions", variables)
    _check_rules(groups, "label", "groups", variables)

    raw = math.prod(len(v) for v in variables.values())
    if raw > max_raw:
        raise SpecError(f"{raw} combinations exceed max_raw={max_raw}")

    removed = [0] * len(exclusions)
    members = [[] for _ in groups]
    unmatched = []
    for combo in product(*variables.values()):
        case = dict(zip(variables, combo))
        rule = next((i for i, e in enumerate(exclusions) if _matches(e, case)), None)
        if rule is not None:
            removed[rule] += 1
            continue
        hits = [i for i, g in enumerate(groups) if _matches(g, case)]
        if len(hits) > 1:
            labels = " and ".join(f'groups[{i}] "{groups[i]["label"]}"' for i in hits)
            raise SpecError(f"case {json.dumps(case, ensure_ascii=False)} matches {labels}")
        (members[hits[0]] if hits else unmatched).append(case)

    excluded = sum(removed)
    return {
        "status": "OK" if excluded < raw else "UNSAT",
        "raw": raw,
        "excluded": excluded,
        "valid": raw - excluded,
        "exclusions": [{"reason": e["reason"], "count": n} for e, n in zip(exclusions, removed)],
        "groups": [
            {"label": g["label"], "count": len(m), "cases": _compress(m, variables)} for g, m in zip(groups, members)
        ],
        "unmatched": [{name: [value] for name, value in case.items()} for case in unmatched],
    }


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SpecError(f'duplicate key "{key}"')
        result[key] = value
    return result


def _write(stream, data):
    # backslashreplace: a lone surrogate from a \ud800 escape comes back out as the same escape.
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    stream.buffer.write(text.encode("utf-8", "backslashreplace"))


def main():
    try:
        text = sys.stdin.buffer.read().decode("utf-8-sig")
        result = enumerate_cases(json.loads(text, object_pairs_hook=_no_duplicate_keys))
    except (ValueError, RecursionError) as error:  # bad spec, JSON or UTF-8; brackets nested too deeply
        _write(sys.stderr, {"error": str(error)})
        return 2
    _write(sys.stdout, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
