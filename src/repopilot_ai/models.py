from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

Severity = Literal["low", "medium", "high", "critical"]
Category = Literal["security", "reliability", "maintainability", "testing", "documentation"]


@dataclass(frozen=True)
class SourceLocation:
    path: str
    line: int
    snippet: str


@dataclass(frozen=True)
class Finding:
    category: Category
    severity: Severity
    title: str
    message: str
    location: SourceLocation
    confidence: float = 0.75
    recommendation: str = "Review and address this finding."

    @property
    def priority_score(self) -> float:
        severity_weight = {"low": 1, "medium": 2, "high": 3, "critical": 4}[self.severity]
        return severity_weight * self.confidence


@dataclass(frozen=True)
class FileProfile:
    path: str
    suffix: str
    lines: int
    non_empty_lines: int
    todo_count: int
    functions: tuple[str, ...] = ()
    max_function_lines: int = 0
    has_tests: bool = False


@dataclass(frozen=True)
class RepositoryProfile:
    root: str
    files: tuple[FileProfile, ...]
    findings: tuple[Finding, ...]

    @property
    def total_lines(self) -> int:
        return sum(file.lines for file in self.files)

    @property
    def language_mix(self) -> dict[str, int]:
        mix: dict[str, int] = {}
        for file in self.files:
            mix[file.suffix or "[no extension]"] = mix.get(file.suffix or "[no extension]", 0) + 1
        return dict(sorted(mix.items()))

    @property
    def test_file_count(self) -> int:
        return sum(1 for file in self.files if file.has_tests)


@dataclass(frozen=True)
class AgentResult:
    agent: str
    summary: str
    findings: tuple[Finding, ...] = ()
    recommendations: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ScanReport:
    profile: RepositoryProfile
    agent_results: tuple[AgentResult, ...]

    @property
    def findings(self) -> tuple[Finding, ...]:
        return tuple(
            sorted(
                self.profile.findings,
                key=lambda finding: finding.priority_score,
                reverse=True,
            )
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def relative_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")
