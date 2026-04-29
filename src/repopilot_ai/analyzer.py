from __future__ import annotations

import ast
import re
from pathlib import Path

from .config import ScanConfig
from .models import FileProfile, Finding, RepositoryProfile, SourceLocation, relative_path

SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|secret|token|password|private[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}['\"]"
)
TODO_PATTERN = re.compile(r"\b(TODO|FIXME|HACK)\b", re.IGNORECASE)
BROAD_EXCEPT_PATTERN = re.compile(r"except\s+(Exception|BaseException)?\s*:")
EVAL_PATTERN = re.compile(r"\b(eval|exec)\s*\(")
DEBUG_PATTERN = re.compile(r"\b(print|console\.log)\s*\(")


class RepositoryAnalyzer:
    """Static repository analyzer used by the agent workflow."""

    def __init__(self, config: ScanConfig):
        self.config = config

    def scan(self) -> RepositoryProfile:
        files: list[FileProfile] = []
        findings: list[Finding] = []
        for path in sorted(self.config.root.rglob("*")):
            if not self.config.should_scan(path):
                continue
            text = self._read_text(path)
            if text is None:
                continue
            profile = self._profile_file(path, text)
            files.append(profile)
            findings.extend(self._find_file_risks(path, text, profile))
        return RepositoryProfile(
            root=str(self.config.root),
            files=tuple(files),
            findings=tuple(findings),
        )

    def _read_text(self, path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            try:
                return path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                return None
        except OSError:
            return None

    def _profile_file(self, path: Path, text: str) -> FileProfile:
        relative = relative_path(path, self.config.root)
        lines = text.splitlines()
        functions: tuple[str, ...] = ()
        max_function_lines = 0
        if path.suffix == ".py":
            functions, max_function_lines = self._python_function_metrics(text)
        return FileProfile(
            path=relative,
            suffix=path.suffix.lower(),
            lines=len(lines),
            non_empty_lines=sum(1 for line in lines if line.strip()),
            todo_count=len(TODO_PATTERN.findall(text)),
            functions=functions,
            max_function_lines=max_function_lines,
            has_tests=self._looks_like_test_file(path),
        )

    def _python_function_metrics(self, text: str) -> tuple[tuple[str, ...], int]:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return (), 0
        names: list[str] = []
        max_lines = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                names.append(node.name)
                end_lineno = getattr(node, "end_lineno", node.lineno)
                max_lines = max(max_lines, end_lineno - node.lineno + 1)
        return tuple(names), max_lines

    def _find_file_risks(self, path: Path, text: str, profile: FileProfile) -> list[Finding]:
        findings: list[Finding] = []
        lines = text.splitlines()
        for index, line in enumerate(lines, start=1):
            findings.extend(self._line_findings(path, index, line.strip()))
        if profile.lines > self.config.max_file_lines:
            findings.append(
                self._finding(
                    path,
                    1,
                    lines[0].strip() if lines else "",
                    "maintainability",
                    "medium",
                    "Large file may hide unrelated responsibilities",
                    f"{profile.path} has {profile.lines} lines, making review and testing harder.",
                    "Split the file by feature boundary or domain responsibility.",
                    0.70,
                )
            )
        if profile.max_function_lines > self.config.max_function_lines:
            findings.append(
                self._finding(
                    path,
                    1,
                    profile.functions[0] if profile.functions else "function",
                    "maintainability",
                    "medium",
                    "Long function detected",
                    f"Longest function in {profile.path} has {profile.max_function_lines} lines.",
                    "Extract smaller functions with focused tests around each branch.",
                    0.72,
                )
            )
        if profile.todo_count >= 3:
            findings.append(
                self._finding(
                    path,
                    1,
                    "TODO/FIXME markers",
                    "maintainability",
                    "low",
                    "Accumulated TODO/FIXME markers",
                    f"{profile.path} contains {profile.todo_count} TODO/FIXME/HACK markers.",
                    "Turn recurring TODOs into tracked issues and remove stale notes.",
                    0.68,
                )
            )
        return findings

    def _line_findings(self, path: Path, line_number: int, line: str) -> list[Finding]:
        findings: list[Finding] = []
        if SECRET_PATTERN.search(line):
            findings.append(
                self._finding(
                    path,
                    line_number,
                    line,
                    "security",
                    "critical",
                    "Possible hard-coded secret",
                    "A credential-like value appears in source code.",
                    "Move secrets to a vault or environment variable and rotate the exposed value.",
                    0.88,
                )
            )
        if EVAL_PATTERN.search(line):
            findings.append(
                self._finding(
                    path,
                    line_number,
                    line,
                    "security",
                    "high",
                    "Dynamic code execution",
                    "Dynamic execution can turn untrusted input into remote code execution.",
                    "Replace eval/exec with a parser, allow-list, or explicit command mapping.",
                    0.82,
                )
            )
        if BROAD_EXCEPT_PATTERN.search(line):
            findings.append(
                self._finding(
                    path,
                    line_number,
                    line,
                    "reliability",
                    "medium",
                    "Broad exception handler",
                    "Catching every exception can hide failures and make debugging harder.",
                    "Catch specific exception types and log actionable context.",
                    0.78,
                )
            )
        if TODO_PATTERN.search(line):
            findings.append(
                self._finding(
                    path,
                    line_number,
                    line,
                    "maintainability",
                    "low",
                    "Open maintenance marker",
                    "A TODO/FIXME/HACK marker should be tracked or resolved.",
                    "Create an issue with owner and deadline, or remove stale comments.",
                    0.62,
                )
            )
        if DEBUG_PATTERN.search(line) and "# noqa" not in line:
            findings.append(
                self._finding(
                    path,
                    line_number,
                    line,
                    "reliability",
                    "low",
                    "Debug output in source",
                    "Debug statements may leak data or create noisy logs.",
                    "Use structured logging with levels and redact sensitive values.",
                    0.58,
                )
            )
        return findings

    def _finding(
        self,
        path: Path,
        line: int,
        snippet: str,
        category: str,
        severity: str,
        title: str,
        message: str,
        recommendation: str,
        confidence: float,
    ) -> Finding:
        return Finding(
            category=category,  # type: ignore[arg-type]
            severity=severity,  # type: ignore[arg-type]
            title=title,
            message=message,
            location=SourceLocation(relative_path(path, self.config.root), line, snippet[:180]),
            confidence=confidence,
            recommendation=recommendation,
        )

    @staticmethod
    def _looks_like_test_file(path: Path) -> bool:
        normalized = str(path).replace("\\", "/").lower()
        return (
            "/test" in normalized
            or normalized.endswith("_test.py")
            or normalized.endswith(".test.ts")
        )
