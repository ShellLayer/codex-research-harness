import json
import tempfile
import unittest
from pathlib import Path

import harness as h


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "study"
        h.initialize(self.root, "empirical")

    def tearDown(self):
        self.temp.cleanup()

    def state(self):
        return h.load(self.root / "state.json")

    def save(self, state):
        h.save(self.root / "state.json", state)

    def evidence(self, eid, kind, data):
        path = "records/" + eid + ".json"
        h.save(self.root / path, data)
        h.add_evidence(self.root, eid, path, kind, "Synthetic record")

    def complete_design(self):
        s = self.state()
        s.update(question="Synthetic demonstration?", executor="demo-executor")
        s["design"] = {k: "Synthetic documented choice" for k in h.PROFILES["empirical"]}
        self.save(s)
        proposal = h.governance.propose_design(h, self.root, "D1", "demo-executor", "Synthetic design")
        h.governance.decide(h, self.root, "D1", proposal["digest"], "demo-researcher",
                            "approve", "Synthetic research approval", "2026-01-01")
        self.evidence("E1", "data", {"synthetic": True})
        self.evidence("E2", "code", {"synthetic": True})
        self.evidence("E3", "result", {"proportions": {"A": {"numerator": 9, "denominator": 12}}})
        s = self.state()
        s["claims"] = [{"id": "C1", "statement": "Synthetic: 75% (9/12)",
                         "status": "supported", "evidence_ids": ["E3"],
                         "proportion": {"numerator": 9, "denominator": 12, "percent": 75,
                                        "record_id": "A", "evidence_id": "E3"}}]
        self.save(s)

    def ready(self):
        self.complete_design()
        self.evidence("M1", "manuscript", {"synthetic": True})
        s = self.state()
        s["stage"] = "ready"
        self.save(s)
        snap = h.snapshot(self.root)
        s["review"] = {"reviewer": "demo-independent", "snapshot": snap, "verdict": "accept",
                       "ratings": {k: {"score": 4, "rationale": "Synthetic fixture"} for k in h.RUBRIC},
                       "findings": []}
        s["acceptance"] = {"researcher": "demo-researcher", "date": "2026-01-01", "snapshot": snap}
        self.save(s)

    def test_initialize(self):
        self.assertTrue(h.check(self.root)["pass"])
        self.assertFalse(h.check(self.root, "design")["pass"])
        with self.assertRaises(FileExistsError):
            h.initialize(self.root, "case")

    def test_all_profiles(self):
        for method in h.PROFILES:
            path = Path(self.temp.name) / method
            h.initialize(path, method)
            self.assertTrue(h.check(path)["pass"])
            self.assertFalse(h.check(path, "analysis")["pass"])

    def test_design_freeze(self):
        self.complete_design()
        self.assertTrue(h.check(self.root, "analysis")["pass"])
        s = self.state()
        s["design"]["sample"] = "Changed without approval"
        self.save(s)
        self.assertFalse(h.check(self.root, "analysis")["pass"])

    def test_hash_drift(self):
        self.complete_design()
        h.save(self.root / "records/E1.json", {"changed": True})
        self.assertIn("E1: hash mismatch", h.check(self.root, "analysis")["errors"])

    def test_no_path_escape(self):
        outside = self.root.parent / "outside.json"
        outside.write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            h.add_evidence(self.root, "X", "../outside.json", "source", "row 1")
        with self.assertRaises(ValueError):
            h.add_evidence(self.root, "X", str(outside), "source", "row 1")

    def test_duplicate_id(self):
        self.evidence("E1", "source", {})
        with self.assertRaises(ValueError):
            h.add_evidence(self.root, "E1", "records/E1.json", "source", "row 1")

    def test_proportion_correct(self):
        self.complete_design()
        self.assertTrue(h.check(self.root, "write")["pass"])

    def test_proportion_wrong_denominator(self):
        self.complete_design()
        s = self.state()
        s["claims"][0]["proportion"]["denominator"] = 20
        s["claims"][0]["proportion"]["percent"] = 45
        self.save(s)
        self.assertFalse(h.check(self.root, "write")["pass"])

    def test_proportion_missing_denominator(self):
        self.complete_design()
        s = self.state()
        del s["claims"][0]["proportion"]["denominator"]
        self.save(s)
        self.assertIn("C1: proportion not assessable: missing numerator/denominator/percent",
                      h.check(self.root, "write")["errors"])

    def test_proportion_arithmetic(self):
        self.complete_design()
        s = self.state()
        s["claims"][0]["proportion"]["percent"] = 70
        self.save(s)
        self.assertFalse(h.check(self.root, "write")["pass"])

    def test_public_aggregate_fixture(self):
        self.complete_design()
        fixture = h.load(Path(__file__).resolve().parents[1] / "examples/denominator-evidence.json")
        self.evidence("FISAR", "result", fixture)
        s = self.state()
        cases = [("verifiable_after_policy", 297, 95.3), ("all_assessed_after_policy", 419, 67.5)]
        for key, n, p in cases:
            claim = {"id": key, "statement": "Reported aggregate", "status": "supported",
                     "evidence_ids": ["FISAR"], "proportion": {"numerator": 283, "denominator": n,
                     "percent": p, "record_id": key, "evidence_id": "FISAR"}}
            s["claims"].append(claim)
        self.save(s)
        self.assertTrue(h.check(self.root, "write")["pass"])
        s["claims"][-1]["proportion"]["percent"] = 95.3
        self.save(s)
        self.assertFalse(h.check(self.root, "write")["pass"])
        del s["claims"][-1]["proportion"]["denominator"]
        self.save(s)
        self.assertFalse(h.check(self.root, "write")["pass"])

    def test_invalid_claim_link(self):
        self.complete_design()
        s = self.state()
        s["claims"][0]["evidence_ids"] = ["nonexistent"]
        self.save(s)
        self.assertFalse(h.check(self.root, "write")["pass"])

    def test_ready_snapshot(self):
        self.ready()
        self.assertTrue(h.check(self.root, "ready")["pass"])
        s = self.state()
        s["claims"][0]["statement"] = "Changed after review"
        self.save(s)
        self.assertFalse(h.check(self.root, "ready")["pass"])

    def test_same_reviewer(self):
        self.ready()
        s = self.state()
        s["review"]["reviewer"] = s["executor"]
        self.save(s)
        self.assertFalse(h.check(self.root, "ready")["pass"])

    def test_critical_findings(self):
        self.ready()
        s = self.state()
        s["review"]["findings"] = [{"severity": "critical", "status": "open"}]
        self.save(s)
        self.assertFalse(h.check(self.root, "ready")["pass"])

    def test_review_missing_evidence_not_a_pass(self):
        self.ready()
        s = self.state()
        s["review"]["ratings"]["method"] = {"status": "not_applicable", "rationale": "synthetic exception"}
        self.save(s)
        self.assertFalse(h.check(self.root, "ready")["pass"])
        s["review"]["ratings"]["method"]["status"] = "not_assessable"
        self.save(s)
        self.assertFalse(h.check(self.root, "ready")["pass"])

    def test_no_significance_target(self):
        standards = h.load(self.root / "standards.json")
        standards["significance_alpha"] = 0.1
        h.save(self.root / "standards.json", standards)
        self.complete_design()
        self.assertTrue(h.check(self.root, "analysis")["pass"])
        standards["significance_alpha"] = 0.05
        h.save(self.root / "standards.json", standards)
        self.assertFalse(h.check(self.root, "analysis")["pass"])
        standards["no_outcome_optimization"] = False
        h.save(self.root / "standards.json", standards)
        self.assertFalse(h.check(self.root, "analysis")["pass"])

    def test_calibration(self):
        doc = {"evaluator_version": "v1", "rubric_version": "v1",
               "cases": [{"id": "A", "split": "holdout", "expert": 1, "scores": [1, 4, 2], "critical": True}]}
        r = h.calibration(doc)["metrics"]
        self.assertEqual(r["holdout"]["critical_false_pass_rate"], 1)
        self.assertEqual(r["holdout"]["within_one_point_repeat_stability"], 0)
        self.assertEqual(r["tuning"]["status"], "not_assessable")
        doc["cases"].append(doc["cases"][0])
        with self.assertRaises(ValueError):
            h.calibration(doc)

    def test_rule_promotion(self):
        findings = [{"id": "1", "rule_key": "denominator", "artifact_id": "a", "confirmed": True},
                    {"id": "2", "rule_key": "denominator", "artifact_id": "a", "confirmed": True}]
        self.assertEqual(h.rule_candidates(findings), [])
        findings.append({"id": "3", "rule_key": "denominator", "artifact_id": "b", "confirmed": True})
        self.assertEqual(h.rule_candidates(findings)[0]["status"], "candidate_only")


if __name__ == "__main__":
    unittest.main()
