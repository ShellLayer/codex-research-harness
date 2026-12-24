# Research quality standard

Version: research-quality-1.0.0

This common standard defines acceptable research outcomes, not a workflow or publication guarantee.
The same standard applies across projects. Only the selected method profile is activated.

## 1. Non-negotiable integrity

- No fabricated, manipulated, misattributed or selectively reported data, citations, approvals or results.
- Preserve original data; register source locators and hashes. Report nulls, deviations and counterevidence.
- Key numbers and substantive claims must be traceable; independently recompute or reconstruct each key result.
- Distinguish research evidence from interpretation; never convert association into causality or absence of evidence into absence.
- Evidence insufficiency is not zero and never a pass. No average score compensates for a critical deficiency.
- Researcher owns approval, major design changes and stopping; an independent reviewer evaluates the frozen snapshot.
- Never optimize for statistical significance, desired outcomes, reviewer score or publication acceptance.

### Machine-observable checks

These checks verify registered structures, hashes and supported arithmetic only. They cannot infer unregistered claims, scientific truth, novelty or ethics.

- **M01 Reporting and integrity settings** (from explore): Restore integrity settings and record prospective reporting preferences.
- **M02 Registered evidence integrity** (from explore): Resolve missing, changed, escaped or duplicate evidence; do not overwrite original data.
- **M03 Closure decisions** (from explore): Reconcile the actual researcher decision and snapshot; never fabricate a decision.
- **M04 Documented question and design** (from design): Specify the research question, method choices and accountable executor.
- **M05 Frozen design and evidence** (from analysis): Obtain actual design approval and record current-design evidence/results/deviations.
- **M06 Claim-to-evidence links** (from write): Register claims with exact source locators; distinguish supported, exploratory and unassessable.
- **M07 Registered proportion arithmetic** (from write): Recover numerator, denominator and independent evidence, then recompute the proportion.
- **M08 Review and acceptance structure** (from ready): Obtain independent review and researcher acceptance of the same snapshot.
- **M09 Pinned quality standard** (from explore): Restore the pinned standard or start an explicitly approved standard revision; do not silently replace it.
- **M10 Exact quality review acceptance** (ready): the actual researcher acceptance must identify the digest of the exact independent review and differ from the executor.

## 2. Anchored reviewer quality criteria

Use integers 1–5 on assessable evidence, with criterion-specific anchors below. Scores >=4 are required for each applicable criterion at final verification; 3 means revise, 1–2 means serious deficiency. These are provisional acceptance policy, not calibrated publication predictions. No score is allowed when evidence is insufficient. Only conditional items may be not applicable, with a justified evidence-linked reason.

An independent reviewer provides a rationale and evidence IDs for each assessment. An explicit researcher acceptance must bind the exact review. Disagreement or unresolved serious findings block readiness.

### Common criteria

**question — Research question and contribution**

1. No identifiable question or contribution.
2. Broad question; novelty asserted without contrast.
3. Specific question and plausible contribution; closest work insufficiently compared.
4. Clear consequential question; closest work compared and increment demonstrated.
5. Independent counterexamples and scope tests sharpen a convincing and bounded increment.

Evidence: Question, closest literature and contribution contrast.
Next action when not met: Clarify the unanswered question and demonstrate the incremental contribution.

**theory — Theory and mechanism**

1. Unfalsifiable or contradictory explanation.
2. Constructs or links are ambiguous; mechanism asserted.
3. Coherent mechanism but weak alternatives or boundary conditions.
4. Defined constructs, explicit mechanism, competing explanation and boundary condition.
5. Discriminating predictions and counterevidence systematically challenge the mechanism.

Evidence: Construct definitions, mechanism and competing explanations.
Next action when not met: Clarify causal logic and test a discriminating alternative.

**method — Methodological fit**

1. Design cannot answer the stated question.
2. Major unit, sampling, model or design mismatch.
3. Compatible design with unresolved material restrictions.
4. Design fits the question and evidence; assumptions and limitations are addressed.
5. Competing designs and failure conditions are systematically checked and justified.

Evidence: Design and actual implementation.
Next action when not met: Align the unit, design and claim; resolve major design gaps.

**provenance — Data and citation fidelity**

1. Fabricated or materially misattributed source/result.
2. Major provenance gaps or source claims misrepresented.
3. Sources mostly traceable, but important checks incomplete.
4. Every key claim and number traces to verified sources; exclusions and limitations documented.
5. Independent rechecks of key sources and calculations confirm fidelity, including counterevidence.

Evidence: Original locators, data lineage, citation checks and source verification.
Next action when not met: Verify primary sources and correct unsupported/misattributed claims.

**interpretation — Interpretation and result integrity**

1. Claims reverse or invent the result.
2. Overclaimed causality, selective reporting or subgroup significance fallacy.
3. Main estimate interpreted plausibly; uncertainty or nulls incompletely reported.
4. Magnitude, uncertainty, nulls, alternative explanations and causal limits are accurately stated.
5. Substantive effect and decision-relevant sensitivity are independently reconciled.

Evidence: Result tables, nulls, estimates, uncertainty and claim ledger.
Next action when not met: Reconcile conclusions with effect sizes, uncertainty and design; report all material results.

**reproducibility — Reproducibility and auditability**

1. Outputs cannot be traced to any credible procedure.
2. Key steps or inputs missing; result not reproducible.
3. Most steps documented; independent reconstruction still limited.
4. Authorized inputs, transformations, versions and outputs independently reproduce key results or process.
5. Clean rerun or independent reconstruction and discrepancy log establish broad auditability.

Evidence: Versioned code or qualitative process records, data dictionary, rerun evidence.
Next action when not met: Independently recompute or reconstruct key evidence; document access limits.

**communication — Academic communication**

1. Misleading or incoherent argument.
2. Major mismatch between narrative, tables and conclusion.
3. Readable argument with material ambiguity or redundancy.
4. Clear scholarly argument with consistent claims, tables, references and scope.
5. Precise, economical argument survives independent consistency and counterargument review.

Evidence: Manuscript/output, references, tables/figures.
Next action when not met: Repair inconsistency and strengthen question-to-evidence-to-conclusion flow.

### Empirical profile

**empirical.construct — Construct validity and measurement**

1. Measure contradicts the construct.
2. Proxy lacks justification or mixes substantively different concepts.
3. Plausible proxy but validation incomplete.
4. Measures match construct, unit, denominator and time; defensible validation and alternatives.
5. Triangulated measures test validity and demonstrate sensitivity to reasonable choices.

Evidence: Operationalization, sample/units and independent validation.
Next action when not met: Validate proxies, denominators and temporal alignment; do not equate proxy with construct.

**empirical.identification — Identification and scope of inference**

1. Causal or associational claim incompatible with design.
2. Key confounding/selection/assumptions unaddressed.
3. Reasonable estimand but unresolved identification or selection threats.
4. Estimand and comparison clearly justified; threats tested or scope explicitly limited to descriptive/associational inference.
5. Alternative credible identification or falsification corroborates bounded inference.

Evidence: Estimand, model/design, timing and diagnostics.
Next action when not met: Identify confounding, selection, inference assumptions or narrow the claim.

**empirical.robustness — Model fit, inference and robustness**

1. Model or inference invalid for the data.
2. Major dependence, uncertainty, missingness or sensitivity issues ignored.
3. Core model usable; important reasonable specifications untested.
4. Model, uncertainty, sample choices and sensitivity address substantive threats and report nulls.
5. Independent reruns and adversarial sensitivity establish credible stability or reveal explicit boundaries.

Evidence: Code/results, diagnostic and sensitivity outputs.
Next action when not met: Run justified diagnostics/robustness; preserve non-significant results.

**empirical.mechanism — Additional claims of mechanism or heterogeneity (conditional)**

1. Mechanism/group difference asserted from a misleading test.
2. Indirect or subgroup results confused with a direct test.
3. Plausible mechanism or heterogeneity but discrimination incomplete.
4. Where claimed, mechanism/group differences have suitable direct tests and uncertainty; scope explicit.
5. Independent sensitivity and rival explanations establish what the tests can and cannot distinguish.

Evidence: Predefined hypotheses, direct mechanism/heterogeneity tests and relevant evidence; if no such claim, record why.
Next action when not met: Test the claimed difference directly or limit the interpretation.

### Case profile

**case.selection — Case selection and bounds**

1. Cases chosen to fit conclusion; no defined unit.
2. Selection or comparison poorly justified.
3. Plausible cases and units but context or representativeness unclear.
4. Case boundaries, selection logic and comparison are transparent; generalization calibrated.
5. Rival or negative cases deliberately contrast predictions and boundary conditions.

Evidence: Selection rationale, units, case context and contrasts.
Next action when not met: Document selection, units, negative cases and permissible generalization.

**case.trace — Process evidence, coding and triangulation**

1. Events/quotes invented or coding detached from source.
2. Source, timing or coding trace missing.
3. Traceable sources but limited triangulation/coding consistency.
4. Actor-event-time-source coding linked to propositions; triangulation and ambiguities preserved.
5. Independent coding or source cross-check resolves/reports disagreement with auditable evidence.

Evidence: Dated case records, coding trail, source locators and comparisons.
Next action when not met: Build a source-linked event/quote trace; independently check coding and rivals.

### Network profile

**network.boundaries — Network construction and measurement**

1. Nodes or ties do not represent the claimed network.
2. Boundary, temporal window or missing links materially distorted.
3. Defensible nodes/ties; uncertainty around boundaries or weights remains.
4. Nodes, ties, direction, weights, windows and missingness justified and validated.
5. Alternative construction and temporal/boundary tests demonstrate exactly where conclusions hold.

Evidence: Network definition and underlying edge/node evidence.
Next action when not met: Audit edge construction, boundaries, direction, windows and duplicates.

**network.inference — Dependencies and dynamic/network inference**

1. Analysis treats dependent observations as independent without justification.
2. Major dependence or selection ignored.
3. Plausible model but temporal/network assumptions insufficiently tested.
4. Model and uncertainty suit network dependence; alternative mechanisms and sensitivity considered.
5. Independent re-estimation and alternative network definitions/models delimit credible inference.

Evidence: Network model, diagnostics, sensitivity and temporal ordering.
Next action when not met: Address dependence, selection and alternative network specifications.

### Simulation profile

**simulation.rules — Agent rules, calibration and mechanism**

1. Rules hard-code the desired outcome or contradict mechanism.
2. Rules/parameters opaque or unjustified.
3. Mechanism and rules documented; calibration insufficient.
4. Rules, parameters, calibration and emergence vs imposed outcomes are transparently justified.
5. Rival rules and calibrated variants discriminate mechanisms and expose failure conditions.

Evidence: Rule specification, parameters, calibration data or rationale.
Next action when not met: Audit mechanisms, rules and calibration without targeting a desired result.

**simulation.validation — Simulation validation and sensitivity**

1. No executable or verifiable simulation.
2. Single seed or untested implementation drives result.
3. Runnable model and some validation; important sensitivity incomplete.
4. Verification, validation, repeated seeds and parameter sensitivity support bounded conclusions.
5. Independent reproductions and stress tests check emergent patterns against external evidence.

Evidence: Model code, repeated seed outputs, validation and sensitivity runs.
Next action when not met: Reproduce and test seeds, implementation, assumptions and external validity.

### Proposal profile

**proposal.problem — Real problem and funded-project distinction**

1. No real problem or false policy/funded-project claim.
2. Policy slogan or generic novelty without problem evidence.
3. Specific plausible problem; closest projects or real cases insufficiently verified.
4. Original policy/problem evidence and neighboring projects support a distinct management question.
5. Competing explanations, negative cases and close projects sharply establish consequential scope.

Evidence: Policy originals, cases, closest funded titles and verified distinction.
Next action when not met: Ground the question in real evidence and compare closest funded work.

**proposal.design — Coherent feasible research program**

1. Design cannot address the proposal question.
2. Disconnected work packages or unsupported feasibility.
3. Coherent overall design but important access or evidence assumptions unresolved.
4. Linked research questions, suitable qualitative/quantitative evidence and feasible design; limitations explicit.
5. A pilot or counterevidence tests the most fragile assumptions and justifies contingency/stop rules.

Evidence: Research plan, feasibility/pilot evidence and methods.
Next action when not met: Connect research questions and methods; test fragile assumptions and define fallback.

## 3. Customizable local preferences

- Default reporting alpha: 0.05. A researcher may choose 0.10 prospectively for a weaker evidence convention (or another defensible level). Report exact estimates, uncertainty and nulls.
- R is preferred for statistical work; Python and appropriate alternatives are acceptable. Record versions and exact reproducibility commands.
- Keep raw inputs immutable; store derived data, code, literature, manuscripts and records in separate local directories. Never upload private or licensed research to this public framework.
- Document style, target journal, data locations and project-specific constraints in RESEARCH.md. User preferences cannot weaken integrity requirements.
- Numerical preferences belong in the machine-managed standards.json, frozen with the approved design. Changes after approval require a recorded new decision and fresh analysis.

## Verification result

Run the unified verify command. Machine status, reviewer assessment and evidence insufficiency/not-applicability are separate. A recorded stop is a valid outcome; a machine pass or declared acceptance is not proof of scientific correctness. Human calibration and independent evidence remain essential.
