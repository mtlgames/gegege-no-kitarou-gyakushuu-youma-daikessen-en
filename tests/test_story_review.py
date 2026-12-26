"""The story pass is tied to the text (tools/story_review.py): a verdict stops counting when the script changes, and a
failed step never looks like an empty review queue. Runs on a copy of the script in a temporary folder.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join("work", "qa", "story")
OLD, NEW = "Leave it to me, Kitaro-san!", "Leave this to me, Kitaro-san!"
# qa_gate.py is the skill's (where tools/skill.py looks for it): a clone without it skips this and checks the rest
SKILL = os.environ.get("TRANSLATE_SKILL") or os.path.expanduser(
    "~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game")


@unittest.skipUnless(os.path.isfile(os.path.join(SKILL, "SKILL.md")), "the translate-retro-game skill is not installed")
class StoryReview(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tree = folder.name
        for name in ("script", "docs", "fonts"):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(self.tree, name))
        shutil.copy(os.path.join(ROOT, "glossary.md"), self.tree)
        os.makedirs(os.path.join(self.tree, "tools"))
        for name in os.listdir(os.path.join(ROOT, "tools")):
            if name.endswith(".py"):
                shutil.copy(os.path.join(ROOT, "tools", name), os.path.join(self.tree, "tools"))

    def run_tool(self, *cmd):
        done = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=self.tree, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8")
        return done.returncode, done.stdout + done.stderr

    def approve_all(self):
        """Chapters, manifest and an ok verdict each, as a finished story pass leaves them."""
        code, out = self.run_tool("tools/batches.py", "chapters")
        self.assertEqual(code, 0, out)
        code, out = self.run_tool("tools/skill.py", "qa_gate.py", "init", f"{BASE}/manifest.tsv", f"{BASE}/chapters",
                                  "--glob", "*.txt")
        self.assertEqual(code, 0, out)
        verdicts = os.path.join(self.tree, BASE, "verdicts")
        os.makedirs(verdicts)
        for name in os.listdir(os.path.join(self.tree, BASE, "chapters")):
            with open(os.path.join(verdicts, name[:-4] + ".tsv"), "w", encoding="utf-8", newline="\n") as f:
                f.write(f"{name[:-4]}\tok\ttest\n")

    def test_a_changed_line_needs_a_new_review(self):
        self.approve_all()
        code, out = self.run_tool("tools/story_review.py", "check")
        self.assertEqual(code, 0, out)

        path = os.path.join(self.tree, "script", "028.json")
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        line = next(e for e in (doc["entries"] if isinstance(doc, dict) else doc) if e.get("en") == OLD)
        line["en"] = NEW
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        code, out = self.run_tool("tools/batches.py", "lint")
        self.assertEqual(code, 0, out)  # the change is valid and fits: only the story pass can object

        code, out = self.run_tool("tools/story_review.py", "check")
        self.assertEqual(code, 1, out)
        self.assertIn("the script changed after the review", out)

    def test_a_failed_step_stops_the_review(self):
        self.approve_all()
        os.remove(os.path.join(self.tree, "docs", "synopsis.md"))
        for args in ((), ("check",)):
            code, out = self.run_tool("tools/story_review.py", *args)
            self.assertNotEqual(code, 0, out)
            self.assertIn("FAILED", out)
            self.assertNotIn("reviewing", out)


if __name__ == "__main__":
    unittest.main()
