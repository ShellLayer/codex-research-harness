import copy
import tempfile
import unittest
from pathlib import Path

import harness as h
import governance as g
import learning as l


class LearningGovernanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.library = self.base / "private-library"
        l.init_library(self.library)
        self.study = self.new_study("synthetic-a", "a")

    def tearDown(self):
        self.temp.cleanup()

    def new_study(self, name, content):
        p = self.base / name
        h.initialize(p, "empirical")
        s = h.load(p / "state.json")
        s["executor"] = "synthetic-executor"
        s["question"] = "Synthetic question"
        s["design"] = {k: "synthetic choice " + content for k in h.PROFILES["empirical"]}
        h.save(p / "state.json", s)
        for eid, kind in (("E1", "data"), ("E2", "code"), ("E3", "result")):
            file = "records/" + eid + ".json"
            h.save(p / file, {"synthetic": True, "kind": kind, "case": content})
            h.add_evidence(p, eid, file, kind, "synthetic evidence")
        return p

    def card(self, cid, kind="method", project_key="p1"):
        c = {"id": cid, "project_key": project_key, "kind": kind, "method": "empirical",
             "title": "Unique denominator", "tags": ["denominator", "样本"],
             "scope": "Panel records", "lesson": "Check denominator before interpreting",
             "limitations": "Not a method for causal inference", "evidence_ids": ["E3"],
             "proposer": "synthetic-executor"}
        if kind == "failure":
            c["pattern_key"] = "sample_denominator"
        return c

    def add_card(self, cid, kind="method", study=None, project_key="p1", approve=True):
        study = study or self.study
        if kind in {"method", "negative"} and not h.check(study, "analysis")["pass"]:
            proposal = g.propose_design(h, study, "LearningD", "synthetic-executor", "test plan")
            g.decide(h, study, "LearningD", proposal["digest"], "synthetic-researcher",
                     "approve", "synthetic approval", "2026-01-01")
        cand = l.propose(h, study, self.library, self.card(cid, kind, project_key))
        if approve:
            l.review(h, self.library, cid, cand["digest"], "synthetic-reviewer",
                     "approve", "synthetic fixture checked independently", study)
        return cand

    def approve_design(self, ident="D1"):
        p = g.propose_design(h, self.study, ident, "synthetic-executor", "synthetic plan")
        return g.decide(h, self.study, ident, p["digest"], "synthetic-researcher",
                        "approve", "synthetic decision", "2026-01-01")

    def test_approved_only_and_method_filter(self):
        self.add_card("C1", approve=False)
        self.assertEqual(l.retrieve(h, self.library, "denominator")["matches"], [])
        self.add_card("C2", kind="negative")
        self.assertEqual([c["id"] for c in l.retrieve(h, self.library, "样本")["matches"]], ["C2"])
        self.assertEqual(l.retrieve(h, self.library, "denominator", "case")["matches"], [])

    def test_card_reject_and_duplicate(self):
        c = self.add_card("C1", approve=False)
        l.review(h, self.library, "C1", c["digest"], "synthetic-reviewer", "reject", "not reusable")
        self.assertEqual(l.retrieve(h, self.library, "denominator")["matches"], [])
        with self.assertRaises(FileExistsError):
            self.add_card("C1")

    def test_self_review_and_stale_digest(self):
        c = self.add_card("C1", approve=False)
        with self.assertRaises(ValueError):
            l.review(h, self.library, "C1", c["digest"], "SYNTHETIC-EXECUTOR", "approve", "self")
        with self.assertRaises(ValueError):
            l.review(h, self.library, "C1", "wrong", "synthetic-reviewer", "approve", "stale")

    def test_review_requires_original_unchanged_study(self):
        card = self.add_card("C1", approve=False)
        with self.assertRaises(ValueError):
            l.review(h, self.library, "C1", card["digest"], "reviewer", "approve", "reviewed")
        h.save(self.study / "records/E3.json", {"changed": True})
        with self.assertRaises(ValueError):
            l.review(h, self.library, "C1", card["digest"], "reviewer", "approve", "reviewed", self.study)

    def test_card_tampering_is_detected(self):
        self.add_card("C1")
        p = self.library / "cards/C1.json"
        v = h.load(p)
        v["lesson"] = "Fabricated"
        h.save(p, v)
        with self.assertRaisesRegex(ValueError, "stale review"):
            l.retrieve(h, self.library, "denominator")

    def test_missing_source_and_hash_drift(self):
        card = self.card("C1")
        card["evidence_ids"] = ["missing"]
        with self.assertRaises(ValueError):
            l.propose(h, self.study, self.library, card)
        h.save(self.study / "records/E3.json", {"changed": True})
        with self.assertRaises(ValueError):
            self.add_card("C2")

    def test_private_library_boundary_and_no_raw_copy(self):
        with self.assertRaises(ValueError):
            l.init_library(Path(h.__file__).resolve().parent / "public-learn-forbidden")
        with self.assertRaises(ValueError):
            l.init_library(self.study / "forbidden")
        self.add_card("C1")
        v = h.load(self.library / "cards/C1.json")
        self.assertNotIn("evidence_ids", v)
        self.assertNotIn("path", v)
        self.assertNotIn("synthetic-a", str(v))
        self.assertEqual(len(v["evidence_sha256"]), 1)
        self.assertTrue((self.library / ".gitignore").is_file())
        card = self.card("C2")
        card["raw_text"] = "should not be copied"
        with self.assertRaises(ValueError):
            l.propose(h, self.study, self.library, card)

    def test_distinct_failure_patterns_only(self):
        self.add_card("C1", "failure")
        self.add_card("C2", "failure", project_key="another-alias")
        # Same snapshot/evidence cannot become two independent lessons.
        self.assertEqual(l.patterns(h, self.library)["patterns"], [])
        other = self.new_study("synthetic-b", "b")
        self.add_card("C3", "failure", study=other, project_key="p2", approve=False)
        self.assertEqual(l.patterns(h, self.library)["patterns"], [])
        c = h.load(self.library / "cards/C3.json")
        l.review(h, self.library, "C3", h.digest(c), "synthetic-reviewer", "approve", "checked", other)
        self.assertEqual(l.patterns(h, self.library)["patterns"][0]["status"], "candidate_only")

    def test_retrieval_no_unrelated_or_unbounded(self):
        self.add_card("C1")
        self.assertEqual(l.retrieve(h, self.library, "unrelated")["matches"], [])
        with self.assertRaises(ValueError):
            l.retrieve(h, self.library, "", limit=5)
        with self.assertRaises(ValueError):
            l.retrieve(h, self.library, "denominator", limit=100)

    def test_design_needs_real_decision_record(self):
        s = h.load(self.study / "state.json")
        s["design_approval"] = {"researcher": "declared", "date": "2026-01-01",
                                "digest": h.design_digest(s, h.load(self.study / "standards.json"))}
        h.save(self.study / "state.json", s)
        self.assertFalse(h.check(self.study, "analysis")["pass"])
        self.approve_design()
        self.assertTrue(h.check(self.study, "analysis")["pass"])

    def test_rejected_and_self_approval(self):
        p = g.propose_design(h, self.study, "D1", "synthetic-executor", "synthetic")
        with self.assertRaises(ValueError):
            g.decide(h, self.study, "D1", p["digest"], "synthetic-executor",
                     "approve", "self", "2026-01-01")
        g.decide(h, self.study, "D1", p["digest"], "synthetic-researcher",
                 "reject", "not adequate", "2026-01-01")
        self.assertFalse(h.check(self.study, "analysis")["pass"])

    def test_stale_proposal_cannot_approve(self):
        p = g.propose_design(h, self.study, "D1", "synthetic-executor", "synthetic")
        s = h.load(self.study / "state.json")
        s["design"]["sample"] = "changed"
        h.save(self.study / "state.json", s)
        with self.assertRaises(ValueError):
            g.decide(h, self.study, "D1", p["digest"], "synthetic-researcher",
                     "approve", "stale", "2026-01-01")

    def test_changed_design_requires_fresh_result(self):
        self.approve_design()
        s = h.load(self.study / "state.json")
        s["design"]["sample"] = "new sample"
        s["claims"] = [{"id": "C1", "statement": "synthetic", "status": "supported", "evidence_ids": ["E3"]}]
        h.save(self.study / "state.json", s)
        self.approve_design("D2")
        s = h.load(self.study / "state.json")
        self.assertEqual(s["claims"][0]["status"], "exploratory")
        self.assertIn("no recorded results for current design", h.check(self.study, "analysis")["errors"])
        h.add_evidence(self.study, "DUP", "records/E3.json", "result", "old result under new ID")
        self.assertFalse(h.check(self.study, "analysis")["pass"])
        h.save(self.study / "records/E4.json", {"synthetic_new": True})
        h.add_evidence(self.study, "E4", "records/E4.json", "result", "new result")
        self.assertTrue(h.check(self.study, "analysis")["pass"])

    def test_tampered_decision_blocked(self):
        self.approve_design()
        p = self.study / "records/decisions/D1.decision.json"
        v = h.load(p)
        v["researcher"] = "different"
        h.save(p, v)
        self.assertFalse(h.check(self.study, "analysis")["pass"])

    def test_legitimate_stop_vs_publication_ready(self):
        p = g.propose_stop(h, self.study, "S1", "synthetic-executor",
                           "no_credible_finding", "insufficient evidence", ["E3"])
        with self.assertRaises(ValueError):
            g.decide(h, self.study, "S1", p["digest"], "synthetic-executor",
                     "approve", "self", "2026-01-01")
        g.decide(h, self.study, "S1", p["digest"], "synthetic-researcher",
                 "approve", "valid stop", "2026-01-01")
        check = h.check(self.study, "explore")
        self.assertTrue(check["pass"])
        self.assertEqual(check["outcome"], "no_credible_finding")
        self.assertFalse(h.check(self.study, "ready")["pass"])
        self.add_card("C1", "stop")
        s = h.load(self.study / "state.json")
        s["question"] = "changed after closure"
        h.save(self.study / "state.json", s)
        self.assertFalse(h.check(self.study, "explore")["pass"])

    def test_stop_needs_evidence_and_current_snapshot(self):
        with self.assertRaises(ValueError):
            g.propose_stop(h, self.study, "S1", "synthetic-executor",
                           "not_feasible", "no evidence", [])
        p = g.propose_stop(h, self.study, "S1", "synthetic-executor",
                           "not_feasible", "synthetic evidence", ["E1"])
        s = h.load(self.study / "state.json")
        s["question"] = "changed"
        h.save(self.study / "state.json", s)
        with self.assertRaises(ValueError):
            g.decide(h, self.study, "S1", p["digest"], "synthetic-researcher",
                     "approve", "stale", "2026-01-01")

    def test_fixed_comparison_and_insufficient_evidence(self):
        fixture = {"version": "synthetic", "cases": [
            {"id": "A", "split": "tuning", "expected": "pass", "critical": False},
            {"id": "B", "split": "holdout", "expected": "block", "critical": True},
            {"id": "C", "split": "holdout", "expected": "not_assessable", "critical": False},
            {"id": "D", "split": "holdout", "expected": "pass", "critical": False}]}
        d = h.digest(fixture)
        old = {"version": "old", "fixture_digest": d, "results": {k: "pass" for k in "ABCD"}}
        new = {"version": "new", "fixture_digest": d,
               "results": {"A": "pass", "B": "block", "C": "not_assessable", "D": "pass"}}
        r = l.compare(h, fixture, old, new)["splits"]["holdout"]
        self.assertEqual(r["baseline"]["critical_false_pass"], 1)
        self.assertEqual(r["candidate"]["critical_false_pass"], 0)
        self.assertEqual(r["candidate"]["insufficient_evidence_false_pass"], 0)
        self.assertEqual(r["candidate"]["false_block"], 0)
        altered = copy.deepcopy(fixture)
        altered["cases"][0]["expected"] = "block"
        with self.assertRaises(ValueError):
            l.compare(h, altered, old, new)

    def test_legacy_read_compatibility(self):
        s = h.load(self.study / "state.json")
        s.pop("governance_version")
        s.pop("closure")
        s["design_approval"] = {"researcher": "legacy", "date": "2026-01-01",
                                "digest": h.design_digest(s, h.load(self.study / "standards.json"))}
        h.save(self.study / "state.json", s)
        result = h.check(self.study, "analysis")
        self.assertTrue(result["pass"])
        self.assertTrue(any("legacy" in v for v in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
