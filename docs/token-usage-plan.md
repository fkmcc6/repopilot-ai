# Token Usage Plan

RepoPilot AI can justify a high token quota because it is designed for repeated, repository-scale workflows instead of one-off prompts.

## Daily production scenario

- 20 engineers
- 20-30 active repositories
- 2-3 runs per repository per day
- PR creation, nightly audit, and release gate scans
- Inputs include source excerpts, repository summaries, test logs, dependency diffs, commit history, and previous incident context
- Outputs include risk explanations, test plans, refactor plans, PR comments, and JSON quality signals

## Estimated token drivers

| Workflow | Runs/day | Main context | Token pressure |
| --- | ---: | --- | --- |
| PR pre-review | 60-120 | diff + surrounding code + test output | high |
| Nightly audit | 20-30 | repository summaries + risk evidence | medium/high |
| Release gate | 5-10 | changelog + test logs + dependency changes | high |
| Incident backtracking | ad hoc | logs + historical commits + similar findings | very high |

## Why the quota is valuable

- More context means fewer hallucinated findings.
- Multi-agent steps require intermediate reasoning, not only final answers.
- Cross-repository clustering needs large context windows.
- Re-running after tests creates iterative loops that naturally consume tokens.
- The output has measurable ROI through faster review and earlier bug detection.
