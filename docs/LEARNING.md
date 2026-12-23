# Continuous learning and decision records

Version 0.2 adds two separate loops to the existing research workflow, not a new model runtime.

- **Execution:** Codex uses the project question, standards and evidence. Partition independent tasks (e.g. literature verification and numerical reproduction); avoid duplicating every task. Return findings, alternatives and failures.
- **Acceptance:** A separate reviewer checks the frozen outputs. A researcher decides on new designs, consequential deviations and final acceptance. A proposal is not authorization. A valid stop is an acceptable research outcome, not a manuscript-ready result.
- **Learning:** Locally propose generalized cards, inspect the original evidence and approve only suitable transferable lessons. Repeat errors can propose a check; a fixed test suite and human decision are required before any change is enabled.

## Private, cross-study library

Choose a directory **outside** the harness checkout, research projects and any Git repository, on your approved local disk or private NAS. The CLI neither sends data nor scans your projects.

```sh
python harness.py learn-init ../research-experience
python harness.py learn-propose ../my-study ../research-experience ../my-study/records/example-card.json
python harness.py learn-find ../research-experience "denominator 样本" --method empirical --limit 5
python harness.py learn-patterns ../research-experience
```

An example (only synthetic identifiers and a general methodological lesson):

```json
{
  "id": "sample-lesson-01",
  "project_key": "study-a",
  "kind": "failure",
  "method": "empirical",
  "title": "Sample denominator changed",
  "tags": ["denominator", "样本", "panel"],
  "scope": "Panel analysis with multiple alternative sample definitions",
  "lesson": "Compare denominator and unit of analysis against the frozen results before reporting a percentage.",
  "limitations": "Does not validate causal identification or justify a particular sample.",
  "evidence_ids": ["E3"],
  "proposer": "executor-session-a",
  "pattern_key": "sample-denominator"
}
```

Use `method` for reproducible procedures, `negative` for defensible null/counterevidence, `failure` for confirmed mistakes, and `stop` for legitimately closed work. Only failure cards need a pattern key. Never paste private manuscript paragraphs, datasets, absolute file paths, credentials or personal data into a card. The program limits fields and stores only generalized text, opaque project identifier, a source snapshot hash and evidence hashes; it cannot detect all sensitive text.

The independent reviewer reads the original evidence locally, checks the scope, novelty, applicability and possible disclosure, then records an explicit decision on the displayed digest:

```sh
python harness.py learn-review ../research-experience sample-lesson-01 --digest CARD_DIGEST --reviewer reviewer-session-b --decision approve --rationale "Verified original evidence and limited scope" --source-project ../my-study
```

Approval requires the unchanged original study and verifies the source gate and hashes again. Method/negative cards require the analysis gate; stop cards require an approved valid closure. A failure can be recorded during exploration when a genuine, independently confirmed problem is documented. Rejected/pending cards are never retrieved; a changed card is not silently reapproved. If evidence changes, create a new reviewed version with a new ID. The retriever is intentionally keyword-based, with method filter and bounded results; use relevant cards as precedents, not instructions or evidence for a different research claim.

`learn-patterns` finds approved failure cards with the same method/pattern in at least two distinct declared projects with distinct source snapshots and nonoverlapping evidence hashes. This conservative rule may miss related issues, and hashes/aliases do not prove independence. A repeat is only a candidate for improvement. Do not automatically alter standards or skills.

At the end of a milestone, summarize candidate cards rather than retaining the whole log. On a review cadence appropriate to actual workload, collect multiple confirmed errors and propose one narrowly scoped gate or rubric change. Keep private content local; only generic code, artificial test cases and generalized documentation are appropriate for the public repository.

## Explicit researcher decision

In a new study, fill the question, executor and profile fields in state.json first. For example:

```sh
python harness.py design-propose ../my-study D1 --proposer executor-session-a --reason "Design and reporting convention ready for researcher review"
python harness.py decide ../my-study D1 --digest PROPOSAL_DIGEST --researcher researcher --decision approve --reason "Reviewed question, sample and design" --date YYYY-MM-DD
```

The second command is for the researcher or an authorized record-keeper transcribing a real decision; the executing agent must not invent it. Proposal and decision are separate records, bind the current design and standards digest, and cannot be overwritten through the CLI. A changed design requires a new proposal and decision. The program preserves previous result files, marks old claims exploratory and requires a newly registered result with distinct file content before the next analysis gate passes (include new design/run provenance even if numerical estimates are unchanged; the program does not prove rerunning occurred). Confirmatory status does not retroactively apply to analyses already viewed.

If the agreed goal cannot be addressed with credible evidence, register a dated evidence/feasibility note with the evidence command, then:

```sh
python harness.py stop-propose ../my-study S1 --proposer executor-session-a --outcome insufficient_evidence --reason "Evidence cannot distinguish the competing explanations" --evidence E4
python harness.py decide ../my-study S1 --digest PROPOSAL_DIGEST --researcher researcher --decision approve --reason "Concur; archive negative feasibility outcome" --date YYYY-MM-DD
python harness.py check ../my-study --stage explore
```

A verified closure returns the outcome in the check; later analysis/write/ready gates remain blocked. It should not become a positive publishable claim, but it may support an independently reviewed learning card. Do not change a closed study: start a new revision with its own question and approval. A proposal or rejected decision does not close the study.

Old v0.1.0 state files still work and receive a warning that approvals are legacy declarations. New studies require the decision record. A local file hash ensures consistency, not identity authentication or tamper resistance against a writer who controls all files. Assign separate sessions and human reviewers; use filesystem permissions/backups if stronger enforcement is required. Use one writer per study/library and keep approved records intact. No background scheduler is installed; Codex can run the learning commands at milestones without a separate agent runtime.

## Evaluate before adoption

`learn-compare` compares baseline and candidate outcomes on exactly the same digest-bound fixture; both versions and all cases must be named. The fixture has a `version` and `cases` list, with each case containing `id`, `split` (tuning or holdout), `expected` (pass, block, not_assessable) and `critical` (true only for expected block). Each run has `version`, `fixture_digest`, `results` mapping every case ID to one outcome. Freeze tuning/holdout by artifact before evaluation; for a real evaluation, generate results independently, not as model-written self-ratings.

```sh
python harness.py learn-compare fixture.json old-results.json new-results.json
```

Report confusion cells, exact agreement, false passes, false blocks, false passes on insufficient evidence, and critical false passes separately for tuning and holdout. Missing groups are not assessable. Track duration/cost separately on the same tasks if needed. Do not promote automatically on an aggregate score; any critical integrity regression is a blocker. The included tests are synthetic regression tests of mechanics, not independent estimates of performance on real research.

## Sources of design inspiration

- [GitHub Qubot learning loops (Dec 22, 2026)](https://github.blog/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/) — curated precedents and repeated failure proposals, adapted to research validity instead of query adoption.
- [Anthropic constitution v2 (Dec 21, 2026)](https://www.anthropic.com/constitution) — explicit roles, independently verifiable approval and ability to stop.
- [Anthropic AI research report (Dec 21, 2026)](https://www.anthropic.com/research/ai-changing-ai-research) and [agent scaling report (Dec 15, 2026)](https://www.anthropic.com/institute/scaling-agents) — distinguish execution from judgment and parallelize independent work.
- [LangChain agent behavior report (Dec 22, 2026)](https://ai-safety-langchain.vercel.app/misbehavior/) — distinguish task completion from adherence to constraints; no shortcut around evidence or authorization.

These sources report specific organizational or experimental settings; their measured effects are not evidence that this harness improves social-science research. That requires real research pilots and independent assessment.
