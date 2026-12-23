# Evaluation protocol

Freeze the artifact, rubric and evaluator version. On tuning examples, compare AI scores with expert judgments, fix the rubric where justified, then hold the evaluator fixed for a separate test set. Preserve raw reviewer outputs. Do not choose the rubric because it favors your hypothesis.

## Rubric

Score assessable items 1–5 with evidence and a rationale: research question/contribution, theory/mechanism, methodological fit, data provenance, interpretation, reproducibility, communication. Evidence unavailable or not applicable is a separate `not_assessable` status; unresolved critical items block readiness. Indicate whether each result is supported, contradicted, exploratory, or not assessable. Ask a second reader when uncertain and retain disagreements instead of averaging them away. A mean score is never authorization to ignore an integrity or identification failure.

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
