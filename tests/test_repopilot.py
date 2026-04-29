from __future__ import annotations

from pathlib import Path

from repopilot_ai.orchestrator import RepoPilot
from repopilot_ai.reporter import ReportRenderer


def test_scan_detects_security_and_reliability_findings(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / "app.py").write_text(
        "API_TOKEN = 'sk-demo-secret-value'\n"
        "def run(value):\n"
        "    try:\n"
        "        return eval(value)\n"
        "    except Exception:\n"
        "        print('failed')\n"
        "        return None\n",
        encoding="utf-8",
    )

    report = RepoPilot(project).run()

    titles = {finding.title for finding in report.findings}
    assert "Possible hard-coded secret" in titles
    assert "Dynamic code execution" in titles
    assert "Broad exception handler" in titles
    assert any(result.agent == "Risk Scout Agent" for result in report.agent_results)


def test_markdown_report_contains_agent_sections(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / "main.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")

    markdown = ReportRenderer().markdown(RepoPilot(project).run())

    assert "# RepoPilot AI Scan Report" in markdown
    assert "Risk Scout Agent" in markdown
    assert "Test Strategist Agent" in markdown
    assert "Refactor Planner Agent" in markdown


def test_json_report_is_machine_readable(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / "README.md").write_text("# Demo\n", encoding="utf-8")

    json_report = ReportRenderer().json(RepoPilot(project).run())

    assert '"agent": "Report Writer Agent"' in json_report
    assert '"files"' in json_report
