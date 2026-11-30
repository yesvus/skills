import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_docs.py")
DIAGRAM = "```mermaid\nflowchart LR\n  a --> b\n```\n"


def run(files):
    with tempfile.TemporaryDirectory() as root:
        for rel, text in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        p = subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True)
        return p.returncode, p.stdout


class CheckDocsTest(unittest.TestCase):
    def test_small_layout_passes(self):
        code, out = run({"README.md": "# App\n\n## Architecture (Current)\n\n" + DIAGRAM})
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("ok"))

    def test_large_layout_passes(self):
        doc = ("# Architecture\n\n**Current**\n\n" + DIAGRAM +
               "\n## Target, tracked in #12\n" + DIAGRAM)
        code, out = run({"README.md": "# App\n", "docs/architecture/README.md": doc})
        self.assertEqual(code, 0, out)

    def test_missing_marker(self):
        code, out = run({"README.md": "# App\n\nSome text\n\n" + DIAGRAM})
        self.assertEqual(code, 1)
        self.assertIn("README.md:5:", out)

    def test_target_without_issue(self):
        code, out = run({"README.md": "## Target architecture\n\n" + DIAGRAM})
        self.assertEqual(code, 1)
        self.assertIn("issue reference", out)

    def test_mixed_marker(self):
        code, out = run({"README.md": "## Current and Target #3\n\n" + DIAGRAM})
        self.assertEqual(code, 1)
        self.assertIn("both", out)

    def test_no_diagram(self):
        code, out = run({"README.md": "# App\n\nNo diagram.\n"})
        self.assertEqual(code, 1)
        self.assertIn("no mermaid block", out)

    def test_example_inside_outer_fence_is_ignored(self):
        doc = "## Current\n\n" + DIAGRAM + "\n````markdown\n```mermaid\nx\n```\n````\n"
        code, out = run({"README.md": doc})
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
