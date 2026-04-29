# GitHub Upload Guide

下面步骤适合 Windows PowerShell。

## 方式一：GitHub 网页创建仓库 + 本地推送

1. 打开 GitHub，点击 New repository。
2. Repository name 建议填写：`repopilot-ai`。
3. 选择 Public。
4. 不要勾选 “Add a README file”，因为本地已经有 README。
5. 创建后复制仓库 URL，例如：`https://github.com/你的用户名/repopilot-ai.git`。
6. 回到 PowerShell，在项目目录执行：

```powershell
cd "C:\Users\ASUS\Documents\Codex\2026-04-29-token-github"
git init
git add .
git commit -m "Initial commit: RepoPilot AI"
git branch -M main
git remote add origin https://github.com/你的用户名/repopilot-ai.git
git push -u origin main
```

## 方式二：使用 GitHub CLI

如果你已安装并登录 GitHub CLI：

```powershell
cd "C:\Users\ASUS\Documents\Codex\2026-04-29-token-github"
git init
git add .
git commit -m "Initial commit: RepoPilot AI"
gh repo create repopilot-ai --public --source . --remote origin --push
```

## 上传后建议

- 打开 Actions 页面确认 CI 通过。
- 在 README 里补一张运行截图。
- 申请表中填写 `docs/application-answer.md` 的中文版本。
- 如果表单要求项目链接，填写 GitHub 仓库首页链接。
