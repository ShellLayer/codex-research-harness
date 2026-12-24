# Using Codex

This repository follows Codex's native project conventions. OpenAI's harness-engineering guidance treats a short AGENTS.md as a map to detailed repository knowledge and makes recurrent errors mechanically detectable. Its Cookbook example separates AGENTS.md, PLANS.md, GOALS.md and prompts. Here everyday use focuses on AGENTS.md, the generated shared RESEARCH_STANDARD.md and the study RESEARCH.md; machine-managed preferences and state remain behind these documents.

1. Run `python harness.py init ../my-study --method empirical`. Put the path to the harness executable in the study's AGENTS.md (the initializer writes a working absolute path; change it when moving computers). Open the study in Codex normally.
2. Ask Codex to read the map, establish the question and evidence, and adapt the plan for your actual method. Review and sign off on the design before confirmatory work using design-propose and decide; do not let Codex fabricate the researcher decision.
3. Optionally create a Codex Goal with the approved phase and a testable stopping condition. See [Goals](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex). For example: "Complete the feasibility stage with up to three evidence cards. Stop if causal identification is unsupported. Run verify and report missing evidence." Goals are not required.
4. At each milestone run the CLI verify command. On ready, an independent reviewer and the researcher must review the same snapshot and bind acceptance to the exact review digest. See EVALUATION.md. The checker cannot guarantee the reviewer is truly independent; use a separate session and human sign-off for consequential findings.
5. At a milestone, optionally use the separate private library to retrieve or propose reviewed experience cards. See [Learning](LEARNING.md). A valid stop is distinct from manuscript readiness.
6. (Optional) Once the project has been tested in your environment, consider Codex native hooks or a reusable skill for convenient invocation. This version does not register hooks, automatically grant permissions, install skills, or bypass approvals.

Use installed research skills as needed rather than duplicating specialized methods. For PDFs, optional [Darkline](https://github.com/anomalyco/darkline) can extract page-numbered text without installing a model or uploading the source. Verify the command in your installed version. For example:

```sh
darkline text "literature/paper.pdf" --pages 1-5 --format markdown
```

Do not expose unrestricted file roots to PDF MCP tools. OCR results need validation against original pages; citation and interpretation require actual source review. R, Python, Stata or qualitative tools can be used as appropriate, with scripts, versions, seeds and output locators recorded. No tool is made compulsory merely because it is available.

Sources: [Harness Engineering](https://openai.com/index/harness-engineering/), [Codex workflow example](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex), [Agent improvement loop](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop).
