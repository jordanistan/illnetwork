import copy
import json
import unittest
from pathlib import Path
from demo import summarize, render


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("synthetic-results.json").read_text(encoding="utf-8"))

    def test_expected_counts(self):
        counts, totals, decision = summarize(self.data)
        self.assertEqual(totals, {"CRITICAL": 1, "HIGH": 4, "MEDIUM": 2, "LOW": 1, "UNKNOWN": 1})
        self.assertEqual(counts["Secrets"]["HIGH"], 1)
        self.assertTrue(decision.startswith("HOLD"))

    def test_report_explicit_demo(self):
        report = render(self.data)
        self.assertIn("SYNTHETIC DEMO", report)
        self.assertIn("| All instances | 1 | 4 | 2 | 1 | 1 | 9 |", report)
        self.assertIn("No CI/CD gate", report)
        self.assertEqual(report, render(copy.deepcopy(self.data)))
        self.assertEqual(report, Path(__file__).with_name('SAMPLE_REPORT.md').read_text(encoding='utf-8'))

    def test_no_clean_claim(self):
        data = {"SyntheticDemo": True, "Results": [{"Vulnerabilities": [], "Misconfigurations": [], "Secrets": []}]}
        self.assertIn("coverage not established", summarize(data)[2])
        data["Results"][0]["Vulnerabilities"] = [{"Severity":"UNKNOWN"}]
        self.assertIn("unknown severity", summarize(data)[2])

    def test_real_or_unrecognized_fields_rejected(self):
        for modifier in (
            lambda d: d.update(SyntheticDemo=False),
            lambda d: d.update(ArtifactName="fictional"),
            lambda d: d["Results"][0]["Secrets"][0].update(ExtraField="placeholder"),
            lambda d: d["Results"][0]["Vulnerabilities"][0].update(Severity="UNRECOGNIZED"),
            lambda d: d["Results"][0]["Vulnerabilities"][0].update(Severity=["HIGH"]),
            lambda d: d["Results"][0].update(Vulnerabilities=None),
            lambda d: d["Results"][0].pop("Secrets"),
            lambda d: d.update(Results=[]),
        ):
            with self.subTest(modifier=modifier):
                candidate = copy.deepcopy(self.data)
                modifier(candidate)
                with self.assertRaises(ValueError):
                    summarize(candidate)

    def test_boundaries(self):
        data = copy.deepcopy(self.data)
        data["Results"][0]["Vulnerabilities"] = [{"Severity":"HIGH"}] * 501
        with self.assertRaises(ValueError):
            summarize(data)
        data["Results"] = data["Results"] * 11
        with self.assertRaises(ValueError):
            summarize(data)


if __name__ == "__main__":
    unittest.main()
