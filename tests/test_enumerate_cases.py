import json
import random
import subprocess
import sys
import time
import unittest
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills/everycase-claude-code/scripts/enumerate_cases.py"
sys.path.insert(0, str(SCRIPT.parent))
from enumerate_cases import SpecError, enumerate_cases  # noqa: E402

RENT = {
    "variables": {"owner": ["entitled", "not entitled"], "handover": ["on time", "≥ 1 day late", "never"], "power": ["on", "off", "na"]},
    "exclusions": [
        {"when": {"handover": ["never"], "power": ["on", "off"]}, "reason": "nothing handed over"},
        {"when": {"handover": ["on time", "≥ 1 day late"], "power": ["na"]}, "reason": "handed over"},
    ],
    "groups": [{"when": {"handover": [h]}, "label": h} for h in ["on time", "≥ 1 day late", "never"]],
}
AB = {"a": ["1", "2"], "b": ["1", "2"]}


def all_combos(variables):
    """Independent of the script: grows the list one variable at a time."""
    combos = [{}]
    for name, values in variables.items():
        combos = [{**c, name: v} for c in combos for v in values]
    return combos


def matches(when, combo):
    for name, values in when.items():
        if combo[name] not in values:
            return False
    return True


def unroll(case, variables):
    domain = {k: variables[k] if v == "*" else v for k, v in case.items()}
    return [tuple(sorted(c.items())) for c in all_combos(domain)]


def run_cli(raw):
    return subprocess.run([sys.executable, str(SCRIPT)], input=raw, capture_output=True, timeout=30)


class EnumerateCasesTest(unittest.TestCase):
    def assert_round_trip(self, spec):
        result = enumerate_cases(spec)
        shown = Counter()
        for group, rule in zip(result["groups"], spec.get("groups", []), strict=True):
            rows = [r for case in group["cases"] for r in unroll(case, spec["variables"])]
            self.assertEqual(group["count"], len(rows))
            self.assertTrue(all(matches(rule["when"], dict(r)) for r in rows))
            shown.update(rows)
        for case in result["unmatched"]:
            for row in unroll(case, spec["variables"]):
                self.assertFalse(any(matches(g["when"], dict(row)) for g in spec.get("groups", [])))
                shown[row] += 1
        expected = Counter(
            tuple(sorted(c.items()))
            for c in all_combos(spec["variables"])
            if not any(matches(e["when"], c) for e in spec.get("exclusions", []))
        )
        self.assertEqual(shown, expected)
        self.assertEqual(result["valid"], expected.total())
        self.assertEqual(result["raw"], result["valid"] + result["excluded"])
        self.assertEqual(result["excluded"], sum(e["count"] for e in result["exclusions"]))

    def test_counts(self):
        r = enumerate_cases(RENT)
        self.assertEqual((r["status"], r["raw"], r["excluded"], r["valid"]), ("OK", 18, 8, 10))
        self.assertEqual([g["count"] for g in r["groups"]], [4, 4, 2])
        self.assertEqual([e["count"] for e in r["exclusions"]], [4, 4])

    def test_round_trip(self):
        self.assert_round_trip(RENT)
        rng = random.Random(7)
        for _ in range(200):
            variables = {f"v{i}": [f"x{j}" for j in range(rng.randint(2, 4))] for i in range(rng.randint(2, 4))}

            def when():
                names = rng.sample(sorted(variables), rng.randint(1, len(variables)))
                return {n: rng.sample(variables[n], rng.randint(1, len(variables[n]))) for n in names}

            # Groups split one variable, so they never overlap; the last value may stay unmatched.
            split = rng.choice(sorted(variables))
            covered = variables[split][: rng.randint(1, len(variables[split]))]
            other = rng.choice([v for v in sorted(variables) if v != split])
            spec = {
                "variables": variables,
                "exclusions": [{"when": when(), "reason": f"r{i}"} for i in range(rng.randint(0, 3))],
                "groups": [
                    {"when": {split: [v], other: rng.sample(variables[other], rng.randint(1, len(variables[other])))}, "label": v}
                    for v in covered
                ],
            }
            with self.subTest(spec=spec):
                self.assert_round_trip(spec)

    def test_star_needs_all_values(self):
        groups = enumerate_cases(RENT)["groups"]
        self.assertEqual(groups[2]["cases"], [{"owner": "*", "handover": ["never"], "power": ["na"]}])
        self.assertEqual(groups[0]["cases"], [{"owner": "*", "handover": ["on time"], "power": ["on", "off"]}])

    def test_hole_lists_rows(self):
        r = enumerate_cases({
            "variables": AB,
            "exclusions": [{"when": {"a": ["1"], "b": ["1"]}, "reason": "x"}],
            "groups": [{"when": {"a": ["1", "2"]}, "label": "all"}],
        })
        self.assertEqual(r["groups"][0]["cases"], [
            {"a": ["1"], "b": ["2"]}, {"a": ["2"], "b": ["1"]}, {"a": ["2"], "b": ["2"]},
        ])

    def test_three_way_exclusion(self):
        people = {p: ["on", "off"] for p in "ABC"}
        r = enumerate_cases({
            "variables": people,
            "exclusions": [{"when": {p: ["on"] for p in "ABC"}, "reason": "two seats"}],
        })
        self.assertEqual((r["raw"], r["excluded"], r["valid"]), (8, 1, 7))
        self.assertNotIn({p: ["on"] for p in "ABC"}, r["unmatched"])

    def test_overlapping_exclusions(self):
        r = enumerate_cases({
            "variables": AB,
            "exclusions": [{"when": {"a": ["1"]}, "reason": "first"}, {"when": {"b": ["1"]}, "reason": "second"}],
        })
        self.assertEqual(r["exclusions"], [{"reason": "first", "count": 2}, {"reason": "second", "count": 1}])
        self.assertEqual((r["excluded"], r["valid"]), (3, 1))

    def test_empty_group(self):
        r = enumerate_cases({
            "variables": AB,
            "exclusions": [{"when": {"a": ["1"]}, "reason": "x"}],
            "groups": [{"when": {"a": ["1"]}, "label": "gone"}, {"when": {"a": ["2"]}, "label": "left"}],
        })
        self.assertEqual(r["groups"][0], {"label": "gone", "count": 0, "cases": []})
        self.assertEqual(r["groups"][1]["count"], 2)

    def test_same_label(self):
        apart = [{"when": {"a": ["1"]}, "label": "L"}, {"when": {"a": ["2"]}, "label": "L"}]
        r = enumerate_cases({"variables": AB, "groups": apart})
        self.assertEqual([(g["label"], g["count"]) for g in r["groups"]], [("L", 2), ("L", 2)])
        overlap = [{"when": {"a": ["1"]}, "label": "L"}, {"when": {"b": ["1"]}, "label": "L"}]
        with self.assertRaisesRegex(SpecError, r"groups\[0\].*groups\[1\]"):
            enumerate_cases({"variables": AB, "groups": overlap})
        # The groups only meet on a case that is excluded, so nothing is ambiguous.
        excluded = [{"when": {"a": ["1"], "b": ["1"]}, "reason": "x"}]
        r = enumerate_cases({"variables": AB, "groups": overlap, "exclusions": excluded})
        self.assertEqual([g["count"] for g in r["groups"]], [1, 1])

    def test_unmatched_listed(self):
        r = enumerate_cases({"variables": AB, "groups": [{"when": {"a": ["1"]}, "label": "one"}]})
        self.assertEqual(r["unmatched"], [{"a": ["2"], "b": ["1"]}, {"a": ["2"], "b": ["2"]}])

    def test_unsat(self):
        spec = {"variables": AB, "exclusions": [{"when": {"a": ["1", "2"]}, "reason": "all"}]}
        r = enumerate_cases(spec)
        self.assertEqual((r["status"], r["valid"], r["unmatched"]), ("UNSAT", 0, []))
        self.assertEqual(run_cli(json.dumps(spec).encode()).returncode, 0)

    def test_limit_before_generating(self):
        huge = {"variables": {f"v{i}": [str(j) for j in range(10)] for i in range(30)}}
        start = time.perf_counter()
        with self.assertRaisesRegex(SpecError, "max_raw"):
            enumerate_cases(huge)
        self.assertLess(time.perf_counter() - start, 1)

    def test_limit_is_inclusive(self):
        self.assertEqual(enumerate_cases({"variables": AB, "max_raw": 4})["valid"], 4)

    def test_long_variable_is_fast(self):
        values = [str(i) for i in range(10000)]
        groups = [{"when": {"a": values[:5000]}, "label": "lo"}, {"when": {"a": values[5000:]}, "label": "hi"}]
        start = time.perf_counter()
        r = enumerate_cases({"variables": {"a": values}, "groups": groups})
        self.assertEqual([g["count"] for g in r["groups"]], [5000, 5000])
        self.assertLess(time.perf_counter() - start, 2)

    def test_rejects(self):
        ok = [{"when": {"a": ["1"]}, "reason": "r", "label": "l"}]
        excl = [{"when": {"a": ["1"]}, "reason": "r"}]
        bad = {
            "variables empty": ({"variables": {}}, "variables"),
            "one value": ({"variables": {"a": ["1"]}}, '"a"'),
            "duplicate value": ({"variables": {"a": ["1", "1"]}}, '"a"'),
            "non-string value": ({"variables": {"a": [1, 2]}}, '"a"'),
            "star value": ({"variables": {"a": ["*", "1"]}}, '"a"'),
            "values as string": ({"variables": {"a": "12"}}, '"a"'),
            "empty when": ({"variables": AB, "exclusions": [{"when": {}, "reason": "r"}]}, "when"),
            "empty when list": ({"variables": AB, "exclusions": [{"when": {"a": []}, "reason": "r"}]}, '"a"'),
            "when value as string": ({"variables": AB, "exclusions": [{"when": {"a": "1"}, "reason": "r"}]}, '"a"'),
            "unknown variable": ({"variables": AB, "exclusions": [{"when": {"zz": ["1"]}, "reason": "r"}]}, "zz"),
            "unknown value": ({"variables": AB, "exclusions": [{"when": {"a": ["9"]}, "reason": "r"}]}, "9"),
            "no reason": ({"variables": AB, "exclusions": [{"when": {"a": ["1"]}}]}, "reason"),
            "no label": ({"variables": AB, "groups": [{"when": {"a": ["1"]}}]}, "label"),
            "extra rule field": ({"variables": AB, "exclusions": ok}, "label"),
            "misspelt field": ({"variables": AB, "exclusion": excl}, "exclusion"),
            "text max_raw": ({"variables": AB, "max_raw": "10"}, "max_raw"),
            "true max_raw": ({"variables": AB, "max_raw": True}, "max_raw"),
            "zero max_raw": ({"variables": AB, "max_raw": 0}, "max_raw"),
            "huge max_raw": ({"variables": AB, "max_raw": 10**9}, "1000000"),
            "one over max_raw": ({"variables": AB, "max_raw": 3}, "4 combinations"),
            "not an object": ([], "object"),
            "two groups match": (
                {"variables": AB, "groups": [{"when": {"a": ["1"]}, "label": "P"}, {"when": {"b": ["2"]}, "label": "Q"}]},
                "P.*Q",
            ),
        }
        for name, (spec, pattern) in bad.items():
            with self.subTest(name), self.assertRaisesRegex(SpecError, pattern):
                enumerate_cases(spec)

    def test_cli_utf8_bom(self):
        done = run_cli(b"\xef\xbb\xbf" + json.dumps(RENT, ensure_ascii=False).encode("utf-8"))
        self.assertEqual((done.returncode, done.stderr), (0, b""))
        self.assertIn("≥ 1 day late", done.stdout.decode("utf-8"))
        self.assertEqual(json.loads(done.stdout.decode("utf-8")), enumerate_cases(RENT))

    def test_cli_broken_character(self):
        done = run_cli(b'{"variables": {"a": ["\\ud800", "b"]}}')
        self.assertEqual((done.returncode, done.stderr), (0, b""))
        self.assertEqual(json.loads(done.stdout)["unmatched"][0], {"a": ["\ud800"]})
        done = run_cli(b'{"variables": {"\\ud800": ["b"]}}')
        self.assertEqual(done.returncode, 2)
        self.assertIn("at least 2 values", json.loads(done.stderr)["error"])

    def test_cli_unreadable_input(self):
        for raw in (b"", b"{not json", json.dumps(RENT).encode("utf-16"), b"[" * 200000):
            with self.subTest(raw[:9]):
                done = run_cli(raw)
                self.assertEqual((done.returncode, done.stdout), (2, b""))
                self.assertTrue(json.loads(done.stderr)["error"])

    def test_cli_duplicate_key(self):
        done = run_cli(b'{"variables": {"a": ["1", "2"], "a": ["3", "4"]}}')
        self.assertEqual((done.returncode, done.stdout), (2, b""))
        self.assertIn('"a"', json.loads(done.stderr.decode("utf-8"))["error"])


if __name__ == "__main__":
    unittest.main()
