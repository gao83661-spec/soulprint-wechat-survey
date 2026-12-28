# Changelog

## v1.2.1 — 2026-12-28

- 删除 `.env.example` 末尾残留的补丁结束标记。
- 首次启动不再在控制台明文输出自动生成的后台密码，只提示密码保存在 `data/admin_password.txt`；README 与 `.env.example` 注释同步调整。
- 发行包改为由 Git 提交内容打包，减少与仓库源码的换行差异。

## v1.2.0 — 2026-12-28

新增六段人格模板（Codex 提供）与网站链接来源说明。

- **内置六段人格生成模板**：新增 `templates/通用-六段生成模板-校订稿.txt`（**由 Codex 提供，校订稿**）。
  - 后台详情页新增「AI 生成六段人格稿（Codex 模板）」按钮；兼容 52 题、204 题及不完整资料，输出六节第一人称人格稿；
  - 只需配置 OpenAI 兼容接口，不需要本机提示词文件；
  - 结果保存到 `personas`，可下载人格 JSON/TXT；模板正文随本仓库/发行包分发。
- 保留原版三风格（写实复刻 / 柔光滤镜 / 戏剧放大）生成；其系统提示词与风格指令仍需本机 `data/prompts.json`，不随公共仓库分发。
- 新增 **`docs/网站链接来源与前后台.md`**：
  - 说明问卷网址的三种来源：本机 `127.0.0.1:8788`、隧道服务分配的临时域名、自己购买的固定 HTTPS 域名；
  - 列出用到的开源/外部项目及来源：本仓库、God-ATian/persona-mirror、Cloudflare cloudflared、Tunnelmole 客户端/服务端、serveo.net、segno，以及 Codex 六段模板；
  - 明确 **前台**（`/s/sketch`、`/s/deep`）与 **后台**（`/admin` 及导出/回放/AI）是同一个 `server.py`、同一个域名/端口下的不同路由与权限。
- README、`docs/临时公网链接.md`、`docs/常见问题.md`、`docs/使用说明-填写到回放.md`、`.env.example`、`THIRD_PARTY_NOTICES.md` 同步补充来源与模板说明。
- 重新打包并校验发行包。

## v1.1.2 — 2026-12-28

文档与发布说明整理（无功能变化）。

- 统一版本号与本 README / 发行包文件名（v1.1.2）。
- 文档与脚本示例改用占位符，工具查找使用 `PATH` / 系统环境变量，不依赖固定盘符路径。
- 重新打包发行包并校验。

## v1.1.1 — 2026-12-28

文档与脚本整理（无功能变化）。

- README 发布包路径说明整理；文档与补丁工具示例路径统一改为 `<人格拓印机目录>` 占位符。
- `start-ssh-tunnel.py`、`start-tunnelmole.py` 改为通过 `PATH` 与系统环境变量查找 `ssh` / `npx`，不再硬编码盘符安装路径。
- `soulprint_bank.json` 的 `source` 字段去掉“本机已部署实例”字样，仅保留上游项目与版本信息。
- 原版三风格提示词文本仍只保存在使用者本机的 `data/prompts.json`，不随仓库或发行包分发。

## v1.1.0 — 2026-12-28

详细文档版。

### 新增

- **后台「下载中心」**（位于 `/admin` 页面上方）：
  - 下载全部答卷 JSON（`/admin/export.json`）
  - 下载全部数据 ZIP（`/admin/export.zip`：含 `export.json`、`responses.jsonl`、`soulprint_bank.json`、速写/深描 CSV、每份 `answers/<submitId>.json` 与 `readable/<submitId>.md`）
  - 下载问卷题库 JSON（`/admin/bank.json`，即 `soulprint_bank.json`：52/204 题；**不含提示词文本**）
  - 速写版 / 深描版 CSV
- **详细文档**：
  - 重写 `README.md`（目录、GitHub 项目对照、发行版说明、快速开始、后台/下载中心、回放与原版导入、FAQ 等）
  - 新增 `docs/临时公网链接.md`（Cloudflare Quick Tunnel / Tunnelmole / serveo / localhost.run 的实测对比、`PUBLIC_URL_FILE` 原理、故障排查、微信 OAuth 限制）
  - 新增 `docs/微信公众号授权配置.md`
  - 新增 `docs/使用说明-填写到回放.md`
  - 新增 `docs/数据格式.md`
  - 新增 `docs/常见问题.md`

### 说明

- 本版本仍使用原版面具镜 / persona-mirror 的 52 / 204 题题库，无题目变更；**公共仓库与发行包不再包含上游原版提示词文本**：原版三风格所需的提示词请在本机 `data/prompts.json`（或 `PROMPTS_FILE`）中自行提供；后台新增使用本机提示词加载逻辑。
- GitHub Release 附件为 `soulprint-wechat-survey-v1.1.0.zip` 与对应 `.sha256`。

## v1.0.0 — 2026-12-28

首个公开发行版。

### 包含

- 从上游 **面具镜 / SOULPRINT·人格拓印机**（`God-ATian/persona-mirror` v1.4.0，MIT）导出的原版题库快照：
  - 速写版（quick）52 题 / 7 章，至少答 24 题 + 称呼必答；
  - 深描版（deep）204 题 / 7 章，至少答 60 题 + 称呼必答；
- 题型：单选、多选（带 `max_select`）、1–5 量表、文本（称呼、加餐），选项与原版保持一致。
- 微信网页授权（公众号 OAuth `snsapi_userinfo`，点一次「允许」）与手动昵称/模拟授权兜底。
- 填写端：开头「提交人（选填）」、localStorage 草稿恢复（刷新/误关可恢复）、按章节作答、检查页可回改、「提交答卷」→ 二次确认「确认上传」→ 仅显示已完成。
- `submitId` 幂等：同一个 submitId 重发直接忽略；同一个人可重复提交，按第 1/2/3…次分别保留，不覆盖旧记录。
- 落盘：`data/survey.db`（SQLite）+ `data/responses.jsonl`（每次成功提交追加一行）。
- 发起人后台 `/admin`：提交列表（含次数、提交人自填姓名、微信昵称）、逐题明细、可读版 Markdown、CSV/JSON 导出、SOULPRINT 原版格式答卷 JSON、人格提示词生成（OpenAI 兼容接口，需在本机自行提供提示词）。
- **本地回放页** `/admin/replay/<submitId>`：按章节顺序自动高亮并勾选答案（只读，可暂停/跳过）。
- **一键带入原版面具镜/人格拓印机**：`tools/patch_soulprint.py` 给上游 `public/app.js` 添加 `#soulprint-import=` 导入支持（支持 `hashchange`；无 hash 时不影响原版），并在原版里直接进入「最后检查」页。
- **桌面收件箱** `inbox.py`（Tkinter）：按提交人/微信昵称/次数列出每份提交，中文逐题显示，支持一键带入原版。
- **可选 AI 生成**：`OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL`（可选 `OPENAI_TEMPERATURE` / `OPENAI_MAX_TOKENS`）。
- **可选 Webhook**：`RESULT_WEBHOOK_URL`（包含 submitId / attempt / submitterName / 答案 / 原版答卷导出）。
- **临时公网隧道**：Cloudflare Quick Tunnel（`start-tunnel.py`）、Tunnelmole（`start-tunnelmole.py`，备用首选）、serveo.net SSH（`start-ssh-tunnel.py`）；均写入 `data/public_url.txt`，`PUBLIC_URL_FILE` 让链接/二维码/回调自动跟随。

### 已知限制

- 临时免费隧道地址会变化/断开；不能稳定用于微信公众号网页授权域名（如需自动读取微信昵称头像，需要固定的 HTTPS 域名 + 服务号/测试号配置）。
- 上游原版重装/更新覆盖 `public/app.js` 后，需要重新运行 `tools/patch_soulprint.py`。
- 默认没有公开的预编译可执行文件；运行需要 Python 3.9+（收件箱需 tkinter）。

### 致谢

题库、选项与模式信息来自 [God-ATian/persona-mirror](https://github.com/God-ATian/persona-mirror)（**面具镜** / SOULPRINT·人格拓印机，MIT）；上游原版提示词文本不随本项目分发。二维码由 segno（BSD）生成。
