"""Local, explicitly curated evidence-based learning. No model calls or sync."""
from __future__ import annotations
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

KINDS = {"method", "negative", "failure", "stop"}
CARD_FIELDS = {"id", "project_key", "kind", "title", "method", "tags", "scope",
               "lesson", "limitations", "evidence_ids", "proposer", "pattern_key"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def key(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("use a short opaque ASCII identifier")
    return value


def required_text(value, name, limit=1500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"missing or oversized {name}")
    return value.strip()


def private_root(path, create=False):
    root = Path(path).resolve()
    repo = Path(__file__).resolve().parent
    if root.is_relative_to(repo) or repo.is_relative_to(root):
        raise ValueError("learning library must be outside the harness repository")
    if any((p / ".git").exists() for p in (root, *root.parents)):
        raise ValueError("learning library cannot be inside a Git checkout")
    if any((p / "state.json").exists() for p in (root, *root.parents)):
        raise ValueError("use a separate private library, not a study directory")
    if create:
        root.mkdir(parents=True, exist_ok=False)
        for name in ("cards", "reviews"):
            (root / name).mkdir()
        (root / ".gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")
    if not all((root / n).is_dir() and (root / n).resolve() == root / n
               for n in ("cards", "reviews")):
        raise ValueError("initialize a private library first; no linked directories")
    return root


def write_new(path, obj):
    # Exclusive creation prevents silently replacing a prior reviewed record.
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def init_library(path):
    return {"created": str(private_root(path, create=True)),
            "meaning": "local library; no uploads or permission changes"}


def propose(h, project, library, card):
    root = private_root(library)
    if not isinstance(card, dict) or set(card) - CARD_FIELDS:
        raise ValueError("unexpected card fields; never copy private raw records")
    cid = key(card["id"])
    project_key = key(card["project_key"])
    state = h.load(Path(project) / "state.json")
    method = card["method"]
    if method != state["method"] or method not in h.PROFILES:
        raise ValueError("card method must match source project")
    if card["kind"] not in KINDS:
        raise ValueError("invalid card kind")
    if card["kind"] == "failure":
        key(card["pattern_key"])
    elif "pattern_key" in card:
        raise ValueError("pattern_key applies only to a failure card")
    tags = card["tags"]
    if not isinstance(tags, list) or not 1 <= len(tags) <= 12:
        raise ValueError("one to twelve tags required")
    tags = [required_text(x, "tag", 80) for x in tags]
    refs = card["evidence_ids"]
    if not isinstance(refs, list) or not refs or len(refs) != len(set(refs)):
        raise ValueError("unique source evidence IDs required")
    checked = h.check(project, "explore")
    if not checked["pass"]:
        raise ValueError("source evidence/state check failed: " + "; ".join(checked["errors"]))
    index = {e["id"]: e for e in state["evidence"]}
    if any(ref not in index for ref in refs):
        raise ValueError("unknown source evidence ID")
    hashes = sorted({index[ref]["sha256"] for ref in refs})
    # A candidate is not a verified method. Approval is a separate record.
    record = {"id": cid, "project_key": project_key, "kind": card["kind"],
              "method": method, "tags": tags,
              **{name: required_text(card[name], name) for name in
                 ("title", "scope", "lesson", "limitations", "proposer")},
              "source_snapshot": h.snapshot(Path(project)),
              "evidence_sha256": hashes}
    if card["kind"] == "failure":
        record["pattern_key"] = card["pattern_key"]
    write_new(root / "cards" / (cid + ".json"), record)
    return {"id": cid, "digest": h.digest(record), "status": "candidate",
            "meaning": "structural provenance only; independent content review required"}


def read_record(h, root, cid):
    folder = root / "cards"
    path = folder / (key(cid) + ".json")
    if path.resolve() != path or not path.is_file():
        raise ValueError("missing or linked card")
    record = h.load(path)
    if not isinstance(record, dict) or record.get("id") != cid:
        raise ValueError("invalid card record")
    return record


def review(h, library, cid, expected_digest, reviewer, decision, rationale, source_project=None):
    root = private_root(library)
    card = read_record(h, root, cid)
    reviewer = required_text(reviewer, "reviewer", 150)
    if reviewer.casefold() == card["proposer"].strip().casefold():
        raise ValueError("reviewer must differ from proposer")
    if expected_digest != h.digest(card):
        raise ValueError("card changed since review")
    if decision not in {"approve", "reject"}:
        raise ValueError("review decision must be approve or reject")
    checked_snapshot = None
    if decision == "approve":
        if source_project is None:
            raise ValueError("approval requires the original study; verify source before reuse")
        study = Path(source_project)
        state = h.load(study / "state.json")
        if (h.snapshot(study) != card["source_snapshot"]
                or state.get("method") != card["method"]
                or not set(card["evidence_sha256"]) <= {e["sha256"] for e in state["evidence"]}):
            raise ValueError("source snapshot or evidence no longer matches candidate")
        stage = "analysis" if card["kind"] in {"method", "negative"} else "explore"
        result = h.check(study, stage)
        if not result["pass"] or (card["kind"] == "stop" and not result["outcome"]):
            raise ValueError("source stage/provenance has not passed, or stop is unconfirmed")
        checked_snapshot = card["source_snapshot"]
    record = {"id": cid, "digest": expected_digest, "reviewer": reviewer,
              "source_snapshot_verified": checked_snapshot,
              "decision": decision, "rationale": required_text(rationale, "rationale")}
    write_new(root / "reviews" / (cid + ".json"), record)
    return {"id": cid, "status": decision,
            "meaning": "declared independent review; not authenticated or proof of correctness"}


def approved_cards(h, library):
    root = private_root(library)
    cards = []
    for path in sorted((root / "cards").glob("*.json")):
        card = read_record(h, root, path.stem)
        rp = root / "reviews" / path.name
        if not rp.is_file():
            continue
        if rp.resolve() != rp:
            raise ValueError("linked review")
        rev = h.load(rp)
        if rev.get("digest") != h.digest(card) or rev.get("id") != card["id"]:
            raise ValueError(f"stale review: {card['id']}")
        if rev.get("decision") == "approve":
            if (rev.get("source_snapshot_verified") != card["source_snapshot"]
                    or not rev.get("rationale") or not rev.get("reviewer")
                    or rev["reviewer"].strip().casefold() == card["proposer"].strip().casefold()):
                raise ValueError("invalid independent review")
            cards.append(card)
    return cards


def retrieve(h, library, query, method=None, limit=5):
    query = required_text(query, "query", 300).casefold()
    if method is not None and method not in h.PROFILES:
        raise ValueError("unknown research method")
    if type(limit) is not int or not 1 <= limit <= 10:
        raise ValueError("limit must be 1..10")
    terms = set(query.split())
    matches = []
    for c in approved_cards(h, library):
        if method and c["method"] != method:
            continue
        tags = " ".join(c["tags"]).casefold()
        body = " ".join(c[k] for k in ("title", "scope", "lesson", "limitations")).casefold()
        score = sum(2 * (t in tags) + (t in body) for t in terms)
        if score:
            matches.append((score, c))
    matches.sort(key=lambda x: (-x[0], x[1]["id"]))
    return {"matches": [c for _, c in matches[:limit]],
            "meaning": "keyword precedents only; re-check scope and source in the new study"}


def patterns(h, library):
    groups = defaultdict(list)
    for c in approved_cards(h, library):
        if c["kind"] == "failure":
            groups[(c["method"], c["pattern_key"])].append(c)
    result = []
    for (method, key_name), rows in sorted(groups.items()):
        # Distinct declared projects, evidence and source snapshots; duplicated
        # lessons or multiple reviews of the same artifact do not count twice.
        distinct = []
        for c in rows:
            if any(c["project_key"] == r["project_key"]
                   or c["source_snapshot"] == r["source_snapshot"]
                   or set(c["evidence_sha256"]) & set(r["evidence_sha256"])
                   for r in distinct):
                continue
            distinct.append(c)
        if len(distinct) >= 2:
            result.append({"method": method, "pattern_key": key_name,
                           "cards": [c["id"] for c in distinct], "status": "candidate_only"})
    return {"patterns": result, "meaning": "propose a rule; never enable or change standards automatically"}


def compare(h, fixture, baseline, candidate):
    outcomes = {"pass", "block", "not_assessable"}
    if not fixture.get("version") or not fixture.get("cases"):
        raise ValueError("versioned frozen cases required")
    cases = {}
    for c in fixture["cases"]:
        cid = key(c["id"])
        if (cid in cases or c["split"] not in {"tuning", "holdout"}
                or c["expected"] not in outcomes or type(c["critical"]) is not bool
                or (c["critical"] and c["expected"] != "block")):
            raise ValueError("invalid or duplicate evaluation case")
        cases[cid] = c
    fixture_digest = h.digest(fixture)
    for run in (baseline, candidate):
        if (not run.get("version") or run.get("fixture_digest") != fixture_digest
                or set(run["results"]) != set(cases)
                or not all(x in outcomes for x in run["results"].values())):
            raise ValueError("runs must use the same frozen cases and valid outcomes")
    if baseline["version"] == candidate["version"]:
        raise ValueError("name distinct baseline and candidate versions")
    report = {}
    for split in ("tuning", "holdout"):
        rows = [c for c in cases.values() if c["split"] == split]
        if not rows:
            report[split] = {"n": 0, "status": "not_assessable"}
            continue
        def metrics(run):
            res = run["results"]
            cells = {e: {p: 0 for p in sorted(outcomes)} for e in sorted(outcomes)}
            for c in rows:
                cells[c["expected"]][res[c["id"]]] += 1
            def rate(expected, predicted):
                found = [c for c in rows if c["expected"] == expected]
                return mean(res[c["id"]] == predicted for c in found) if found else None
            critical = [c for c in rows if c["critical"]]
            return {"exact": mean(res[c["id"]] == c["expected"] for c in rows),
                    "false_pass": rate("block", "pass"),
                    "false_block": rate("pass", "block"),
                    "insufficient_evidence_false_pass": rate("not_assessable", "pass"),
                    "critical_n": len(critical),
                    "critical_false_pass": mean(res[c["id"]] == "pass" for c in critical) if critical else None,
                    "confusion": cells}
        report[split] = {"n": len(rows), "baseline": metrics(baseline), "candidate": metrics(candidate)}
    return {"fixture_digest": fixture_digest, "baseline": baseline["version"],
            "candidate": candidate["version"], "splits": report,
            "meaning": "descriptive comparison of supplied outcomes, not independent evaluation or approval"}
