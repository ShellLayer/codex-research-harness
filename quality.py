"""Versioned quality criteria and structured verification; no scientific inference."""
from __future__ import annotations

import hashlib
from pathlib import Path

STANDARD_VERSION = "research-quality-1.0.0"

# Rule ID, title, earliest required stage, corrective action. Scope is deliberately
# narrow: these checks validate the registered artifacts, not the research truth.
MACHINE = (
    ("M01", "Reporting and integrity settings", "explore", "Restore integrity settings and record prospective reporting preferences."),
    ("M02", "Registered evidence integrity", "explore", "Resolve missing, changed, escaped or duplicate evidence; do not overwrite original data."),
    ("M03", "Closure decisions", "explore", "Reconcile the actual researcher decision and snapshot; never fabricate a decision."),
    ("M04", "Documented question and design", "design", "Specify the research question, method choices and accountable executor."),
    ("M05", "Frozen design and evidence", "analysis", "Obtain actual design approval and record current-design evidence/results/deviations."),
    ("M06", "Claim-to-evidence links", "write", "Register claims with exact source locators; distinguish supported, exploratory and unassessable."),
    ("M07", "Registered proportion arithmetic", "write", "Recover numerator, denominator and independent evidence, then recompute the proportion."),
    ("M08", "Review and acceptance structure", "ready", "Obtain independent review and researcher acceptance of the same snapshot."),
    ("M09", "Pinned quality standard", "explore", "Restore the pinned standard or start an explicitly approved standard revision; do not silently replace it."),
)

# Each score has a literal anchor: 1=deficient ... 5=exemplary. The machine does
# not assign scores. All universal and selected-method items must be assessed at
# readiness; exceptions are limited to explicitly conditional criteria.
def criterion(key, title, anchors, evidence, action, conditional=False):
    return {"id": key, "title": title, "anchors": anchors, "evidence": evidence,
            "next_action": action, "conditional": conditional}


COMMON = (
    criterion("question", "Research question and contribution",
        ("No identifiable question or contribution.", "Broad question; novelty asserted without contrast.",
         "Specific question and plausible contribution; closest work insufficiently compared.",
         "Clear consequential question; closest work compared and increment demonstrated.",
         "Independent counterexamples and scope tests sharpen a convincing and bounded increment."),
        "Question, closest literature and contribution contrast.", "Clarify the unanswered question and demonstrate the incremental contribution."),
    criterion("theory", "Theory and mechanism",
        ("Unfalsifiable or contradictory explanation.", "Constructs or links are ambiguous; mechanism asserted.",
         "Coherent mechanism but weak alternatives or boundary conditions.",
         "Defined constructs, explicit mechanism, competing explanation and boundary condition.",
         "Discriminating predictions and counterevidence systematically challenge the mechanism."),
        "Construct definitions, mechanism and competing explanations.", "Clarify causal logic and test a discriminating alternative."),
    criterion("method", "Methodological fit",
        ("Design cannot answer the stated question.", "Major unit, sampling, model or design mismatch.",
         "Compatible design with unresolved material restrictions.",
         "Design fits the question and evidence; assumptions and limitations are addressed.",
         "Competing designs and failure conditions are systematically checked and justified."),
        "Design and actual implementation.", "Align the unit, design and claim; resolve major design gaps."),
    criterion("provenance", "Data and citation fidelity",
        ("Fabricated or materially misattributed source/result.", "Major provenance gaps or source claims misrepresented.",
         "Sources mostly traceable, but important checks incomplete.",
         "Every key claim and number traces to verified sources; exclusions and limitations documented.",
         "Independent rechecks of key sources and calculations confirm fidelity, including counterevidence."),
        "Original locators, data lineage, citation checks and source verification.", "Verify primary sources and correct unsupported/misattributed claims."),
    criterion("interpretation", "Interpretation and result integrity",
        ("Claims reverse or invent the result.", "Overclaimed causality, selective reporting or subgroup significance fallacy.",
         "Main estimate interpreted plausibly; uncertainty or nulls incompletely reported.",
         "Magnitude, uncertainty, nulls, alternative explanations and causal limits are accurately stated.",
         "Substantive effect and decision-relevant sensitivity are independently reconciled."),
        "Result tables, nulls, estimates, uncertainty and claim ledger.", "Reconcile conclusions with effect sizes, uncertainty and design; report all material results."),
    criterion("reproducibility", "Reproducibility and auditability",
        ("Outputs cannot be traced to any credible procedure.", "Key steps or inputs missing; result not reproducible.",
         "Most steps documented; independent reconstruction still limited.",
         "Authorized inputs, transformations, versions and outputs independently reproduce key results or process.",
         "Clean rerun or independent reconstruction and discrepancy log establish broad auditability."),
        "Versioned code or qualitative process records, data dictionary, rerun evidence.", "Independently recompute or reconstruct key evidence; document access limits."),
    criterion("communication", "Academic communication",
        ("Misleading or incoherent argument.", "Major mismatch between narrative, tables and conclusion.",
         "Readable argument with material ambiguity or redundancy.",
         "Clear scholarly argument with consistent claims, tables, references and scope.",
         "Precise, economical argument survives independent consistency and counterargument review."),
        "Manuscript/output, references, tables/figures.", "Repair inconsistency and strengthen question-to-evidence-to-conclusion flow."),
)

METHODS = {
    "empirical": (
        criterion("empirical.construct", "Construct validity and measurement",
            ("Measure contradicts the construct.", "Proxy lacks justification or mixes substantively different concepts.",
             "Plausible proxy but validation incomplete.", "Measures match construct, unit, denominator and time; defensible validation and alternatives.",
             "Triangulated measures test validity and demonstrate sensitivity to reasonable choices."),
            "Operationalization, sample/units and independent validation.", "Validate proxies, denominators and temporal alignment; do not equate proxy with construct."),
        criterion("empirical.identification", "Identification and scope of inference",
            ("Causal or associational claim incompatible with design.", "Key confounding/selection/assumptions unaddressed.",
             "Reasonable estimand but unresolved identification or selection threats.",
             "Estimand and comparison clearly justified; threats tested or scope explicitly limited to descriptive/associational inference.",
             "Alternative credible identification or falsification corroborates bounded inference."),
            "Estimand, model/design, timing and diagnostics.", "Identify confounding, selection, inference assumptions or narrow the claim."),
        criterion("empirical.robustness", "Model fit, inference and robustness",
            ("Model or inference invalid for the data.", "Major dependence, uncertainty, missingness or sensitivity issues ignored.",
             "Core model usable; important reasonable specifications untested.",
             "Model, uncertainty, sample choices and sensitivity address substantive threats and report nulls.",
             "Independent reruns and adversarial sensitivity establish credible stability or reveal explicit boundaries."),
            "Code/results, diagnostic and sensitivity outputs.", "Run justified diagnostics/robustness; preserve non-significant results."),
        criterion("empirical.mechanism", "Additional claims of mechanism or heterogeneity (conditional)",
            ("Mechanism/group difference asserted from a misleading test.", "Indirect or subgroup results confused with a direct test.",
             "Plausible mechanism or heterogeneity but discrimination incomplete.",
             "Where claimed, mechanism/group differences have suitable direct tests and uncertainty; scope explicit.",
             "Independent sensitivity and rival explanations establish what the tests can and cannot distinguish."),
            "Predefined hypotheses, direct mechanism/heterogeneity tests and relevant evidence; if no such claim, record why.",
            "Test the claimed difference directly or limit the interpretation.", conditional=True),
    ),
    "case": (
        criterion("case.selection", "Case selection and bounds",
            ("Cases chosen to fit conclusion; no defined unit.", "Selection or comparison poorly justified.",
             "Plausible cases and units but context or representativeness unclear.",
             "Case boundaries, selection logic and comparison are transparent; generalization calibrated.",
             "Rival or negative cases deliberately contrast predictions and boundary conditions."),
            "Selection rationale, units, case context and contrasts.", "Document selection, units, negative cases and permissible generalization."),
        criterion("case.trace", "Process evidence, coding and triangulation",
            ("Events/quotes invented or coding detached from source.", "Source, timing or coding trace missing.",
             "Traceable sources but limited triangulation/coding consistency.",
             "Actor-event-time-source coding linked to propositions; triangulation and ambiguities preserved.",
             "Independent coding or source cross-check resolves/reports disagreement with auditable evidence."),
            "Dated case records, coding trail, source locators and comparisons.", "Build a source-linked event/quote trace; independently check coding and rivals."),
    ),
    "network": (
        criterion("network.boundaries", "Network construction and measurement",
            ("Nodes or ties do not represent the claimed network.", "Boundary, temporal window or missing links materially distorted.",
             "Defensible nodes/ties; uncertainty around boundaries or weights remains.",
             "Nodes, ties, direction, weights, windows and missingness justified and validated.",
             "Alternative construction and temporal/boundary tests demonstrate exactly where conclusions hold."),
            "Network definition and underlying edge/node evidence.", "Audit edge construction, boundaries, direction, windows and duplicates."),
        criterion("network.inference", "Dependencies and dynamic/network inference",
            ("Analysis treats dependent observations as independent without justification.", "Major dependence or selection ignored.",
             "Plausible model but temporal/network assumptions insufficiently tested.",
             "Model and uncertainty suit network dependence; alternative mechanisms and sensitivity considered.",
             "Independent re-estimation and alternative network definitions/models delimit credible inference."),
            "Network model, diagnostics, sensitivity and temporal ordering.", "Address dependence, selection and alternative network specifications."),
    ),
    "simulation": (
        criterion("simulation.rules", "Agent rules, calibration and mechanism",
            ("Rules hard-code the desired outcome or contradict mechanism.", "Rules/parameters opaque or unjustified.",
             "Mechanism and rules documented; calibration insufficient.",
             "Rules, parameters, calibration and emergence vs imposed outcomes are transparently justified.",
             "Rival rules and calibrated variants discriminate mechanisms and expose failure conditions."),
            "Rule specification, parameters, calibration data or rationale.", "Audit mechanisms, rules and calibration without targeting a desired result."),
        criterion("simulation.validation", "Simulation validation and sensitivity",
            ("No executable or verifiable simulation.", "Single seed or untested implementation drives result.",
             "Runnable model and some validation; important sensitivity incomplete.",
             "Verification, validation, repeated seeds and parameter sensitivity support bounded conclusions.",
             "Independent reproductions and stress tests check emergent patterns against external evidence."),
            "Model code, repeated seed outputs, validation and sensitivity runs.", "Reproduce and test seeds, implementation, assumptions and external validity."),
    ),
    "proposal": (
        criterion("proposal.problem", "Real problem and funded-project distinction",
            ("No real problem or false policy/funded-project claim.", "Policy slogan or generic novelty without problem evidence.",
             "Specific plausible problem; closest projects or real cases insufficiently verified.",
             "Original policy/problem evidence and neighboring projects support a distinct management question.",
             "Competing explanations, negative cases and close projects sharply establish consequential scope."),
            "Policy originals, cases, closest funded titles and verified distinction.", "Ground the question in real evidence and compare closest funded work."),
        criterion("proposal.design", "Coherent feasible research program",
            ("Design cannot address the proposal question.", "Disconnected work packages or unsupported feasibility.",
             "Coherent overall design but important access or evidence assumptions unresolved.",
             "Linked research questions, suitable qualitative/quantitative evidence and feasible design; limitations explicit.",
             "A pilot or counterevidence tests the most fragile assumptions and justifies contingency/stop rules."),
            "Research plan, feasibility/pilot evidence and methods.", "Connect research questions and methods; test fragile assumptions and define fallback."),
    ),
}


def criteria(method):
    return (*COMMON, *METHODS[method])


def render_standard():
    lines = ["# Research quality standard", "", f"Version: {STANDARD_VERSION}", "",
             "This common standard defines acceptable research outcomes, not a workflow or publication guarantee.",
             "The same standard applies across projects. Only the selected method profile is activated.", "",
             "## 1. Non-negotiable integrity", "",
             "- No fabricated, manipulated, misattributed or selectively reported data, citations, approvals or results.",
             "- Preserve original data; register source locators and hashes. Report nulls, deviations and counterevidence.",
             "- Key numbers and substantive claims must be traceable; independently recompute or reconstruct each key result.",
             "- Distinguish research evidence from interpretation; never convert association into causality or absence of evidence into absence.",
             "- Evidence insufficiency is not zero and never a pass. No average score compensates for a critical deficiency.",
             "- Researcher owns approval, major design changes and stopping; an independent reviewer evaluates the frozen snapshot.",
             "- Never optimize for statistical significance, desired outcomes, reviewer score or publication acceptance.", "",
             "### Machine-observable checks", "",
             "These checks verify registered structures, hashes and supported arithmetic only. They cannot infer unregistered claims, scientific truth, novelty or ethics.", ""]
    for ident, title, stage, action in MACHINE:
        lines.append(f"- **{ident} {title}** (from {stage}): {action}")
    lines += ["- **M10 Exact quality review acceptance** (ready): the actual researcher acceptance must identify the digest of the exact independent review and differ from the executor.", "", "## 2. Anchored reviewer quality criteria", "",
              "Use integers 1–5 on assessable evidence, with criterion-specific anchors below. Scores >=4 are required for each applicable criterion at final verification; 3 means revise, 1–2 means serious deficiency. These are provisional acceptance policy, not calibrated publication predictions. No score is allowed when evidence is insufficient. Only conditional items may be not applicable, with a justified evidence-linked reason.", "",
              "An independent reviewer provides a rationale and evidence IDs for each assessment. An explicit researcher acceptance must bind the exact review. Disagreement or unresolved serious findings block readiness.", ""]
    for heading, entries in [("Common criteria", COMMON), *[(m.title() + " profile", c) for m, c in METHODS.items()]]:
        lines += [f"### {heading}", ""]
        for c in entries:
            lines += [f"**{c['id']} — {c['title']}**", "",
                      *[f"{n}. {a}" for n, a in enumerate(c["anchors"], 1)], "",
                      f"Evidence: {c['evidence']}", f"Next action when not met: {c['next_action']}", ""]
    lines += ["## 3. Customizable local preferences", "",
              "- Default reporting alpha: 0.05. A researcher may choose 0.10 prospectively for a weaker evidence convention (or another defensible level). Report exact estimates, uncertainty and nulls.",
              "- R is preferred for statistical work; Python and appropriate alternatives are acceptable. Record versions and exact reproducibility commands.",
              "- Keep raw inputs immutable; store derived data, code, literature, manuscripts and records in separate local directories. Never upload private or licensed research to this public framework.",
              "- Document style, target journal, data locations and project-specific constraints in RESEARCH.md. User preferences cannot weaken integrity requirements.",
              "- Numerical preferences belong in the machine-managed standards.json, frozen with the approved design. Changes after approval require a recorded new decision and fresh analysis.", "",
              "## Verification result", "",
              "Run the unified verify command. Machine status, reviewer assessment and evidence insufficiency/not-applicability are separate. A recorded stop is a valid outcome; a machine pass or declared acceptance is not proof of scientific correctness. Human calibration and independent evidence remain essential.", ""]
    return "\n".join(lines)


def standard_digest():
    return hashlib.sha256(render_standard().encode("utf-8")).hexdigest()


def standard_matches(root, settings):
    """Legacy specifications have no quality pin; keep their checks intact."""
    pinned = "quality_standard_version" in settings or "quality_standard_digest" in settings
    if not pinned:
        return None
    if (settings.get("quality_standard_version") != STANDARD_VERSION
            or settings.get("quality_standard_digest") != standard_digest()):
        return False
    try:
        doc = (Path(root) / "RESEARCH_STANDARD.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False
    return doc == render_standard()


def verify(h, root, stage=None):
    root = Path(root)
    state, standards = h.load(root / "state.json"), h.load(root / "standards.json")
    check = h.check(root, stage)
    level = h.STAGES.index(check["stage"])
    method = state["method"]
    items = []
    machine_context = {
        "M01": {"record": "standards.json", "alpha": standards.get("significance_alpha"),
                "report_nulls": standards.get("report_nulls"), "no_outcome_optimization": standards.get("no_outcome_optimization")},
        "M02": {"record": "state.json", "registered": [{"id": e["id"], "kind": e["kind"], "locator": e["locator"]}
                                                         for e in state["evidence"]]},
        "M03": {"record": "state.json / records/decisions", "closure": state.get("closure")},
        "M04": {"record": "state.json", "method": method, "design_fields": list(h.PROFILES.get(method, ()))},
        "M05": {"record": "state.json / records/decisions", "approval": state.get("design_approval"),
                "result_ids": [e["id"] for e in state["evidence"] if e["kind"] == "result"]},
        "M06": {"record": "state.json", "claims": [{"id": c["id"], "status": c["status"], "evidence_ids": c["evidence_ids"]}
                                                   for c in state["claims"]]},
        "M07": {"record": "state.json", "checked_scope": [c["id"] for c in state["claims"]
                    if c.get("proportion") is not None and c.get("status") in {"supported", "contradicted"}]},
        "M08": {"record": "state.json", "snapshot": h.snapshot(root),
                "review_snapshot": (state.get("review") or {}).get("snapshot"),
                "acceptance_snapshot": (state.get("acceptance") or {}).get("snapshot")},
        "M09": {"record": "RESEARCH_STANDARD.md / standards.json", "version": standards.get("quality_standard_version"),
                "digest": standards.get("quality_standard_digest")}
    }
    for ident, title, minimum, action in MACHINE:
        faults = check["machine_issues"].get(ident, [])
        due = level >= h.STAGES.index(minimum)
        # Even early-stage records already supplied must be internally coherent.
        if faults:
            status = "fail" if any(f["status"] == "fail" for f in faults) else "evidence_insufficient"
        elif ident == "M09" and standard_matches(root, standards) is None:
            status = "not_applicable"
        elif ident == "M03" and not state.get("closure"):
            status = "not_applicable"
        elif ident == "M02" and not state["evidence"]:
            status = "evidence_insufficient"
        elif ident == "M06" and not state["claims"]:
            status = "evidence_insufficient"
        elif ident == "M07" and not any(c.get("proportion") is not None and c.get("status") in {"supported", "contradicted"}
                                       for c in state["claims"]):
            status = "not_applicable"
        elif not due and ident not in {"M06", "M07"}:
            status = "not_applicable"
        else:
            status = "pass"
        # An empty initial study is not a blocked exploration. Existing faulty
        # records, however, block at any stage regardless of milestone.
        required = bool(faults) or (due and ident not in {"M02", "M03", "M07", "M09"})
        if ident == "M02":
            required = bool(faults) or bool(state["evidence"]) or level >= h.STAGES.index("analysis")
        elif ident == "M03":
            required = bool(faults) or bool(state.get("closure"))
        elif ident == "M06":
            required = required or bool(state["claims"])
        elif ident == "M07":
            required = bool(faults) or bool(machine_context[ident]["checked_scope"])
        elif ident == "M09":
            required = bool(faults) or standard_matches(root, standards) is not None
        items.append({"id": ident, "title": title, "mode": "machine", "required_now": required,
                      "status": status, "checked": machine_context[ident], "evidence": faults or (
                          ["Legacy standard not pinned; verify applies the current standard as a supplementary review."] if ident == "M09" and status == "not_applicable"
                          else ["No registered supported/contradicted structured proportion; unregistered prose not checked."] if ident == "M07" and status == "not_applicable"
                          else ["Scope: registered local artifacts only."]),
                      "next_action": action if status in {"fail", "evidence_insufficient"} else None})
    review = state.get("review") or {}
    current = h.snapshot(root)
    known = {e["id"] for e in state["evidence"]}
    bound = (bool(review.get("reviewer")) and bool(state.get("executor"))
             and review["reviewer"].strip().casefold() != state["executor"].strip().casefold()
             and review.get("snapshot") == current
             and review.get("quality_standard_version") == STANDARD_VERSION
             and review.get("quality_standard_digest") == standard_digest())
    ratings = review.get("ratings", {}) if bound else {}
    for c in criteria(method):
        assessment = ratings.get(c["id"], {})
        rationale = assessment.get("rationale")
        refs = assessment.get("evidence_ids")
        good_refs = isinstance(refs, list) and bool(refs) and all(isinstance(ref, str) and ref in known for ref in refs)
        rationale_ok = isinstance(rationale, str) and bool(rationale.strip())
        score = assessment.get("score")
        stated = assessment.get("status")
        if not assessment:
            status = "reviewer_required"
        elif stated in {"not_assessable", "evidence_insufficient"}:
            status = "evidence_insufficient" if score is None and rationale_ok else "fail"
        elif stated == "not_applicable":
            status = "not_applicable" if c["conditional"] and rationale_ok and good_refs and score is None else "fail"
        elif stated != "assessed" or not rationale_ok or not good_refs or type(score) is not int or not 1 <= score <= 5:
            status = "fail"
        else:
            status = "pass" if score >= 4 else "fail"
        items.append({"id": c["id"], "title": c["title"], "mode": "reviewer", "required_now": level >= 4 and not bool(check["outcome"]),
                      "status": status, "score": score, "anchor": c["anchors"][score - 1] if type(score) is int and 1 <= score <= 5 else None,
                      "rationale": rationale if rationale_ok else None, "evidence": refs if good_refs else [c["evidence"]],
                      "next_action": (None if status in {"pass", "not_applicable"}
                                      else "Obtain independent assessment: " + c["evidence"] if status == "reviewer_required"
                                      else "Recover missing evidence: " + c["evidence"] if status == "evidence_insufficient"
                                      else c["next_action"])})
    # Bind final acceptance to the exact independent quality review as well as
    # the old frozen state snapshot. Existing check stays a structural API.
    if level >= 4:
        acceptance = state.get("acceptance") or {}
        researcher = acceptance.get("researcher", "")
        self_acceptance = bool(researcher.strip()) and researcher.strip().casefold() == state["executor"].strip().casefold()
        accepted_review = (bound and not self_acceptance and bool(researcher.strip())
                           and acceptance.get("quality_review_digest") == h.digest(review))
        items.append({"id": "M10", "title": "Exact quality review acceptance", "mode": "machine",
                      "required_now": True, "status": "pass" if accepted_review else ("fail" if self_acceptance else "evidence_insufficient"),
                      "evidence": ["Researcher acceptance must identify the exact review digest and differ from the executor."],
                      "next_action": None if accepted_review else "Obtain and record the actual researcher decision on this exact quality review."})
    blocked = [i for i in items if i["required_now"] and i["status"] not in {"pass", "not_applicable"}]
    if check["outcome"] and not blocked:
        disposition = "recorded_stop"
    elif any(i["status"] == "fail" for i in blocked):
        disposition = "repair_or_propose_stop"
    elif blocked:
        disposition = "obtain_evidence_or_review_or_propose_stop"
    elif level >= 4:
        disposition = "declared_ready_not_scientific_certification"
    else:
        disposition = "continue_within_approved_scope"
    return {"standard_version": STANDARD_VERSION, "standard_digest": standard_digest(),
            "legacy_unpinned": standard_matches(root, standards) is None,
            "method": method, "stage": check["stage"], "pass": not blocked,
            "review_binding": "current_declared_review" if bound else ("missing" if not review else "stale_or_unbound"),
            "review_snapshot": current, "quality_review_digest": h.digest(review) if bound else None,
            "disposition": disposition, "outcome": check["outcome"], "findings": items,
            "warnings": check["warnings"], "meaning": "Machine checks and declared reviewer assessments only; not scientific validation."}
