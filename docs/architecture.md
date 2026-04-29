# Architecture

RepoPilot AI uses a deterministic multi-agent workflow so the project can run locally without paid APIs while still being ready for LLM augmentation.

```mermaid
flowchart LR
  A[Repository Path] --> B[Repository Scanner]
  B --> C[Repository Profile]
  C --> D[Risk Scout Agent]
  C --> E[Test Strategist Agent]
  C --> F[Refactor Planner Agent]
  D --> G[Report Writer Agent]
  E --> G
  F --> G
  G --> H[Markdown Report]
  G --> I[JSON Report]
```

## Agent responsibilities

- Repository Scanner gathers files, line counts, language mix, and lightweight source metrics.
- Risk Scout Agent turns static evidence into prioritized security, reliability, and maintainability findings.
- Test Strategist Agent maps risky files to missing test ideas and regression scenarios.
- Refactor Planner Agent converts complexity signals into staged refactor tasks.
- Report Writer Agent merges every result into PR-ready output.

## LLM extension points

The local rules engine is intentionally transparent. Production teams can enable an LLM adapter for:

- natural-language PR summaries;
- code-aware remediation suggestions;
- changelog and migration notes;
- cross-repository pattern clustering;
- issue deduplication against historical incidents.
