from __future__ import annotations

import json
from pathlib import Path

from .models import AgentResult, Finding, ScanReport


class ReportRenderer:
    """Render scan reports for humans and machines."""

    def markdown(self, report: ScanReport) -> str:
        profile = report.profile
        parts: list[str] = [
            "# RepoPilot AI Scan Report",
            "",
            f"- Repository: `{profile.root}`",
            f"- Files scanned: **{len(profile.files)}**",
            f"- Total lines: **{profile.total_lines}**",
            f"- Test-like files: **{profile.test_file_count}**",
            f"- Findings: **{len(report.findings)}**",
            "",
            "## Language Mix",
            "",
        ]
        for suffix, count in profile.language_mix.items():
            parts.append(f"- `{suffix}`: {count}")
        parts.extend(["", "## Agent Summaries", ""])
        for result in report.agent_results:
            parts.extend(self._agent_result_markdown(result))
        parts.extend(["", "## Prioritized Findings", ""])
        if not report.findings:
            parts.append("No findings detected by the current rules.")
        for index, finding in enumerate(report.findings, start=1):
            parts.extend(self._finding_markdown(index, finding))
        parts.extend(
            [
                "",
                "## Suggested Next Steps",
                "",
                "1. Fix critical and high security findings first.",
                "2. Add regression tests before refactoring risky files.",
                "3. Re-run RepoPilot AI in CI and attach this report to the PR.",
            ]
        )
        return "\n".join(parts).strip() + "\n"

    def json(self, report: ScanReport) -> str:
        return json.dumps(report.to_dict(), indent=2, ensure_ascii=False)

    def write(self, report: ScanReport, output: Path, fmt: str) -> None:
        output.parent.mkdir(parents=True, exist_ok=True)
        if fmt == "json":
            output.write_text(self.json(report), encoding="utf-8")
        elif fmt == "markdown":
            output.write_text(self.markdown(report), encoding="utf-8")
        else:
            raise ValueError(f"Unsupported report format: {fmt}")

    def _agent_result_markdown(self, result: AgentResult) -> list[str]:
        parts = [f"### {result.agent}", "", result.summary, ""]
        if result.recommendations:
            parts.append("Recommendations:")
            parts.extend(f"- {recommendation}" for recommendation in result.recommendations)
            parts.append("")
        return parts

    @staticmethod
    def _finding_markdown(index: int, finding: Finding) -> list[str]:
        return [
            f"### {index}. {finding.title}",
            "",
            f"- Severity: `{finding.severity}`",
            f"- Category: `{finding.category}`",
            f"- Location: `{finding.location.path}:{finding.location.line}`",
            f"- Confidence: `{finding.confidence:.2f}`",
            f"- Evidence: `{finding.location.snippet}`",
            f"- Why it matters: {finding.message}",
            f"- Recommendation: {finding.recommendation}",
            "",
        ]
