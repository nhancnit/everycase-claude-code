import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills/everycase-claude-code"
sys.path.insert(0, str(SKILL / "scripts"))
from enumerate_cases import enumerate_cases  # noqa: E402


class SkillFileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        _, cls.front, cls.body = cls.text.split("---\n", 2)
        cls.reference = (SKILL / "references/enumerate.md").read_text(encoding="utf-8")

    def test_frontmatter(self):
        self.assertEqual(re.findall(r"^(\S+):", self.front, re.M), ["name", "description"])
        self.assertIn(f"name: {SKILL.name}\n", self.front)
        # A folded block, so a colon inside the sentence cannot break the YAML.
        folded = self.front.split("description: >-\n", 1)[1]
        self.assertTrue(all(line.startswith("  ") for line in folded.splitlines()))
        self.assertTrue(1 <= len(" ".join(folded.split())) <= 1024)

    def test_length(self):
        self.assertLess(len(self.text.splitlines()), 500)

    def test_example_runs(self):
        spec, shown = (json.loads(b) for b in re.findall(r"```json\n(.*?)```", self.reference, re.S))
        result = enumerate_cases(spec)
        self.assertEqual((result["status"], result["unmatched"]), ("OK", []))
        self.assertEqual({k: result[k] for k in shown}, shown)

    def test_links_and_paths_exist(self):
        for link in re.findall(r"\]\((?!http)([^)]+)\)", self.body):
            self.assertTrue((SKILL / link).is_file(), link)
        self.assertIn("references/enumerate.md", self.body)
        # Claude Code fills in this variable in SKILL.md only, never in files the skill points to.
        self.assertIn('"${CLAUDE_SKILL_DIR}/scripts/enumerate_cases.py"', self.body)
        self.assertNotIn("CLAUDE_SKILL_DIR", self.reference)

    def test_no_eval_leak(self):
        shipped = "".join(p.read_text(encoding="utf-8") for p in SKILL.rglob("*") if p.suffix in (".md", ".py"))
        for case in json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8")):
            for secret in [case["id"], case["problem"], *(k["case"] for k in case.get("keys", []))]:
                self.assertNotIn(secret, shipped)


if __name__ == "__main__":
    unittest.main()
