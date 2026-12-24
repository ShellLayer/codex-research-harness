# Evaluation protocol

Freeze the artifact, rubric and evaluator version. On tuning examples, compare AI scores with expert judgments, fix the rubric where justified, then hold the evaluator fixed for a separate test set. Preserve raw reviewer outputs. Do not choose the rubric because it favors your hypothesis.

## Rubric

The [common quality standard](../RESEARCH_STANDARD.md) provides explicit 1–5 anchors for seven common and each selected-method criterion. Use the independent reviewer to evaluate every applicable criterion with evidence and rationale; the software does not judge the theory or assign a score. The provisional readiness policy requires each applicable rating >=4, not an average. A lower score calls for repair or a justified stop; missing evidence is not a score of zero. An explicit `not_applicable` assessment is allowed only for a conditional criterion and must explain why using registered evidence. Never use a desired result or reviewer score as an optimization target.

Use `python harness.py verify STUDY --stage ready` to get the actual snapshot, standard version/digest and criterion IDs. Provide the independent reviewer the frozen artifact, the selected rubric and source evidence, not the author's desired answer. Record actual reviewer assessments in `state.json.review` (the agent/program maintains this record). Its common `ratings` entries are compatible with the prior structural check. Add the selected profile ratings to the same mapping, not a second rubric. Example of one synthetic **partial** record:

```json
{
  "reviewer": "synthetic-independent",
  "snapshot": "<actual snapshot from verify>",
  "verdict": "revise",
  "quality_standard_version": "<actual version from verify>",
  "quality_standard_digest": "<actual digest from verify>",
  "ratings": {
    "question": {
      "status": "assessed",
      "score": 3,
      "rationale": "A closest-work comparison remains incomplete.",
      "evidence_ids": ["E1"]
    },
    "empirical.construct": {
      "status": "evidence_insufficient",
      "rationale": "Independent construct validation is missing."
    },
    "empirical.mechanism": {
      "status": "not_applicable",
      "rationale": "The study makes no mechanism or subgroup claim.",
      "evidence_ids": ["M1"]
    }
  },
  "findings": []
}
```

Use actual IDs and fill **all** common and applicable selected-method criteria. Do not invent evidence or copy synthetic judgments into real studies. Run verify again after recording the independent review. The report's `quality_review_digest` is the exact review digest when the reviewer is bound to the current standard and snapshot. On actual researcher acceptance, record `researcher`, `date`, `snapshot`, and that `quality_review_digest` in `state.json.acceptance`. Any review edit requires a fresh actual acceptance; any change to the frozen study requires a fresh review. Record reviewer disagreements and unresolved findings; these are declared records, not cryptographic authentication of people.

`verify` statuses: machine and reviewer `pass` mean only the specific checked requirement or declared score met the contract; `fail` means deficiency; `evidence_insufficient` means cannot assess; `reviewer_required` means no current bound assessment; `not_applicable` means no registered structured case, a criterion not due at this milestone or an allowable conditional exception. Read each check's scope and `required_now`. An early-stage pass does not imply readiness. The legacy `check` command is structural only; use `verify` for 0.3 readiness.

The anchored rubric has not been calibrated against expert judgments at scale. Fixed synthetic regression tests verify implementation behavior, not reviewer accuracy.

## Calibration JSON

```json
{
  "evaluator_version": "reviewer-v1",
  "rubric_version": "rubric-v1",
  "cases": [
    {"id":"synthetic-01","split":"holdout","expert":1,"scores":[1,2,1],"critical":true},
    {"id":"synthetic-02","split":"tuning","expert":4,"scores":[4,4,5],"critical":false}
  ]
}
```

The command reports held-out case count, exact first-score agreement, MAE, critical false-pass rate (critical cases in which ANY repeat scores >=4), and within-one-point repeat stability. It separately records tuning metrics. The illustrative example is too small to calibrate any real reviewer. Do not use these summary statistics as proof of reviewer adequacy. Evaluate construct-level failures, subgroup errors, confidence intervals and external validity; set domain-appropriate thresholds **before** holding out the test set.

## Review cycle

An independent reviewer sees the frozen snapshot, evidence and rubric, not the authors' preferred answer. Record reviewer identity, role, snapshot, findings, severity, status and supporting evidence. The reviewer can recommend `revise` or `not_assessable` as a valid outcome. Repair a verified error, not invented deficiencies; document unresolved disagreements. Stop rather than chase an ever-rising score.

## Rule promotion JSON

```json
[
  {"id":"F1","rule_key":"sample-denominator","artifact_id":"S1","confirmed":true},
  {"id":"F2","rule_key":"sample-denominator","artifact_id":"S2","confirmed":true}
]
```

`rules` reports recurring confirmed findings across **distinct artifacts** as candidates for rule promotion. It does not create or enable checks without human review and held-out regression tests.

## Comparing revisions

Use `learn-compare` on a fixed, versioned set of tuning and held-out cases to report exact agreement, both types of misclassification, insufficient-evidence false passes and critical false passes. See [the learning guide](LEARNING.md). Results supplied by the evaluator are not authentic independent evaluations merely because the format passes.
