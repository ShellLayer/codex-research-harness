"""Explicit decision records for research design and legitimate closure."""
from __future__ import annotations
from datetime import date
from pathlib import Path
from learning import key, required_text, write_new

STOP_REASONS = ("insufficient_evidence", "not_feasible", "no_credible_finding", "researcher_stop")


def decision_dir(root, create=True):
    root = Path(root).resolve()
    folder = root / "records" / "decisions"
    if folder.resolve() != folder:
        raise ValueError("decision folder must be inside the study, not linked")
    if create:
        folder.mkdir(exist_ok=True)
    return folder


def read_decision(h, root, ident, suffix):
    p = decision_dir(root, create=False) / (key(ident) + "." + suffix + ".json")
    if p.resolve() != p or not p.is_file():
        raise ValueError("missing or linked decision record")
    obj = h.load(p)
    if obj.get("id") != ident:
        raise ValueError("decision identifier mismatch")
    return obj


def propose_design(h, root, ident, proposer, reason):
    root = Path(root)
    state = h.load(root / "state.json")
    proposer = required_text(proposer, "proposer", 150)
    if state.get("closure"):
        raise ValueError("study is closed; preserve it and create a new research revision")
    if state.get("executor") != proposer or not h.check(root, "design")["pass"]:
        raise ValueError("design gate must pass and proposer must match executor")
    standards = h.load(root / "standards.json")
    doc = {"id": key(ident), "kind": "design", "proposer": proposer,
           "reason": required_text(reason, "reason"), "design_digest": h.design_digest(state, standards),
           "design": state["design"], "question": state["question"],
           "standards": standards, "method": state["method"]}
    write_new(decision_dir(root) / (ident + ".proposal.json"), doc)
    return {"id": ident, "digest": h.digest(doc), "status": "proposed"}


def propose_stop(h, root, ident, proposer, outcome, reason, refs):
    root = Path(root)
    state = h.load(root / "state.json")
    if state.get("closure") or outcome not in STOP_REASONS:
        raise ValueError("invalid stop outcome or study already closed")
    if state["executor"] != proposer or not proposer.strip():
        raise ValueError("proposer must match executor")
    if not h.check(root, "explore")["pass"]:
        raise ValueError("repair source provenance before proposing closure")
    known = {e["id"] for e in state["evidence"]}
    if not refs or len(refs) != len(set(refs)) or any(ref not in known for ref in refs):
        raise ValueError("stop requires evidence or a recorded feasibility/limitation note")
    doc = {"id": key(ident), "kind": "stop", "proposer": proposer,
           "outcome": outcome, "reason": required_text(reason, "reason"),
           "evidence_ids": refs, "snapshot": h.snapshot(root)}
    write_new(decision_dir(root) / (ident + ".proposal.json"), doc)
    return {"id": ident, "digest": h.digest(doc), "status": "proposed"}


def decide(h, root, ident, expected, researcher, decision, reason, date_iso):
    root = Path(root)
    state = h.load(root / "state.json")
    prop = read_decision(h, root, ident, "proposal")
    researcher = required_text(researcher, "researcher", 150)
    if researcher.casefold() == prop["proposer"].strip().casefold():
        raise ValueError("researcher must differ from proposer")
    if h.digest(prop) != expected or decision not in ("approve", "reject"):
        raise ValueError("stale proposal or invalid decision")
    if date.fromisoformat(date_iso).isoformat() != date_iso:
        raise ValueError("use ISO date")
    if state.get("closure"):
        raise ValueError("study already closed")
    if prop["kind"] == "design":
        if h.design_digest(state, h.load(root / "standards.json")) != prop["design_digest"]:
            raise ValueError("design changed since proposal")
        if not h.check(root, "design")["pass"]:
            raise ValueError("design gate not satisfied")
    elif prop["kind"] == "stop":
        if h.snapshot(root) != prop["snapshot"] or not h.check(root, "explore")["pass"]:
            raise ValueError("study changed since stop proposal")
    else:
        raise ValueError("unknown proposal kind")
    rec = {"id": ident, "proposal_digest": expected, "researcher": researcher,
           "date": date_iso, "decision": decision, "reason": required_text(reason, "reason")}
    write_new(decision_dir(root) / (ident + ".decision.json"), rec)
    if decision == "approve":
        pointer = {"researcher": researcher, "date": date_iso,
                   "decision_id": ident, "decision_digest": h.digest(rec)}
        if prop["kind"] == "design":
            pointer["digest"] = prop["design_digest"]
            previous = state.get("design_approval") or {}
            if previous and previous.get("digest") != pointer["digest"]:
                state.setdefault("deviations", []).append({
                    "description": "Design changed under decision " + ident,
                    "reason": prop["reason"], "status": "researcher_reviewed",
                    "previous_design_digest": previous.get("digest"),
                    "new_design_digest": pointer["digest"]})
                # New design after observed results is not prospective approval.
                # Explicitly require a new analysis/review; retain old files.
                state["stage"] = "design"
                state["prior_result_ids"] = [e["id"] for e in state["evidence"] if e["kind"] == "result"]
                state["prior_result_hashes"] = [e["sha256"] for e in state["evidence"] if e["kind"] == "result"]
                for claim in state["claims"]:
                    claim["status"] = "exploratory"
            state["design_approval"] = pointer
            state["review"] = None
            state["acceptance"] = None
        else:
            pointer.update(outcome=prop["outcome"], snapshot=prop["snapshot"])
            state["closure"] = pointer
        h.save(root / "state.json", state)
    return {"id": ident, "status": decision,
            "meaning": "record of declared researcher decision; not identity authentication"}


def verify(h, root, state, pointer, kind):
    try:
        prop = read_decision(h, root, pointer["decision_id"], "proposal")
        rec = read_decision(h, root, pointer["decision_id"], "decision")
        if (prop["kind"] != kind or rec["decision"] != "approve"
                or h.digest(prop) != rec["proposal_digest"]
                or h.digest(rec) != pointer["decision_digest"]
                or rec["researcher"] != pointer["researcher"]
                or rec["date"] != pointer["date"]
                or rec["researcher"].strip().casefold() == prop["proposer"].strip().casefold()
                or prop["proposer"] != state["executor"]):
            return False
        if kind == "design":
            return (prop["design_digest"] == pointer["digest"]
                    == h.design_digest(state, h.load(Path(root) / "standards.json")))
        return (prop["outcome"] == pointer["outcome"] in STOP_REASONS
                and prop["snapshot"] == pointer["snapshot"] == h.snapshot(Path(root)))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
