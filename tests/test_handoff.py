import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import handoff  # noqa: E402

PACKET = """from: researcher
to: reviewer
id: demo

## Claim
x
## Evidence
x
## How to verify me
x
## What I did not verify
x
"""

VERDICT = """from: reviewer
to: coordinator
id: demo
verdict: GREEN

## My re-derivation
x
## Where I tried to break it
x
## What I could not verify
x
"""


class HandoffRules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def send(self, text):
        path = self.root / "message.md"
        path.write_text(text)
        return handoff.send(path, self.root)

    def test_a_claim_is_delivered_then_judged(self):
        self.assertEqual(self.send(PACKET), 0)
        self.assertEqual(self.send(VERDICT), 0)
        self.assertEqual(len(list((self.root / "archive").iterdir())), 2)

    def test_a_claim_cannot_skip_review(self):
        self.assertTrue(handoff.problems(PACKET.replace("to: reviewer", "to: coordinator"), self.root))

    def test_a_claim_needs_a_way_to_verify_it(self):
        text = PACKET.replace("## How to verify me\nx\n", "")
        self.assertIn("section 'How to verify me' is missing or empty", handoff.problems(text, self.root))

    def test_a_verdict_needs_a_claim(self):
        self.assertIn("no claim packet with id 'demo' was ever sent", handoff.problems(VERDICT, self.root))

    def test_red_needs_a_fix_path(self):
        self.send(PACKET)
        text = VERDICT.replace("GREEN", "RED").replace("to: coordinator", "to: researcher")
        self.assertEqual(handoff.problems(text, self.root), ["section 'Fix path' is missing or empty"])

    def test_the_committed_example_passes_its_own_rules(self):
        example = REPO / "example"
        messages = sorted((example / "archive").glob("*.md"))
        self.assertEqual(len(messages), 3)
        for message in messages:
            self.assertEqual(handoff.problems(message.read_text(), example), [], message.name)

    def test_the_example_data_is_reproducible(self):
        committed = (REPO / "example" / "requests.csv").read_bytes()
        script = self.root / "make_data.py"
        script.write_text((REPO / "example" / "make_data.py").read_text())
        subprocess.run([sys.executable, str(script)], check=True)
        self.assertEqual((self.root / "requests.csv").read_bytes(), committed)


if __name__ == "__main__":
    unittest.main()
