"""Checks on the skill package, the scenarios, and the benchmark harness. Standard library only.

    python -m unittest discover tests
"""

import argparse
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "natural-narration"
sys.path.insert(0, str(ROOT / "benchmarks"))

import checks  # noqa: E402
import run  # noqa: E402


def read(path):
    return path.read_text(encoding="utf-8")


def quoted_blocks(text):
    """Return each block quote as plain text, split at its bold labels."""
    blocks = re.findall(r"(?:^>.*\n?)+", text, re.M)
    for block in blocks:
        plain = re.sub(r"^> ?", "", block, flags=re.M)
        parts = re.split(r"\*\*(\w+):\*\* ", plain)
        yield from zip(parts[1::2], parts[2::2]) if len(parts) > 1 else [("Sample", plain)]


class SkillPackage(unittest.TestCase):
    def setUp(self):
        _, self.header, self.body = read(SKILL / "SKILL.md").split("---\n", 2)

    def field(self, name):
        return re.search(rf"^{name}: (.+)$", self.header, re.M).group(1)

    def test_frontmatter_follows_the_specification(self):
        self.assertEqual(self.field("name"), SKILL.name)
        self.assertRegex(self.field("name"), r"^[a-z0-9]+(-[a-z0-9]+)*$")
        description = self.field("description")
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn(": ", description, "an unquoted colon breaks the YAML")
        self.assertIn("Use when", description)

    def test_main_guide_stays_within_budget(self):
        self.assertLess(len(self.body.split()), 1350, "move detail to a reference, or remove something first")

    def test_every_reference_is_one_click_from_the_main_guide(self):
        for path in (SKILL / "references").glob("*.md"):
            self.assertIn(f"(references/{path.name})", self.body)

    def test_relative_links_resolve(self):
        for path in [*ROOT.glob("*.md"), *(ROOT / "benchmarks").rglob("*.md"), *SKILL.rglob("*.md")]:
            for target in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s#]+)", read(path)):
                if not target.startswith("/"):  # Kokoro's phoneme syntax looks like a link.
                    self.assertTrue((path.parent / target).exists(), f"{path.name} links to {target}")

    def test_bundled_licence_matches_the_project(self):
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())

    def test_every_voice_has_a_warning_and_a_sample(self):
        for section in read(SKILL / "references" / "profiles.md").split("\n## ")[1:]:
            self.assertRegex(section, r"\nGoes wrong when .+\n\n> ", section.splitlines()[0])

    def test_model_narration_follows_its_own_advice(self):
        for name in ("SKILL.md", "references/profiles.md", "references/examples.md"):
            for label, text in quoted_blocks(read(SKILL / name)):
                if label in ("After", "Told", "Sample") and "hands trembled" not in text:
                    found = checks.check(text)
                    self.assertEqual((found["stock"], found["markup"]), ([], []), text)


class Scenarios(unittest.TestCase):
    def test_headers_are_complete(self):
        for name, scenario in run.scenarios().items():
            with self.subTest(name):
                self.assertIn(scenario["split"], ("dev", "held-out", "v1"))
                low, high = checks.word_range(scenario["words"])
                self.assertLess(low, high)
                self.assertRegex(scenario["source"] if "source" in scenario else "synthetic", r"^(synthetic|https://)")
                self.assertIn(scenario.get("locked", ""), scenario["prompt"])

    def test_original_prompts_are_unchanged(self):
        old, known = ROOT / "benchmarks" / "results" / "v1.0.0", run.scenarios()
        for sample in run.read_json(old / "samples.json"):
            expected = f"{read(old / 'task.txt')}\nSource text:\n{sample['input']}"
            self.assertEqual(run.build_prompt(known[f"v1-{sample['id']}"], ""), expected)

    def test_skill_does_not_give_away_the_answers(self):
        text = " ".join(read(path) for path in SKILL.rglob("*.md")).lower()
        for name, scenario in run.scenarios().items():
            if scenario["split"] != "v1":
                self.assertNotIn(name.split("-", 1)[1].replace("-", " "), text)


class MechanicalChecks(unittest.TestCase):
    def test_flags_generated_habits(self):
        text = "Have you ever wondered why? But here's the thing. It wasn't just a ship, it was a statement. The result? Disaster."
        self.assertEqual({habit for habit, _ in checks.check(text)["stock"]},
                         {"stock opener", "announcing", "false contrast", "question and answer"})

    def test_flags_what_a_voice_cannot_read(self):
        text = "Dr. Shaw spent £4.6m on 3.2 km."
        self.assertEqual(checks.check(text, tts=True)["unspoken"], ["Dr.", "£", "4.6m", "3.2"])
        self.assertEqual(checks.check("Doctor Shaw spent four point six million.", tts=True)["unspoken"], [])

    def test_flags_markup_and_changed_lines(self):
        self.assertEqual(checks.check("[music] Hello there.")["markup"], ["["])
        self.assertTrue(checks.check("We still make that blue.", locked="We still make that blue.")["locked_kept"])
        self.assertFalse(checks.check("We make that blue.", locked="We still make that blue.")["locked_kept"])


class Harness(unittest.TestCase):
    def test_blinding_and_report(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            raw, packets, key, votes, out = (Path(folder, name) for name in
                                             ("raw", "packets.json", "key.json", "votes.json", "report.json"))
            raw.mkdir()
            for arm in ("none", "v1.0.0", "working"):
                run.write_json(raw / f"{arm}.json", {
                    "status": "ok", "agent": "codex", "scenario": "reel-venus", "arm": arm, "repeat": 1,
                    "output": f"<script>Draft {len(arm)}.</script> Written by {arm}."})
            run.packets(argparse.Namespace(raw=raw, packets=packets, key=key, seed=1))
            self.assertNotRegex(read(packets), r"working|v1\.0\.0|none|Written by")
            keys = run.read_json(key)
            first, second = (entry["labels"] for entry in keys.values())
            self.assertEqual(list(first.values()), list(second.values())[::-1])

            judgments = {}
            for packet_id, entry in keys.items():
                label = {arm: letter for letter, arm in entry["labels"].items()}
                order = [[label["working"]], [label["none"], label["v1.0.0"]]]
                judgments[packet_id] = {"listen": order, "human": order, "worst_line": dict.fromkeys(entry["labels"], ""),
                                        "unsupported": {letter: ["x"] * (arm == "none") for arm, letter in label.items()},
                                        "lost": dict.fromkeys(entry["labels"], [])}
            run.write_json(votes, {"judge": "a person", "judgments": judgments})
            run.report(argparse.Namespace(raw=raw, key=key, judgments=[votes], output=out, verbose=False))
            result = run.read_json(out)
        self.assertEqual(result["preference"]["listen"]["working vs none"]["all"], {"wins": 2, "ties": 0, "losses": 0})
        self.assertEqual(result["preference"]["listen"]["v1.0.0 vs none"]["all"], {"wins": 0, "ties": 2, "losses": 0})
        self.assertEqual(result["per_draft"]["unsupported"], {"none": 1, "v1.0.0": 0, "working": 0})

    def test_nothing_runs_without_an_agreed_number(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(run, "call", return_value={"status": "ok", "output": "Hello."}) as call:
            args = argparse.Namespace(agent="codex", output=Path(folder), arm=["none"], split=["dev"], repeats=2,
                                      only=["reel-point-nemo"], model=None, effort=None, jobs=1, max_runs=1)
            with self.assertRaisesRegex(SystemExit, "needs 2 codex runs"):
                run.run(args)
            call.assert_not_called()
            args.max_runs = 2
            run.run(args)
            args.max_runs = 0  # Everything is finished, so running again needs no allowance.
            run.run(args)
            self.assertEqual(call.call_count, 2)

    def test_rejects_incomplete_judgments(self):
        good = {"listen": [["X"], ["Y"]], "human": [["X", "Y"]],
                **{field: {"X": [], "Y": []} for field in ("unsupported", "lost", "worst_line")}}
        self.assertEqual(run.parse_judgment(f"Here it is: {json.dumps(good)}", "XY"), good)
        with self.assertRaises(ValueError):
            run.parse_judgment(json.dumps({**good, "listen": [["X"]]}), "XY")


if __name__ == "__main__":
    unittest.main()
