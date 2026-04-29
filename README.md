# RepoPilot AI

RepoPilot AI 是一个面向中小型研发团队的多 Agent 代码库维护助手。它会扫描仓库、识别维护风险、生成测试建议、估算修复优先级，并输出适合直接放进 Pull Request 的 Markdown / JSON 报告。

这个项目适合用于展示“Agent 或 AI 驱动构建的具体成果”：它不是单次问答，而是把代码库巡检拆成多个可复用 Agent，通过统一上下文、证据引用和评分机制协同完成研发维护任务。

## 解决的痛点

- 代码评审前缺少稳定的自动预审，重复问题经常进入 PR。
- 小团队没有专职架构治理人员，技术债难以持续盘点。
- 线上 Bug 复盘后缺少可落地的测试补齐建议。
- 代码库规模变大后，人工很难快速定位高风险文件。

## 核心能力

- **Repository Scanner**：递归扫描 Python / JavaScript / TypeScript / Markdown 等文件，生成仓库画像。
- **Risk Scout Agent**：识别危险模式，例如硬编码密钥、宽泛异常、TODO/FIXME、过长函数、裸 `eval`。
- **Test Strategist Agent**：根据源码结构和风险点生成测试补齐计划。
- **Refactor Planner Agent**：按影响面、复杂度和置信度排序重构建议。
- **Report Writer Agent**：汇总证据，输出 PR-ready Markdown 和机器可读 JSON。
- **Optional LLM Adapter**：可接入真实大模型增强摘要、PR 描述和修复建议；未配置 API Key 时使用本地规则引擎运行。

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
repopilot scan examples/sample_project --format markdown --output report.md
```

也可以直接用 Python 模块运行：

```bash
python -m repopilot_ai.cli scan examples/sample_project --format json --output report.json
```

## 示例输出

完整样例报告见 [`docs/sample-report.md`](docs/sample-report.md)。

```text
Repository: examples/sample_project
Files scanned: 3
Findings: 5
Top priorities:
1. security: possible hard-coded secret in app.py
2. security: dynamic code execution in app.py
3. reliability: broad exception in app.py
```

## 项目结构

```text
src/repopilot_ai/
  agents.py          # 多 Agent 角色与协作逻辑
  analyzer.py        # 静态扫描与风险识别
  cli.py             # 命令行入口
  config.py          # 扫描配置
  llm.py             # 可选 LLM 适配器
  models.py          # 数据模型
  orchestrator.py    # 工作流编排
  reporter.py        # Markdown / JSON 报告生成
tests/               # 单元测试
examples/            # 示例待扫描项目
docs/                # 架构说明与申请文案
```

## 为什么适合申请高档 token plan

RepoPilot AI 的真实使用方式是每天扫描多个业务仓库，并在 PR 创建、夜间巡检、版本发布前各运行一次。一次完整巡检会把仓库摘要、风险证据、测试日志、历史改动和多 Agent 中间结果传入模型；20 人团队按 30 个仓库、每日 2-3 轮扫描估算，日消耗可达数百万到千万级 token。项目越落地，token 使用越稳定且有清晰 ROI：减少评审返工、提前发现风险、补齐测试覆盖。

## GitHub 展示建议

1. 上传完整项目代码。
2. 在 README 顶部放一张终端运行截图。
3. 在 GitHub Actions 中展示测试通过。
4. 在 `docs/application-answer.md` 中保留申请表可直接粘贴的中文成果说明。
5. 后续可增加真实 OpenAI API 调用、自动创建 PR、GitHub App webhook。

## 许可证

MIT
