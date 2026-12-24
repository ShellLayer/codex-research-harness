"""Fixed synthetic verification contract cases (not reviewer calibration)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import harness as h
import quality as q


class QualityContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.root = self.base / "study"
        h.initialize(self.root, "empirical")
        self.cli = Path(h.__file__).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def verify(self, stage=None):
        return q.verify(h, self.root, stage)

    def findings(self, stage=None):
        return {i["id"]: i for i in self.verify(stage)["findings"]}

    def get_state(self):
        return h.load(self.root / "state.json")

    def put_state(self, s):
        h.save(self.root / "state.json", s)

    def add(self, eid, kind, doc):
        rel = f"records/{eid}.json"
        h.save(self.root / rel, doc)
        h.add_evidence(self.root, eid, rel, kind, "Synthetic fixture")

    def ready(self):
        s = self.get_state()
        s.update(question="Synthetic methodological question", executor="synthetic-executor",
                 design={k: "Synthetic documented choice" for k in h.PROFILES["empirical"]})
        self.put_state(s)
        d = h.governance.propose_design(h, self.root, "D1", s["executor"], "Synthetic design")
        h.governance.decide(h, self.root, "D1", d["digest"], "synthetic-researcher", "approve",
                            "Synthetic approval", "2026-01-01")
        rows = [1, 0, 1, 0]
        self.add("D1", "data", {"synthetic": rows})
        self.add("E2", "code", {"synthetic": "sum(x), len(x)"})
        self.add("R1", "result", {"proportions": {"A": {"numerator": sum(rows), "denominator": len(rows)}}})
        self.add("M1", "manuscript", {"synthetic": "50% (2/4)"})
        s = self.get_state()
        s["stage"] = "ready"
        s["claims"] = [{"id": "C1", "statement": "Synthetic proportion 50% (2/4)",
                        "status": "supported", "evidence_ids": ["R1"],
                        "proportion": {"numerator": 2, "denominator": 4, "percent": 50,
                                       "record_id": "A", "evidence_id": "R1"}}]
        self.put_state(s)
        snap = h.snapshot(self.root)
        ratings = {c["id"]: {"score": 4, "status": "assessed",
                             "rationale": "Synthetic declared assessment",
                             "evidence_ids": ["D1", "E2", "R1", "M1"]}
                   for c in q.criteria("empirical")}
        ratings["empirical.mechanism"] = {"status": "not_applicable", "score": None,
                                          "rationale": "No additional mechanism/group claim in this synthetic artifact.",
                                          "evidence_ids": ["M1"]}
        s["review"] = {"reviewer": "synthetic-independent", "snapshot": snap, "verdict": "accept",
                       "quality_standard_version": q.STANDARD_VERSION,
                       "quality_standard_digest": q.standard_digest(),
                       "ratings": ratings, "findings": []}
        s["acceptance"] = {"researcher": "synthetic-researcher", "date": "2026-01-01", "snapshot": snap,
                           "quality_review_digest": h.digest(s["review"])}
        self.put_state(s)

    def test_three_visible_files_and_generated_standard(self):
        self.assertEqual({p.name for p in self.root.glob("*.md")},
                         {"AGENTS.md", "RESEARCH_STANDARD.md", "RESEARCH.md"})
        self.assertEqual((self.root / "RESEARCH_STANDARD.md").read_text(encoding="utf-8"), q.render_standard())
        self.assertEqual((self.cli.parent / "RESEARCH_STANDARD.md").read_text(encoding="utf-8"), q.render_standard())
        self.assertEqual(h.load(self.root / "standards.json")["quality_standard_digest"], q.standard_digest())

    def test_new_study_exploration_not_ready(self):
        initial = self.verify()
        self.assertTrue(initial["pass"])
        self.assertEqual(initial["disposition"], "continue_within_approved_scope")
        self.assertEqual(self.findings()["M02"]["status"], "evidence_insufficient")
        self.assertEqual(self.findings()["question"]["status"], "reviewer_required")
        self.assertFalse(self.verify("ready")["pass"])

    def test_positive_ready_verdict_requires_exact_review_binding(self):
        self.ready()
        v = self.verify()
        self.assertTrue(v["pass"])
        self.assertEqual(v["disposition"], "declared_ready_not_scientific_certification")
        self.assertEqual(self.findings()["M07"]["status"], "pass")
        self.assertEqual(self.findings()["empirical.mechanism"]["status"], "not_applicable")

    def test_negative_proportion_mismatch(self):
        self.ready()
        s = self.get_state()
        s["claims"][0]["proportion"]["denominator"] = 5
        self.put_state(s)
        self.assertFalse(self.verify("write")["pass"])
        self.assertEqual(self.findings("write")["M07"]["status"], "fail")

    def test_insufficient_denominator_is_not_a_pass(self):
        self.ready()
        s = self.get_state()
        del s["claims"][0]["proportion"]["denominator"]
        self.put_state(s)
        self.assertFalse(self.verify("write")["pass"])
        self.assertEqual(self.findings("write")["M07"]["status"], "evidence_insufficient")

    def test_unregistered_proportion_clearly_not_applicable(self):
        self.ready()
        s = self.get_state()
        del s["claims"][0]["proportion"]
        self.put_state(s)
        f = self.findings("write")["M07"]
        self.assertEqual(f["status"], "not_applicable")
        self.assertIn("unregistered prose not checked", f["evidence"][0])

    def test_low_criterion_blocks_even_if_other_scores_high(self):
        self.ready()
        s = self.get_state()
        for v in s["review"]["ratings"].values():
            if v.get("status") == "assessed":
                v["score"] = 5
        s["review"]["ratings"]["empirical.identification"]["score"] = 2
        s["acceptance"]["quality_review_digest"] = h.digest(s["review"])
        self.put_state(s)
        self.assertTrue(h.check(self.root, "ready")["pass"])  # legacy structural API only
        self.assertFalse(self.verify()["pass"])
        self.assertEqual(self.findings()["empirical.identification"]["status"], "fail")

    def test_insufficient_and_nonapplicable_required_reviews(self):
        self.ready()
        s = self.get_state()
        s["review"]["ratings"]["empirical.construct"] = {"status": "evidence_insufficient", "score": None,
                                                          "rationale": "Synthetic missing validation"}
        s["review"]["ratings"]["empirical.robustness"] = {"status": "not_applicable", "score": None,
                                                           "rationale": "Synthetic improper exception", "evidence_ids": ["R1"]}
        s["acceptance"]["quality_review_digest"] = h.digest(s["review"])
        self.put_state(s)
        f = self.findings()
        self.assertEqual(f["empirical.construct"]["status"], "evidence_insufficient")
        self.assertEqual(f["empirical.robustness"]["status"], "fail")
        self.assertFalse(self.verify()["pass"])

    def test_review_score_without_evidence_or_rationale_is_invalid(self):
        self.ready()
        s = self.get_state()
        s["review"]["ratings"]["theory"]["evidence_ids"] = ["not-recorded"]
        s["acceptance"]["quality_review_digest"] = h.digest(s["review"])
        self.put_state(s)
        self.assertEqual(self.findings()["theory"]["status"], "fail")
        self.assertFalse(self.verify()["pass"])

    def test_stale_review_and_exact_acceptance(self):
        self.ready()
        s = self.get_state()
        s["review"]["ratings"]["question"]["rationale"] = "Changed after acceptance"
        self.put_state(s)
        self.assertEqual(self.findings()["M10"]["status"], "evidence_insufficient")
        self.assertFalse(self.verify()["pass"])
        s["acceptance"]["quality_review_digest"] = h.digest(s["review"])
        s["review"]["quality_standard_digest"] = "stale"
        self.put_state(s)
        self.assertEqual(self.findings()["question"]["status"], "reviewer_required")
        self.assertFalse(self.verify()["pass"])

    def test_standard_drift_and_unpinning_are_detected(self):
        standard = self.root / "RESEARCH_STANDARD.md"
        with standard.open("a", encoding="utf-8") as f:
            f.write("Synthetic tamper")
        self.assertEqual(self.findings()["M09"]["status"], "fail")
        standard.write_text(q.render_standard(), encoding="utf-8")
        settings = h.load(self.root / "standards.json")
        del settings["quality_standard_version"]
        del settings["quality_standard_digest"]
        h.save(self.root / "standards.json", settings)
        self.assertEqual(self.findings()["M09"]["status"], "fail")

    def test_legacy_project_structural_compatibility_and_supplemental_review(self):
        settings = h.load(self.root / "standards.json")
        settings.pop("quality_standard_version")
        settings.pop("quality_standard_digest")
        h.save(self.root / "standards.json", settings)
        s = self.get_state()
        s.pop("quality_contract_version")
        self.put_state(s)
        (self.root / "RESEARCH_STANDARD.md").unlink()
        self.assertTrue(h.check(self.root)["pass"])
        self.assertTrue(self.verify()["legacy_unpinned"])
        self.assertEqual(self.findings()["M09"]["status"], "not_applicable")

    def test_cli_ready_positive_and_insufficient(self):
        self.ready()
        command = [sys.executable, str(self.cli), "verify", str(self.root)]
        proc = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        obj = json.loads(proc.stdout)
        self.assertEqual(obj["quality_review_digest"], h.digest(self.get_state()["review"]))
        s = self.get_state()
        s["acceptance"]["researcher"] = s["executor"]
        self.put_state(s)
        proc = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(self.findings()["M10"]["status"], "fail")
        s["acceptance"]["researcher"] = "synthetic-researcher"
        s["review"]["ratings"]["empirical.construct"] = {"status": "evidence_insufficient",
                                                          "rationale": "Synthetic missing evidence"}
        s["acceptance"]["quality_review_digest"] = h.digest(s["review"])
        self.put_state(s)
        proc = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(self.findings()["empirical.construct"]["status"], "evidence_insufficient")

    def test_recorded_stop_remains_valid_but_not_ready(self):
        s = self.get_state()
        s["executor"] = "synthetic-executor"
        self.put_state(s)
        self.add("E1", "source", {"synthetic": "Evidence is insufficient"})
        d = h.governance.propose_stop(h, self.root, "S1", s["executor"], "insufficient_evidence",
                                     "Synthetic stop note", ["E1"])
        h.governance.decide(h, self.root, "S1", d["digest"], "synthetic-researcher", "approve",
                            "Synthetic stop approval", "2026-01-01")
        result = self.verify()
        self.assertTrue(result["pass"])
        self.assertEqual(result["disposition"], "recorded_stop")
        self.assertEqual(result["outcome"], "insufficient_evidence")
        self.assertFalse(self.verify("ready")["pass"])

    def test_actual_cli_and_prospective_alpha(self):
        new = self.base / "other"
        proc = subprocess.run([sys.executable, str(self.cli), "init", str(new), "--method", "case", "--alpha", ".10"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(h.load(new / "standards.json")["significance_alpha"], .10)
        for stage, expected in (("explore", 0), ("ready", 1)):
            proc = subprocess.run([sys.executable, str(self.cli), "verify", str(new), "--stage", stage],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, expected, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["pass"], expected == 0)
            ids = {f["id"] for f in result["findings"]}
            self.assertIn("case.selection", ids)
            self.assertNotIn("empirical.construct", ids)


if __name__ == "__main__":
    unittest.main()
