# RepoPilot AI Scan Report

- Repository: `examples/sample_project`
- Files scanned: **3**
- Total lines: **30**
- Test-like files: **1**
- Findings: **5**

## Language Mix

- `.md`: 1
- `.py`: 2

## Agent Summaries

### Risk Scout Agent

Found 5 risk signals across 3 categories; critical findings: 1.

Recommendations:
- Fix critical security issue in app.py:1
- Fix high security issue in app.py:10
- Fix medium reliability issue in app.py:12
- Fix low maintainability issue in app.py:5
- Fix low reliability issue in app.py:13

### Test Strategist Agent

Detected 1 test-like files and 1 risky source files needing regression coverage.

Recommendations:
- Add regression tests around the risky branches reported in app.py.

### Refactor Planner Agent

Found 0 large files and 0 long functions.

Recommendations:
- No major size-based refactor pressure detected in scanned files.

### Report Writer Agent

Local rules engine: Write a concise engineering health summary for this repository. | Root: examples/sample_project | Files: 3 | Lines: 30 | Findings: 5

Recommendations:
- Fix critical security issue in app.py:1
- Fix high security issue in app.py:10
- Add regression tests around the risky branches reported in app.py.
- No major size-based refactor pressure detected in scanned files.


## Prioritized Findings

### 1. Possible hard-coded secret

- Severity: `critical`
- Category: `security`
- Location: `app.py:1`
- Confidence: `0.88`
- Evidence: `API_TOKEN = "sk-demo-hardcoded-token"`
- Why it matters: A credential-like value appears in source code.
- Recommendation: Move secrets to a vault or environment variable and rotate the exposed value.

### 2. Dynamic code execution

- Severity: `high`
- Category: `security`
- Location: `app.py:10`
- Confidence: `0.82`
- Evidence: `return eval(user["coupon"])`
- Why it matters: Dynamic execution can turn untrusted input into remote code execution.
- Recommendation: Replace eval/exec with a parser, allow-list, or explicit command mapping.

### 3. Broad exception handler

- Severity: `medium`
- Category: `reliability`
- Location: `app.py:12`
- Confidence: `0.78`
- Evidence: `except Exception:`
- Why it matters: Catching every exception can hide failures and make debugging harder.
- Recommendation: Catch specific exception types and log actionable context.

### 4. Open maintenance marker

- Severity: `low`
- Category: `maintainability`
- Location: `app.py:5`
- Confidence: `0.62`
- Evidence: `# TODO: move these rules into a policy object`
- Why it matters: A TODO/FIXME/HACK marker should be tracked or resolved.
- Recommendation: Create an issue with owner and deadline, or remove stale comments.

### 5. Debug output in source

- Severity: `low`
- Category: `reliability`
- Location: `app.py:13`
- Confidence: `0.58`
- Evidence: `print("discount failed")`
- Why it matters: Debug statements may leak data or create noisy logs.
- Recommendation: Use structured logging with levels and redact sensitive values.


## Suggested Next Steps

1. Fix critical and high security findings first.
2. Add regression tests before refactoring risky files.
3. Re-run RepoPilot AI in CI and attach this report to the PR.
