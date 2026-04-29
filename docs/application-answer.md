# Token Plan Application Answer

## 申请框可直接粘贴版本（约 430 字）

我构建了 RepoPilot AI，一个面向研发团队的多 Agent 代码库维护助手。它解决的核心痛点是：中小团队缺少持续的代码健康巡检，技术债、安全风险和测试缺口往往等到 PR 评审或线上事故后才暴露，导致返工成本高、评审效率低。RepoPilot AI 会扫描仓库结构和源码证据，由 Repository Scanner 生成代码画像，再由 Risk Scout Agent 识别硬编码密钥、宽泛异常、复杂函数、TODO/FIXME 等风险；Test Strategist Agent 根据风险文件生成回归测试和边界用例建议；Refactor Planner Agent 按影响面和复杂度给出分阶段重构计划；Report Writer Agent 最后汇总成 PR-ready Markdown/JSON 报告。后续会接入 GitHub App，在 PR 创建、夜间巡检、版本发布前自动运行，并结合 LLM 生成修复建议、PR 摘要和跨仓库风险聚类。按 20 人团队、30 个仓库、每日 2-3 轮扫描估算，每次需要处理仓库摘要、代码片段、测试日志、历史提交和多 Agent 中间结果，稳定日消耗可达数百万到千万级 token，同时能显著减少评审返工和线上缺陷。

## 更强版本（适合 1000-1200 字上限）

我构建了 RepoPilot AI，一个面向中小研发团队的多 Agent 代码库维护助手，用 AI 把“代码健康巡检、测试补齐、重构规划、PR 预审”变成可持续自动化流程。它解决的核心痛点是：团队规模增长后，代码评审经常被低级问题占用，技术债没有持续盘点机制，测试缺口只有在线上事故后才被发现；而单纯依赖人工 Review 成本高、标准不一致，也无法每天覆盖多个仓库。RepoPilot AI 的目标不是做一次性问答，而是成为接入 GitHub 工作流的研发维护 Agent。

核心逻辑流如下：首先 Repository Scanner 递归扫描仓库，提取语言分布、文件规模、函数复杂度、测试目录、TODO/FIXME、异常处理、危险 API、疑似密钥等证据，形成 Repository Profile。然后进入多 Agent 协作：Risk Scout Agent 负责安全、可靠性和可维护性风险识别，例如硬编码 token、裸 eval、宽泛 except、过长函数、缺少输入校验等，并为每条发现保留文件路径、行号、证据和置信度；Test Strategist Agent 根据高风险文件和现有测试结构，生成回归测试、边界用例、异常路径和集成测试建议；Refactor Planner Agent 按影响面、复杂度、修改风险和收益排序，输出可分阶段执行的重构计划；Report Writer Agent 汇总各 Agent 的中间结果，生成 Markdown 和 JSON 两种报告，Markdown 可直接粘贴到 Pull Request，JSON 可供 CI 或看板系统消费。

项目当前已实现可本地运行的规则引擎和 CLI，即使没有 API Key 也能完成扫描、评分和报告生成；后续会接入 OpenAI API 作为 LLM Adapter，用于更深的代码语义理解、自动生成 PR 摘要、根据测试日志解释失败原因、对历史 incident 做相似问题聚类，并在 GitHub App/Webhook 中实现 PR 创建时自动评论、夜间批量巡检和版本发布前质量门禁。真实落地场景中，20 人研发团队通常会维护 20-30 个活跃仓库，每个仓库每天至少在 PR、夜间巡检、发布前运行 2-3 次。每次运行会把仓库摘要、关键源码片段、测试日志、依赖变更、历史提交、issue 背景和多个 Agent 的中间推理结果传入模型，再生成修复建议和 PR 描述，因此 token 消耗稳定、持续且与业务价值直接相关。保守估算，日消耗可以达到数百万 token；在多仓库、多 PR 并行和回归分析场景下，可进一步达到千万级 token。这个项目能用明确的工程指标衡量收益：减少 PR 返工次数、缩短 Review 时间、提前发现安全和可靠性风险、提升测试覆盖质量。

## 填写提醒

- 不要承诺虚假的用户规模或线上部署状态。
- 如果当前还没接入真实 OpenAI API，可以写“已实现本地规则引擎，正在接入 LLM Adapter”。
- 如果要求 GitHub 链接，先上传本仓库，再填写 README 和 docs 链接。
