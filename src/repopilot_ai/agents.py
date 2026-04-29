from __future__ import annotations

from collections import Counter

from .llm import TextGenerator
from .models import AgentResult, RepositoryProfile


class RiskScoutAgent:
    name = "Risk Scout Agent"

    def run(self, profile: RepositoryProfile) -> AgentResult:
        findings = tuple(
            sorted(profile.findings, key=lambda item: item.priority_score, reverse=True)
        )
        category_counts = Counter(finding.category for finding in findings)
        critical_count = sum(1 for finding in findings if finding.severity == "critical")
        summary = (
            f"Found {len(findings)} risk signals across {len(category_counts)} categories; "
            f"critical findings: {critical_count}."
        )
        recommendations = tuple(
            f"Fix {finding.severity} {finding.category} issue in "
            f"{finding.location.path}:{finding.location.line}"
            for finding in findings[:5]
        )
        return AgentResult(
            agent=self.name,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            metadata={"category_counts": dict(category_counts)},
        )


class TestStrategistAgent:
    name = "Test Strategist Agent"

    def run(self, profile: RepositoryProfile) -> AgentResult:
        risky_source_files = {
            finding.location.path
            for finding in profile.findings
            if finding.category in {"security", "reliability"}
        }
        recommendations: list[str] = []
        if profile.test_file_count == 0:
            recommendations.append(
                "Create a tests/ directory and add smoke tests for public entrypoints."
            )
        for path in sorted(risky_source_files)[:8]:
            recommendations.append(
                f"Add regression tests around the risky branches reported in {path}."
            )
        if not recommendations:
            recommendations.append(
                "Keep existing tests green and add coverage for new behavior in each PR."
            )
        summary = (
            f"Detected {profile.test_file_count} test-like files and "
            f"{len(risky_source_files)} risky source files needing regression coverage."
        )
        return AgentResult(
            agent=self.name,
            summary=summary,
            recommendations=tuple(recommendations),
            metadata={"risky_source_files": sorted(risky_source_files)},
        )


class RefactorPlannerAgent:
    name = "Refactor Planner Agent"

    def run(self, profile: RepositoryProfile) -> AgentResult:
        large_files = [file for file in profile.files if file.lines >= 300]
        long_functions = [file for file in profile.files if file.max_function_lines >= 60]
        recommendations: list[str] = []
        for file in sorted(large_files, key=lambda item: item.lines, reverse=True)[:5]:
            recommendations.append(
                f"Split {file.path} into smaller modules; it currently has {file.lines} lines."
            )
        sorted_long_functions = sorted(
            long_functions,
            key=lambda item: item.max_function_lines,
            reverse=True,
        )
        for file in sorted_long_functions[:5]:
            recommendations.append(
                f"Extract branches from {file.path}; longest function has "
                f"{file.max_function_lines} lines."
            )
        if not recommendations:
            recommendations.append(
                "No major size-based refactor pressure detected in scanned files."
            )
        summary = f"Found {len(large_files)} large files and {len(long_functions)} long functions."
        return AgentResult(
            agent=self.name,
            summary=summary,
            recommendations=tuple(recommendations),
            metadata={
                "large_files": [file.path for file in large_files],
                "long_function_files": [file.path for file in long_functions],
            },
        )


class ReportWriterAgent:
    name = "Report Writer Agent"

    def __init__(self, generator: TextGenerator):
        self.generator = generator

    def run(self, profile: RepositoryProfile, results: tuple[AgentResult, ...]) -> AgentResult:
        prompt = self._build_prompt(profile, results)
        generated_summary = self.generator.complete(prompt)
        top_recommendations: list[str] = []
        for result in results:
            top_recommendations.extend(result.recommendations[:2])
        return AgentResult(
            agent=self.name,
            summary=generated_summary,
            recommendations=tuple(top_recommendations[:8]),
            metadata={"source_agents": [result.agent for result in results]},
        )

    @staticmethod
    def _build_prompt(profile: RepositoryProfile, results: tuple[AgentResult, ...]) -> str:
        result_summaries = "\n".join(f"- {result.agent}: {result.summary}" for result in results)
        return (
            "Write a concise engineering health summary for this repository.\n"
            f"Root: {profile.root}\n"
            f"Files: {len(profile.files)}\n"
            f"Lines: {profile.total_lines}\n"
            f"Findings: {len(profile.findings)}\n"
            f"Agent summaries:\n{result_summaries}"
        )
