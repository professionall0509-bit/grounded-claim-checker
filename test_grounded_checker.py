import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from examples import EXAMPLES
from grounded_checker import check_claims


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        for example in EXAMPLES:
            with self.subTest(example=example["name"]):
                result, = check_claims(example["reference"], example["answer"])
                self.assertEqual(result["verdict"], example["verdict"])
                self.assertEqual(result["relation"], example["relation"])
                self.assertEqual(result["evidence"], example["reference"])

    def test_numeric_contradiction(self):
        result, = check_claims("Returns close after 30 days.", "Returns close after 60 days.")
        self.assertEqual((result["verdict"], result["relation"]), ("unsupported", "contradicts"))

    def test_missing_evidence(self):
        result, = check_claims("Lamps come in blue.", "Shipping is free.")
        self.assertEqual((result["verdict"], result["relation"]), ("unsupported", "no_evidence"))
        self.assertIsNone(result["evidence"])

    def test_empty_and_multiple_claims(self):
        self.assertEqual(check_claims("", "  "), [])
        self.assertEqual(check_claims("", "A lamp costs 5 dollars.")[0]["verdict"], "unsupported")
        results = check_claims("Lamps are blue.", "Lamps are blue. Shipping is free.")
        self.assertEqual([r["verdict"] for r in results], ["supported", "unsupported"])

    def test_reversed_roles_are_not_supported(self):
        result, = check_claims("Customers pay merchants.", "Merchants pay customers.")
        self.assertNotEqual(result["verdict"], "supported")

    def test_cli_inline_and_files(self):
        script = Path(__file__).with_name("grounded_checker.py")
        reference, answer = "Lamps are blue.", "Lamps are blue."
        def run(*args):
            return json.loads(subprocess.check_output([sys.executable, str(script), *args], text=True, encoding="utf-8"))
        inline = run("--reference", reference, "--answer", answer)
        with tempfile.TemporaryDirectory() as directory:
            ref_file, ans_file = Path(directory) / "ref.txt", Path(directory) / "answer.txt"
            ref_file.write_text(reference, encoding="utf-8")
            ans_file.write_text(answer, encoding="utf-8")
            self.assertEqual(inline, run("--reference-file", str(ref_file), "--answer-file", str(ans_file)))
            self.assertEqual(inline, run("--reference", reference, "--answer-file", str(ans_file)))


if __name__ == "__main__":
    unittest.main()
