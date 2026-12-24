# Codex Research Harness

An independent, open-source research workflow and verification harness for Codex, designed initially for management and social science research. No affiliation with OpenAI. It is not a replacement for Codex, a statistical package, a paper generator or a promise of publication.

一个基于 Codex 的科研执行与质量验收框架。面向管理学、人文社会科学的实证分析、案例、网络与仿真研究。将研究标准、可追溯证据、独立评审和停止条件放在科研项目本身，而不是让大模型无限改稿。

## Quick start

Python 3.10+; no third-party Python dependencies, API keys, external services or new agent runtime required.

```sh
git clone https://github.com/ShellLayer/codex-research-harness.git
cd codex-research-harness
python harness.py init ../my-study --method empirical
python harness.py verify ../my-study
python -m unittest discover -s tests -v
```

Open the **generated study directory** in Codex and ask: "Read AGENTS.md, RESEARCH_STANDARD.md and RESEARCH.md. Pursue the research question within the approved scope and verify your work against the quality standard. Do not enter confirmatory analysis before I approve the design." The agent chooses suitable methods and tools; the Python CLI verifies observable requirements and reports what still needs an independent reviewer. It does not run a model or estimate a regression.

The framework's versioned standard is [RESEARCH_STANDARD.md](RESEARCH_STANDARD.md). Read this once across projects. It contains common integrity requirements, method-specific anchored rubrics and local preference defaults. To set a reporting convention prospectively, e.g. a 10% significance level:

`python harness.py init ../my-study --method empirical --alpha 0.10`

The default remains 0.05; alpha is not a target to optimize. Report exact estimates, uncertainty, nulls and deviations.

Supported method profiles: `empirical`, `case`, `network`, `simulation`, `proposal`. The harness supports common stage gates, criteria and profile-specific design requirements; specialized estimators and qualitative coding tools are not bundled.

### Your research directory

```text
AGENTS.md             # short execution and authority contract
RESEARCH_STANDARD.md  # shared quality standard (generated; do not edit locally)
RESEARCH.md           # question/design/preferences/progress for THIS study

standards.json        # machine-managed preferences and standard version/digest
state.json            # machine-managed design, claims, evidence, reviews and deviations
data/raw/             # immutable source data (ignored by Git)
data/derived/         # reproducible data (ignored)
analysis/             # scripts and analysis output (ignored)
literature/           # local research documents (ignored)
manuscript/           # local drafts (ignored)
records/              # evidence and audit attachments (ignored)
```

The generated project is private by default in the sense that substantive project files are ignored by Git. This is not a sandbox or access-control guarantee. Do not push research data, manuscripts, passwords, licensed PDFs or personal information. The public harness repository contains only generic code and synthetic test fixtures.

### Quality-driven execution

Only the three Markdown files are intended for everyday reading. The JSON files are program/agent-managed records; they are not duplicate planning documents. The agent adapts its work to the actual research while the researcher retains consequential decisions.

Use one regular verification entry point:

```sh
python harness.py verify ../my-study
python harness.py verify ../my-study --stage ready
```

The report separates machine-observable checks from reviewer assessments; every criterion names its evidence, status, next action and whether it is required now. It also reports the next disposition (continue, repair, obtain evidence/review, recorded stop, or declared ready). An early-stage pass is not a finished study. Legacy `check` remains a structural-only command for backward compatibility. See [evaluation contract](docs/EVALUATION.md) for recording an exact independent review and researcher acceptance.

The milestones below are governance/evidence boundaries, not a mandatory task-by-task script.

1. **Explore:** identify at most three consequential, distinguishable research questions; document competing explanations, closest literature, feasible evidence and counterevidence; stopping without a viable finding is valid.
2. **Design:** freeze the question and design before confirmatory analysis, explicitly mark exploration; use the separate design-propose and decide records for actual researcher approval.
3. **Analyze:** preserve original data; record provenance, code, results, nulls, sample choices, deviations, robustness and uncertainty.
4. **Write:** bind each empirical claim to an identified evidence record; state association vs causality accurately.
5. **Review and finish:** freeze a snapshot, run machine checks, obtain an independent review and researcher sign-off. A machine pass confirms structure and traceability, **not** truth, novelty, ethics or causal identification.

```sh
python harness.py evidence ../my-study E1 analysis/result.json --kind result --locator "Table 2, model 1"
python harness.py snapshot ../my-study
python harness.py verify ../my-study --stage ready
python harness.py calibration path/to/reviewer-calibration.json
python harness.py rules path/to/review-findings.json
```

6. **Learn:** propose generalized local experience cards, independently review source evidence, retrieve only approved precedents, and identify repeat errors for future tests. A documented stop is a legitimate outcome. See [the learning and governance guide](docs/LEARNING.md).

See [the design and limitations](docs/DESIGN.md), [the evaluation contract](docs/EVALUATION.md), [the Codex integration guide](docs/CODEX.md), and the [public denominator-fidelity example](examples/README.md). Use the commands shown by `python harness.py --help`.

## Why this exists

A research checklist guides attention; a harness also checks whether the required output and evidence exist, records failures, and creates a verifiable stopping condition. Reviewers cannot silently convert non-significant findings into positive conclusions. A chosen significance threshold is a reporting convention, **not** an optimization target. No result is declared scientifically correct solely because it achieves a threshold or passes an automated check.

Inspired by OpenAI's [Harness Engineering](https://openai.com/index/harness-engineering/), [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex), [Using Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex), and [Testing Agent Skills](https://developers.openai.com/blog/eval-skills). Also draws on [Grok's independent review and rule-promotion practice](https://grok.com/news/how-we-built-grok-android) and [AWS's expert calibration example](https://aws.amazon.com/blogs/machine-learning/calibrate-llm-judges-with-human-experts-using-dataset-generation-in-amazon-bedrock-agentcore-evaluation/). These approaches are adapted, not copied; scientific judgment remains distinct from software correctness.

Version 0.3.0 · MIT.
