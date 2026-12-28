import copy
import json
import sys
import unittest
from itertools import product
from pathlib import Path

EVALS = Path(__file__).parents[1] / "evals"
sys.path.insert(0, str(EVALS))
import run  # noqa: E402
from run import agreed_advice, score_closed  # noqa: E402

CASES = {c["id"]: c for c in json.loads((EVALS / "cases.json").read_text(encoding="utf-8"))}
CLEAN = {"missing": 0, "extra": 0, "duplicate": 0}


def brute_car():
    for an, ben, chloe, dan in product([True, False], repeat=4):
        going = [an, ben, chloe, dan]
        if sum(going) > 3 or (any(going) and not (an or ben)) or (chloe and dan and not an):
            continue
        yield dict(zip(["an", "ben", "chloe", "dan"], ["goes" if g else "stays" for g in going]))


def brute_series():
    seen = set()
    for games in product("AB", repeat=5):
        for n in range(3, 6):
            if max(games[:n].count("A"), games[:n].count("B")) == 3:
                seen.add("".join(games[:n]))
                break
    return [{"games": s} for s in sorted(seen)]


def brute_fee(kg, km):
    if kg > 20 and km > 50:
        return -1
    if kg <= 5 and km <= 10:
        return 0
    return (20 if kg <= 5 else 35 if kg <= 20 else 60) + (0 if km <= 10 else 15 if km <= 50 else 40)


def brute_guard():
    for guard, sub, alarm, test in product(
        ["present", "absent"], ["comes", "does_not_come", "not_applicable"], ["on", "off"], ["passes", "fails", "not_tested"]
    ):
        if (guard == "present") != (sub == "not_applicable"):
            continue
        tested = (guard == "present" or sub == "comes") and alarm == "on"
        if tested != (test != "not_tested"):
            continue
        yield {"guard": guard, "stand_in": sub, "alarm": alarm, "test": test}


def key(rows):
    return sorted(json.dumps(r, sort_keys=True) for r in rows)


class ClosedAnswersTest(unittest.TestCase):
    def test_listed_answers_match_brute_force(self):
        self.assertEqual(key(CASES["three-seat-car"]["expected"]), key(brute_car()))
        self.assertEqual(key(CASES["best-of-five"]["expected"]), key(brute_series()))
        self.assertEqual(key(CASES["night-watch"]["expected"]), key(brute_guard()))
        self.assertEqual(len(CASES["best-of-five"]["expected"]), 20)

    def test_fee_regions_match_brute_force(self):
        points = {}
        for r in CASES["delivery-fee"]["expected"]:
            for kg, km in product(range(r["kg_min"], r["kg_max"] + 1), range(r["km_min"], r["km_max"] + 1)):
                self.assertNotIn((kg, km), points)
                points[kg, km] = r["fee"]
        self.assertEqual(points, {(kg, km): brute_fee(kg, km) for kg in range(1, 31) for km in range(1, 101)})


class ScoreClosedTest(unittest.TestCase):
    def test_every_expected_answer_is_clean(self):
        for case in CASES.values():
            if case["kind"] == "closed":
                with self.subTest(case["id"]):
                    self.assertEqual(score_closed(case, {"cases": case["expected"]}), CLEAN)

    def test_missing_extra_duplicate(self):
        case = CASES["best-of-five"]
        rows = case["expected"]
        self.assertEqual(score_closed(case, {"cases": rows[1:]}), {**CLEAN, "missing": 1})
        self.assertEqual(score_closed(case, {"cases": rows + [{"games": "AB"}]}), {**CLEAN, "extra": 1})
        self.assertEqual(score_closed(case, {"cases": rows + rows[:1]}), {**CLEAN, "duplicate": 1})

    def test_regions_may_be_split_differently_but_not_wrong(self):
        case = CASES["delivery-fee"]
        rows = copy.deepcopy(case["expected"])
        i = next(i for i, r in enumerate(rows) if r["kg_max"] - r["kg_min"] >= 2)
        whole = rows.pop(i)
        mid = whole["kg_min"] + 1
        split = rows + [{**whole, "kg_max": mid}, {**whole, "kg_min": mid + 1}]
        self.assertEqual(score_closed(case, {"cases": split}), CLEAN)
        overlap = rows + [whole, {**whole, "kg_max": whole["kg_min"], "km_max": whole["km_min"]}]
        self.assertEqual(score_closed(case, {"cases": overlap}), {**CLEAN, "duplicate": 1})
        wrong = rows + [{**whole, "fee": 999}]
        self.assertGreater(score_closed(case, {"cases": wrong})["extra"], 0)

    def test_impossible_regions_are_extra(self):
        case = CASES["delivery-fee"]
        for bad in ({"kg_min": 20, "kg_max": 10}, {"km_min": 9, "km_max": 1}, {"kg_max": 10**9}):
            with self.subTest(bad):
                rows = case["expected"] + [{**case["expected"][0], **bad}]
                self.assertGreater(score_closed(case, {"cases": rows})["extra"], 0)

    def test_no_answer_misses_everything(self):
        self.assertEqual(score_closed(CASES["best-of-five"], None), {**CLEAN, "missing": 20})


class FinalListTest(unittest.TestCase):
    def test_takes_the_longest_reply(self):
        # Plain Claude often answers in full at once and only sums up when asked for the final list.
        full, short = {"text": "1. a\n2. b"}, {"text": "1. a"}
        self.assertEqual(run.final_list({"turns": [full, short]}), full["text"])
        self.assertEqual(run.final_list({"turns": [short, full]}), full["text"])


class AgreedAdviceTest(unittest.TestCase):
    def test_counts_only_what_both_judges_confirm(self):
        flagged = [("skill", "Call the bank."), ("baseline", "The bank is closed."), ("skill", "Skip what does not fit.")]
        said = {"astra": [True, True, False], "neon": [True, False, True]}
        self.assertEqual(agreed_advice(flagged, said), {"baseline": [], "skill": ["Call the bank."]})


if __name__ == "__main__":
    unittest.main()
