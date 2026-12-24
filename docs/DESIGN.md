# Architecture and boundaries

## Separation of responsibilities

* Codex owns planning, reading, research execution, drafting, and calling local tools.
* The researcher owns question selection, research design, changes to confirmatory analysis, acceptance and external submission.
* Independent reviewers examine the frozen artifact and source evidence; ideally a human expert calibrates them. An agent's self-declaration of independence is not proof.
* `harness.py` checks local data structure, evidence-file hashes, reference integrity, phase-specific requirements, declared independence and snapshot binding. It never declares a theoretical proposition or causal effect true.

## Common standard and project records

The immutable versioned criteria registry in `quality.py` is canonical. It deterministically renders the public and generated project `RESEARCH_STANDARD.md`; these are human-readable views, not separately editable policy definitions. `standards.json` stores only project-specific settings and the registry version/digest. The standard document, registry digest, state version and project preference settings must agree. A pin mismatch blocks machine verification. The separate `RESEARCH.md` is the working narrative (question, design, progress and preferences), while structured state and decision records control evidence and approval. Do not duplicate raw research content in the registry.

`verify` uses the existing structural checker, groups its observable issues by criterion, and adds evidence-linked independent reviewer assessments. At readiness each applicable criterion needs a grounded declared score of at least 4; conditional exceptions need a reason and evidence. No mean score masks a serious deficiency. In an earlier study stage, the report shows pending criteria without proving the research complete. A review digest binds the stated researcher acceptance to the exact review as well as the existing snapshot. This is declarative accountability, not identity authentication or scientific certification.

Legacy 0.1/0.2 projects need no migration: `check`, decision records and snapshot digests remain compatible. `verify` labels them legacy/unpinned and applies the current standard as a supplementary review, not retroactive approval. Existing GOALS/PLANS are not deleted or silently replaced. A researcher may create a new v0.3 revision if formally adopting a new standard; retain old evidence and approval records. Never silently change a frozen design or standard.

## Profiles

The general lifecycle stays constant. Depending on the method selected when initializing, the design has different fields:

* empirical: sample, measures, model, identification, robustness.
* case: selection, unit, sources, coding, alternative explanations, triangulation.
* network: nodes, edges, boundaries, temporal window, model, sensitivity.
* simulation: agents, rules, calibration, validation, seeds, sensitivity.
* proposal: policy/problem evidence, nearest funded research, research questions, feasibility, contribution.

Exploratory results are not confirmatory. A changed frozen design needs a recorded deviation and researcher review; never retroactively relabel data exploration as a preregistered test. No declaration of significance is required at any stage. Report estimates, uncertainty, alternative models and null results.

## State contract

`state.json` is the current structured research state. It contains the question and design, design/standards digest and researcher's approval declaration, evidence records (ID, relative path inside project, SHA-256, kind, locator), claim statements, deviations, and a review record. Before entering analysis in a new study, use `design-propose` and `decide` to record the actual researcher approval of the exact design and standards. Legacy declarations are readable with a warning. See [the explicit decision protocol](LEARNING.md). Before ready, record the actual manuscript/output as evidence with kind `manuscript`; set the stage, then freeze its snapshot. The snapshot excludes the review, final acceptance and closure pointers so a reviewer and researcher can cite the same immutable digest. File hashes are always checked again. Never write a review in place of a researcher. Self-declared provenance and approval are auditable statements, not authentication.

Evidence ID links a claim to a file and specific locator; it does not establish that the claim follows from the source. Source contents are reviewed independently. Reject absent, changed or escaping paths, incompatible labels, absent review and blocked critical findings. Retain non-assessable evidence as non-assessable, not a score of zero.

For a supported quantitative proportion, the optional claim `proportion` object contains `numerator`, `denominator`, `percent`, `record_id` and `evidence_id`. Evidence JSON has a `proportions` mapping from record IDs to independent numerator/denominator values. The checker compares both counts and computes the percentage within the explicit one-decimal rounding tolerance. This applies only to claims with a structured proportion field, and does not automatically parse manuscript prose. Missing denominator is not assessable, not a pass. See the public example.

## Source and private-data policy

Original data stay read-only to research routines. Derived data and outputs have reproducible scripts and a data dictionary. Use authorized sources and preserve exact locators. Automated PDF extraction or OCR is a derived artifact; inspect original pages/tables when ambiguous. Do not put unpublished/private files in this public harness repository; a user's research project may be a separately managed private workspace.

## Evolution

The private learning library holds generalized, independently reviewed cards with source hashes; keyword retrieval is bounded and method-specific. Repeated confirmed failures become candidates, not automatically enforced rules. See [Learning and decision records](LEARNING.md).

After repeated genuine reviewer findings, propose a narrowly scoped deterministic gate where possible. Use pass/fail/evidence-insufficient fixtures; evaluate on untouched artifacts before enabling. Do not promote taste into a hard gate. Keep a versioned changelog. For findings requiring interpretation, improve review rubrics, not regexes.

## Limits of 0.3

No automatic learning scheduler, identity authentication, persistent background execution, external submission, auto-publication, external data downloads, model calls, statistical engine, authenticated approval or automatic proof of literature claims. The machine does not parse all manuscript claims, actually rerun a statistical model, validate source meaning or assign reviewer scores. The new anchored rubric and passing threshold are provisional and require real independent expert calibration. No gate promises significance or publication. Full Codex integration testing and independent reviewer calibration are future evaluation tasks.
