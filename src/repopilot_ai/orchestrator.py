from __future__ import annotations

from pathlib import Path

from .agents import RefactorPlannerAgent, ReportWriterAgent, RiskScoutAgent, TestStrategistAgent
from .analyzer import RepositoryAnalyzer
from .config import ScanConfig
from .llm import build_generator
from .models import ScanReport


class RepoPilot:
    """Orchestrates the repository scan and multi-agent analysis."""

    def __init__(self, root: Path, use_llm: bool = False):
        self.root = root.resolve()
        self.use_llm = use_llm

    def run(self) -> ScanReport:
        config = ScanConfig(root=self.root)
        profile = RepositoryAnalyzer(config).scan()
        risk_result = RiskScoutAgent().run(profile)
        test_result = TestStrategistAgent().run(profile)
        refactor_result = RefactorPlannerAgent().run(profile)
        initial_results = (risk_result, test_result, refactor_result)
        writer_result = ReportWriterAgent(build_generator(self.use_llm)).run(
            profile,
            initial_results,
        )
        return ScanReport(profile=profile, agent_results=initial_results + (writer_result,))
