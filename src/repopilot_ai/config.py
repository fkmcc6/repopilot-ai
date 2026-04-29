from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_INCLUDE_SUFFIXES = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".md",
    ".toml",
    ".yaml",
    ".yml",
    ".json",
}

DEFAULT_EXCLUDE_PARTS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".mypy_cache",
}


@dataclass(frozen=True)
class ScanConfig:
    """Configuration for a repository scan."""

    root: Path
    include_suffixes: set[str] = field(default_factory=lambda: set(DEFAULT_INCLUDE_SUFFIXES))
    exclude_parts: set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDE_PARTS))
    max_file_bytes: int = 250_000
    max_function_lines: int = 80
    max_file_lines: int = 900

    def should_scan(self, path: Path) -> bool:
        if path.is_dir():
            return False
        if any(part in self.exclude_parts for part in path.parts):
            return False
        if path.suffix.lower() not in self.include_suffixes:
            return False
        try:
            return path.stat().st_size <= self.max_file_bytes
        except OSError:
            return False
