# SOULPRINT 微信问卷 · 52 题 / 204 题

[![Latest release](https://img.shields.io/github/v/release/gao83661-spec/soulprint-wechat-survey?display_name=tag)](https://github.com/gao83661-spec/soulprint-wechat-survey/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

给 **面具镜 / SOULPRINT·人格拓印机** 做的微信问卷收集端：直接使用上游原版题库（**速写版 52 题 / 深描版 204 题**），加上微信授权、草稿、防重复、后台收件箱、可读版导出、本地回放、把答卷一键带回本机原版人格拓印机、内置 **六段人格稿生成模板（Codex 提供）**，以及一条从“没有域名”到“临时公网链接”的完整指引。

> **最后更新：v1.2.1** — Codex 六段人格模板、《网站链接来源与前后台》文档；修复首次启动明文输出后台密码与 `.env.example` 残留补丁标记。下载见下方 [发行版](#发行版releases)。

> **安全声明：本仓库与所有发行包都不包含任何密码、API Key、登录 token。** AI 生成只有两种：① 内置公开模板 `templates/通用-六段生成模板-校订稿.txt`（由 Codex 提供）；② 原版三风格提示词，需要你在本机 `data/prompts.json`（或 `.env` 的 `PROMPTS_FILE`）中自行提供，不随仓库分发。未提供本机提示词时问卷、下载、回放、原版导入和六段模板生成不受影响。

> **网站网址从哪来？前台和后台怎么区分？用了哪些开源项目？** 见独立文档 **[docs/网站链接来源与前后台.md](docs/网站链接来源与前后台.md)**（本 README 第 8.5 节也有摘要）。

---

## 目录

- [一、这个项目是什么（以及不是什么）](#一这个项目是什么以及不是什么)
- [二、用到的 GitHub 项目与组件](#二用到的-github-项目与组件)
- [三、发行版（Releases）](#三发行版releases)
- [四、功能](#四功能)
- [五、整体结构](#五整体结构)
- [六、快速开始（本机 5 分钟）](#六快速开始本机-5-分钟)
- [七、两条链接与答题流程](#七两条链接与答题流程)
- [八、临时公网链接怎么解决（重点）](#八临时公网链接怎么解决重点)
- [九、正式上线：固定域名 + 微信昵称头像](#九正式上线固定域名--微信昵称头像)
- [十、后台、下载中心、收件箱](#十后台下载中心收件箱)
- [十一、本地回放与带入原版人格拓印机](#十一本地回放与带入原版人格拓印机)
- [十二、AI 生成与 Webhook（可选）](#十二ai-生成与-webhook可选)
- [十三、数据格式、submitId 与重复提交](#十三数据格式submitid-与重复提交)
- [十四、配置项（.env）](#十四配置项env)
- [十五、常见问题](#十五常见问题)
- [十六、测试与已知限制](#十六测试与已知限制)
- [十七、项目结构](#十七项目结构)
- [十八、许可与致谢](#十八许可与致谢)
- [独立文档：网站链接来源与前后台](docs/网站链接来源与前后台.md)

---

## 一、这个项目是什么（以及不是什么）

**是：**

- 一套可以运行在你电脑上的微信问卷站点（默认 `http://127.0.0.1:8788`）：
  - 填写端：`/s/sketch`（速写版 52 题）、`/s/deep`（深描版 204 题）
  - 发起人后台：`/admin`（查看、下载、回放、生成人格提示词）
  - 本地回放页：`/admin/replay/<submitId>`
- 一个小巧的桌面收件箱：`inbox.py`（双击 `打开收件箱.bat`）
- 把答案带回本机原版人格拓印机的补丁工具：`tools/patch_soulprint.py`
- 三种把本机服务临时暴露成公网 HTTPS 的脚本（Cloudflare Quick Tunnel / Tunnelmole / serveo SSH）

**不是：**

- 不是在线托管服务，也没有“别人家的后台”。你发给别人的 `https://…/s/sketch` 是你自己这台电脑上的 `server.py`（通过隧道暴露）；`/admin` 也是你自己电脑上的 `server.py` 页面。
- 不是原版人格拓印机的复刻/替代品。原版是另一个独立项目（见下节），本项目只导出了它的题库快照，并可以给它的前端打一个可还原的小补丁，用来导入答卷。

---

## 二、用到的 GitHub 项目与组件

| 用途 | 项目 / 组件 | 说明 |
|---|---|---|
| **问卷网页 + 后台 + 回放 + 收件箱** | **本仓库**：[gao83661-spec/soulprint-wechat-survey](https://github.com/gao83661-spec/soulprint-wechat-survey) | 你发出去的公网链接（`/s/...`、`/admin`）打开的全部是这个仓库的代码。MIT。 |
| **题库、模式信息、原版人格拓印机** | **面具镜 / SOULPRINT·人格拓印机**：[God-ATian/persona-mirror](https://github.com/God-ATian/persona-mirror)（v1.4.0，作者 神-阿提安 / God-ATian，MIT） | `soulprint_bank.json` 是从上游导出的题库快照（题目/选项/模式信息；**不含提示词文本**；未打包上游程序本体）。`tools/patch_soulprint.py` 面向上游 `public/app.js`。上游是本项目“根据其原项目改进”的来源。 |
| **六段人格生成模板** | **Codex 六段模板（校订稿）**：`templates/通用-六段生成模板-校订稿.txt`（由 Codex 提供） | 后台「用六段模板生成人格稿（Codex 模板）」直接使用；兼容 52/204 题与不完整资料；无需本机提示词。模板正文随本仓库分发。 |
| 二维码生成 | [heuer/segno](https://github.com/heuer/segno)（v1.6.6，BSD） | 已随仓库附带在 `vendor/segno/`。 |
| Cloudflare 隧道 | [cloudflare/cloudflared](https://github.com/cloudflare/cloudflared)；[Quick Tunnels 文档](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) | 需自行安装（`winget install --id Cloudflare.cloudflared` 或下载 exe 放到 `tools/`）；`*.trycloudflare.com` 是 Quick Tunnel 临时分配的匿名域名，部分网络会 429。 |
| Tunnelmole 备用隧道 | 客户端 [robbie-cahill/tunnelmole-client](https://github.com/robbie-cahill/tunnelmole-client)（MIT）；服务端 [robbie-cahill/tunnelmole-service](https://github.com/robbie-cahill/tunnelmole-service)（AGPLv3）；文档 <https://tunnelmole.com/docs/> | 需要 Node.js/npx，`npx --yes tunnelmole 8788`；`*.tunnelmole.net` 由 Tunnelmole 服务分配；Cloudflare 429 时的默认备用。 |
| SSH 备用隧道 | serveo.net（第三方服务） | 用系统自带 `ssh.exe` 反向转发；免费会话可能掉线。 |

> 网站/后台是哪个项目、网址从哪来、前台和后台怎么区分：**问卷站点、后台、本地回放、桌面收件箱、JSON 导出都是本仓库 `server.py` 等代码；原版人格拓印机是 `God-ATian/persona-mirror`；公网域名由隧道服务商临时分配或你自己购买。** 完整说明见 **[docs/网站链接来源与前后台.md](docs/网站链接来源与前后台.md)**。

---

## 三、发行版（Releases）

- 发行版页面：<https://github.com/gao83661-spec/soulprint-wechat-survey/releases>
- 最新发行版：**v1.2.1**

最新 Release 附件包含：

| 附件 | 说明 |
|---|---|
| `soulprint-wechat-survey-v1.2.1.zip` | **可直接解压运行的完整发行包**（源码 + 静态资源 + 题库快照 + vendor 二维码库 + 文档 + Codex 六段模板 + 脚本；不含 `.env`、`data/`、测试文件、cloudflared 二进制） |
| `soulprint-wechat-survey-v1.2.1.zip.sha256` | 压缩包 SHA256 校验文件 |

校验方法（任选）：

```powershell
# Windows PowerShell
Get-FileHash .\soulprint-wechat-survey-v1.2.1.zip -Algorithm SHA256
Get-Content .\soulprint-wechat-survey-v1.2.1.zip.sha256
```

```bash
# Linux / macOS
sha256sum -c soulprint-wechat-survey-v1.2.1.zip.sha256
```

> GitHub Release 页面上的 `Source code (zip/tar.gz)` 是 GitHub 自动打包的源码快照，也可以用；**正式发行包以 `soulprint-wechat-survey-vX.Y.Z.zip` 附件为准**（解压即用，目录结构完整）。请使用 Releases 页面 Latest 版本（当前 v1.2.1）。

---

## 四、功能

- **原版题库**：速写版（quick，52 题，7 章；至少答 24 题 + 称呼必答）；深描版（deep，204 题，7 章；至少答 60 题 + 称呼必答）。题型：单选 / 多选（`max_select`）/ 1–5 量表 / 文本（`name` 必答、`extraNote` 选填），选项与原版一致。
- **微信内打开**：公众号网页授权 `snsapi_userinfo`，用户点一次「允许」读取昵称/头像；未配置或用户拒绝时，保留手动填昵称兜底。
- **开头选填提交人**：问卷顶部「提交人（选填）」可填微信名或真实姓名；微信昵称（若授权）另行记录。后台列表/详情/回放/收件箱优先显示自填姓名 + 微信昵称。
- **本地草稿**：答案实时写入浏览器 `localStorage`（按身份 id + 版本隔离）；刷新或误关浏览器再打开同一链接可恢复；也可清空草稿。
- **两步确认**：答完 →「检查答卷」（可点章节/「去修改」回改）→「提交答卷」→「再确认一遍」（显示提交人、版本、已答/要求、submitId）→「确认上传」→ 填写端只看到「已完成 / 感谢你的回答」。
- **submitId 幂等 + 允许重复提交**：每次填写有唯一 UUID `submitId`；同一 `submitId` 重发/旧包直接忽略（不校验、不覆盖）；同一个人可再次提交，保存为第 1/2/3…次，旧记录都保留。
- **回答落盘**：`data/survey.db`（SQLite）+ `data/responses.jsonl`（每次成功提交追加一行）。
- **后台 `/admin`**：列表（提交人/微信昵称/第几次）、逐题明细、**下载中心**（全部答卷 JSON、全部数据 ZIP、题库 JSON、CSV）、可读版 Markdown、SOULPRINT 原版格式答卷 JSON、删除单份。
- **本地回放页** `/admin/replay/<submitId>`：只读，按章节顺序自动高亮并勾选答案，可暂停/跳过，结束提供带入原版按钮。
- **桌面收件箱** `inbox.py`（Tkinter）：显示谁提交的、第几次、逐题中文可读答案，一键带入原版；每 5 秒自动刷新。
- **带入原版人格拓印机**：`tools/patch_soulprint.py` 给上游 `public/app.js` 增加 `#soulprint-import=` 导入支持（`hashchange` 也支持；无 hash 不影响原版），导入后直接进入「最后检查」页可修改、选风格、生成。
- **后台 AI 生成（可选）**：
  - **六段人格稿（Codex 模板）**：内置 `templates/通用-六段生成模板-校订稿.txt`（由 Codex 提供），无需本机提示词；兼容 52/204 题与不完整资料，输出六节第一人称人格稿；
  - **原版三风格**（写实复刻 / 柔光滤镜 / 戏剧放大）：使用你在本机 `data/prompts.json`（或 `PROMPTS_FILE`）提供的提示词，不随公共仓库分发；
  - 调用 OpenAI 兼容 `/chat/completions`，自动兼容不支持 `temperature/max_tokens` 的模型。
- **Webhook（可选）**：新提交时 POST 带 submitId/attempt/submitterName/答案/原版答卷导出的 JSON。
- **临时公网隧道**：Cloudflare Quick Tunnel / Tunnelmole / serveo SSH 脚本；通过 `PUBLIC_URL_FILE` 自动让后台链接、二维码、微信 `redirect_uri` 跟随最新地址。**详细说明见 [docs/临时公网链接.md](docs/临时公网链接.md)**。

---

## 五、整体结构

```
填写人（微信 / 浏览器）
   │  https://<当前公网地址>/s/sketch 或 /s/deep
   ▼
公网隧道客户端（cloudflared / npx tunnelmole / ssh serveo）
   │  http://127.0.0.1:8788
   ▼
server.py（本仓库）──────► data/survey.db
   │                    └─► data/responses.jsonl
   ├─ /admin 后台（查看、下载、回放、AI 生成）
   ├─ /admin/replay/<submitId> 本地回放
   └─ base_url() 读 PUBLIC_URL_FILE / BASE_URL → 二维码 / 链接 / OAuth 回调

另外（可选）：
原版 面具镜 / persona-mirror（God-ATian/persona-mirror，127.0.0.1:8787）
   ▲  └─ 通过 tools/patch_soulprint.py 增加 #soulprint-import= 导入
   └──── 后台/回放/收件箱 中的「在人格拓印机中打开（带入答卷）」
```

- 前台填写端、后台、回放、收件箱都是同一个本机 `server.py` 服务；不依赖任何第三方表单服务。
- 所有数据只在你的电脑上；公网隧道只是转发流量。
- 微信 OAuth 需要固定域名；临时隧道时可用手动昵称模式。

---

## 六、快速开始（本机 5 分钟）

### 准备

- **Python 3.9+**；桌面收件箱需要 tkinter（python.org Windows 官方安装包默认带）。
- 无需 `pip install`（二维码库 segno 已随仓库附带在 `vendor/segno/`）。
- 隧道脚本可选需要 Node.js（Tunnelmole）、cloudflared（Cloudflare）、OpenSSH（serveo）。

### 启动

```powershell
# 方式一：直接运行
cd soulprint-wechat-survey
python server.py
# 方式二：双击 start.bat（Windows）

# 首次需要 .env 的话：
copy .env.example .env
```

控制台会打印：

```
首页      http://127.0.0.1:8788/
速写版    http://127.0.0.1:8788/s/sketch
深描版    http://127.0.0.1:8788/s/deep
后台      http://127.0.0.1:8788/admin
后台密码  （首次启动自动生成，保存在 data/admin_password.txt；不会打印到控制台）
```

### 本机预览

- 打开 `http://127.0.0.1:8788/s/sketch` → 若没有配置公众号，会先看到「先认识一下你」：输入一个昵称（可留空）→ 继续 → 问卷。
- 填完提交；打开 `http://127.0.0.1:8788/admin`，用 `data/admin_password.txt` 里的密码登录查看。
- 想在本机预览“微信授权”按钮外观：在 `.env` 设 `WECHAT_MOCK=1` 重启（`WECHAT_MOCK=1` 会显示“开发预览：模拟微信授权”按钮），**正式快照请改回 `0`**。
- 后台首页就是“收件箱”：有新提交刷新即可看到（桌面收件箱 `打开收件箱.bat` 也会每 5 秒自动刷新）。

### 常用后台操作入口

- 查看回答：列表 →「查看回答」
- 本地回放：列表/详情 →「本地回放」
- 下载 JSON/CSV/ZIP：后台顶部「下载中心」（见第十节）
- 带入原版人格拓印机：详情页/回放结束页/收件箱 →「在人格拓印机中打开（带入答卷）」
- 可选 AI 生成：详情页下方（先配置 `.env` 的 `OPENAI_*`）

---

## 七、两条链接与答题流程

| 版本 | 链接 | 题数 | 最低提交要求 | 说明 |
|---|---|---|---|---|
| 速写版（原版 quick） | `…/s/sketch` | **52**（7 章） | 称呼必答 + 至少 **24** 题 | 约 6–8 分钟；核心选择题 |
| 深描版（原版 deep） | `…/s/deep` | **204**（7 章） | 称呼必答 + 至少 **60** 题 | 约 18–30 分钟；生活/情境/关系/边界等 |

完整操作详见 **[docs/使用说明-填写到回放.md](docs/使用说明-填写到回放.md)**。要点：

1. 填写人第一次打开：微信授权（已配置且微信内）或手动填昵称 → 进入问卷。
2. 顶部「提交人（选填）」填微信名/真实姓名（不影响提交）。
3. 按章节作答；底部进度「已完成 n / 总数」；草稿自动存在浏览器 `localStorage`。
4. 最后一章 →「检查答卷」→ 可改 →「提交答卷」→「再确认一遍」→「确认上传」。
5. 成功只显示「已完成 / 感谢你的回答」。再次打开可重新提交（第 N+1 次，不覆盖旧记录）。
6. 发起人在 `/admin`、`inbox.py`、`data/responses.jsonl` 里都能看到答案与提交人信息。

---

## 八、临时公网链接怎么解决（重点）

### 8.1 为什么需要它

`server.py` 默认只监听 `127.0.0.1:8788`，只有本机能访问。没有自己的域名时，用一个**隧道客户端**把公网 HTTPS 请求转发到本机 8788：

```
https://xxxx.trycloudflare.com/s/sketch  ──►  cloudflared  ──►  http://127.0.0.1:8788/s/sketch
https://xxxx.tunnelmole.net/s/deep        ──►  npx tunnelmole ──►  http://127.0.0.1:8788/s/deep
https://xxxx.serveousercontent.com/admin  ──►  ssh serveo.net ──►  http://127.0.0.1:8788/admin
```

**公网链接打开的就是这个仓库的 `server.py`**（网页、后台、回放都是），不是别的网站/后台。

### 8.2 地址怎么自动变成二维码/链接/OAuth 回调

- 隧道脚本拿到公网地址后会写入 `data/public_url.txt`。
- `.env` 设置 `PUBLIC_URL_FILE=data/public_url.txt` 时，`server.py` 的 `base_url()` 优先读这个文件（文件不存在则回退 `BASE_URL`）。
- 后台二维码/复制链接、详情页的「在人格拓印机中打开」用的回调、微信 OAuth `redirect_uri` 都由此生成。**隧道地址一变，刷新后台即可看到新链接/二维码**，无需改 `.env`。
- 停止隧道脚本时该文件会被删除，地址回退到 `BASE_URL`。

### 8.3 三种方案（本机实测结果）

| 方案 | 启动方式 | 地址 | 实测情况 | 建议 |
|---|---|---|---|---|
| **Cloudflare Quick Tunnel** | 双击 `start-tunnel.bat`（或 `python start-tunnel.py`）；需 cloudflared | `https://xxxx.trycloudflare.com` | 本机网络多次请求都被 Cloudflare 返回 **429**（匿名 Quick Tunnel 限流），换时段再试 | 网络/时段允许时首选；遇到 429 改用 Tunnelmole |
| **Tunnelmole（备用首选）** | 双击 `启动备用隧道.bat`（或 `python start-tunnelmole.py`）；需 Node.js/npx | `https://xxxx.tunnelmole.net` | 实测可用；首次要下载 npm 组件；免费地址每次启动都变 | **Cloudflare 429 时用这个** |
| **serveo SSH** | `python start-ssh-tunnel.py`；需 `ssh.exe` | `https://xxxx.serveousercontent.com` | 能建立；免费会话时间长了可能掉线 | 再备选 |
| localhost.run（不推荐） | 原脚本已改 | `https://xxxx.app.lhr.life` | 免费域名几分钟就显示 `This tunnel isn't connected` | 不建议 |

> 别直接双击 `cloudflared.exe` 或 ssh：它们没有输入界面；用脚本。所有隧道窗口都**保持打开**，关掉/电脑睡眠后链接立刻失效。

### 8.4 详细步骤、安装、故障排查

→ **[docs/临时公网链接.md](docs/临时公网链接.md)** 里写了：

- cloudflared 的安装（winget / 下载 exe 放到 `tools\`）与 429 处理；
- Tunnelmole 的 Node/npx 要求与启动；
- 每步会看到什么输出、地址在哪里、如何 Ctrl+C 停止；
- 为什么后台二维码还是旧地址（`PUBLIC_URL_FILE` 没生效）怎么修；
- `This tunnel isn't connected`、`429`、`redirect_uri 10003` 等故障对照表；
- 没有公网时的局域网调试方式；
- 临时隧道为什么不能稳定用于微信公众号网页授权；
- 安全提醒（拿到链接的人都能填；后台要密码；收集后关闭隧道）。

**关于自动读取微信昵称/头像**：需要固定 HTTPS 域名配置到公众号「网页授权域名」。临时 tunnel 域名不满足；没域名时问卷仍可正常用，填写人手动填昵称/姓名即可。固定域名方案见下节。

### 8.5 网站链接从哪来？用到的开源项目与前台/后台区分

**GitHub 仓库地址不是问卷网站地址**：问卷网页和 `/admin` 后台都运行在本机 `server.py`，网址有三种来源：

1. **本机默认** `http://127.0.0.1:8788`（只有本机能访问，不用买域名）；
2. **临时公网地址**：`cloudflared`（Cloudflare Quick Tunnel）分配的 `https://xxxx.trycloudflare.com`、Tunnelmole 分配的 `https://xxxx.tunnelmole.net`、或 serveo.net 分配的 `https://xxxx.serveousercontent.com`；**随机子域名由这些服务商临时分配，本项目不拥有这些域名**；
3. **固定域名**：你自己购买/管理的域名 + DNS + HTTPS 反向代理到本机 8788；微信公众号网页授权必须用这种固定域名。

**开源/外部项目出处（务必保留来源）**：

| 用途 | 来源 | 说明 |
|---|---|---|
| 问卷前台 + 后台代码 | 本仓库 <https://github.com/gao83661-spec/soulprint-wechat-survey> | MIT；`server.py`、`static/`、`inbox.py` |
| 原版人格拓印机/题库 | <https://github.com/God-ATian/persona-mirror>（面具镜 / SOULPRINT） | MIT，作者 神-阿提安 / God-ATian；题库来源 |
| 六段人格模板 | `templates/通用-六段生成模板-校订稿.txt` | **由 Codex 提供（校订稿）** |
| Cloudflare Quick Tunnel | <https://github.com/cloudflare/cloudflared> · <https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/> | 临时 `trycloudflare.com` 域名由 Cloudflare 分配 |
| Tunnelmole | 客户端 <https://github.com/robbie-cahill/tunnelmole-client>（MIT）· 服务端 <https://github.com/robbie-cahill/tunnelmole-service>（AGPLv3）· <https://tunnelmole.com/docs/> | 临时 `tunnelmole.net` 域名由 Tunnelmole 分配 |
| serveo SSH | <https://serveo.net>（第三方服务） | 用系统自带 `ssh` 显式连接，不包含其服务端代码 |
| 二维码 | <https://github.com/heuer/segno> | BSD，已随包附带 |

**前台与后台的区别（同一个服务、同一个域名/端口，仅路由和权限不同）**：

- **前台**：`/s/sketch`、`/s/deep`、`/auth/*`、`/api/submit`；给填写人，不显示管理入口，提交后只显示「已完成」。
- **后台**：`/admin`、`/admin/replay/<submitId>`、`/admin/submission/...`、`/admin/export.*`、`/admin/bank.json`、`/admin/generate`；要后台密码，只给自己用，**不要发给填写人**。
- 本机 `inbox.py`、`tools/patch_soulprint.py` 和 `127.0.0.1:8787` 的原版人格拓印机是桌面/本机工具，不是本问卷的网页前台或后台。

完整路由清单、域名来源示意和项目出处见 **[docs/网站链接来源与前后台.md](docs/网站链接来源与前后台.md)**。

---

## 九、正式上线：固定域名 + 微信昵称头像

1. 已有认证的**微信服务号**（或开发用**测试号**）与一个**固定 HTTPS 域名**（认证服务号通常要求已备案；按公众号要求上传验证文件）。
2. 公众号后台：设置与开发 → 公众号设置 → 功能设置 → 网页授权域名；下载 `MP_verify_xxxxxxxx.txt` 放进 `verify/`；确认 `https://你的域名/MP_verify_xxxxxxxx.txt` 可访问后保存。
3. `.env` 填 `BASE_URL=https://你的域名`、`WECHAT_APPID`、`WECHAT_SECRET`（并**不要**设置 `PUBLIC_URL_FILE`）。
4. 反向代理到 `127.0.0.1:8788`（Caddy / Nginx 示例见文档）。
5. 微信打开 `https://你的域名/s/sketch` → 微信授权页点「允许」→ 自动回问卷并显示昵称头像。

详细图文步骤与报错处理：**[docs/微信公众号授权配置.md](docs/微信公众号授权配置.md)**

---

## 十、后台、下载中心、收件箱

### 10.1 后台 `/admin`

登录（密码：`.env` 的 `ADMIN_PASSWORD`；没设则首次生成到 `data/admin_password.txt`）后：

- **分享链接与二维码**
  - 显示速写版/深描版当前公网链接 + 二维码（PNG/SVG 下载 + 复制链接）
- **下载中心（JSON / CSV / 全部打包）**（v1.1.0 新增，页面上方）
  - `下载全部答卷 JSON（export.json）`：所有提交 + 题目元数据（submitId、attempt、submitterName、答案、原版导出）
  - `下载全部数据 ZIP（export.zip）`：`export.json`、`responses.jsonl`、`soulprint_bank.json`、速写/深描 CSV、`answers/<submitId>.json`、`readable/<submitId>.md`
- `下载问卷题库 JSON（soulprint_bank.json）`：52/204 题题库（**不含提示词**；六段模板见 `templates/`，原版三风格提示词需在本机 `data/prompts.json` 提供）
  - `速写版 CSV`、`深描版 CSV`
  - 提示：如果点了没反应，请在**电脑浏览器（Edge/Chrome）**打开后台；不要在微信内置浏览器里点附件下载。
- **收到的回答**
  - 列：提交时间、版本、**第几次**、**提交人**（自填姓名为主，下方小字微信昵称）、来源、操作
  - 行操作：查看回答、本地回放、删除（删除后该份从 SQLite + JSONL 移除）；已生成人格显示「已生成人格」
- **回答详情**
  - 顶部：头像+名字、第 N 次、时间、来源、微信昵称、openid、submitId、答卷称呼、已答/总数/最低要求
  - 按钮：`▶ 本地回放（自动勾选）`、`在人格拓印机中打开（带入答卷）`、`下载 SOULPRINT 答卷 JSON`、`下载可读版 Markdown`、生成人格后下载 JSON/TXT
  - 下方逐题题目 + 所选内容（未答显示 `（未选）`）
- **AI 生成六段人格稿 / 原版三风格提示词**（可选，配置后出现）：六段模板（Codex 提供）开箱可用；原版三风格需本机 `data/prompts.json`。见第十二节

### 10.2 下载的几种 JSON 区别

| 下载 | 内容 | 用途 |
|---|---|---|
| `export.json` | 全部提交 + 每个版本题目元数据（id/题干/类型） | 自己写脚本处理、备份 |
| `soulprint_bank.json`（题库） | 题库（52/204 题）+ 模式信息（**不含提示词文本**） | 题目/选项/模式；原版来源快照；**不是答案/不含提示词** |
| `answers/<submitId>.json`（单份「SOULPRINT 答卷 JSON」） | `{tool:"soulprint", version:2, mode:"quick|deep", exportedAt, answers}` | 直接交给原版/你自己的 API；与原版“导出答卷 JSON”结构一致 |
| `responses.jsonl` | 每次成功提交一行完整记录 | 追加日志、收件箱 `inbox.py` 读取 |
| `readable/<submitId>.md` | 提交人、次数、submitId、逐题题干+所选答案（量表/多选转为可读文字）、已生成的人格提示词（如有） | 人直接看、存档 |
| CSV | 每份提交一行、每题一列（Excel 友好，UTF-8 BOM） | 表格分析 |

### 10.3 桌面收件箱 `inbox.py`

- 双击 `打开收件箱.bat`（或 `python inbox.py`）。
- 左边列表：时间 / 提交人（自填）/ 微信昵称 / 版本 / 第几次 / 已答。
- 右边：提交人、微信昵称、次数、时间、submitId、逐题中文可读答案；自动刷新每 5 秒。
- 按钮：`带入人格拓印机（推荐）`、`复制提交编号`、`打开后台页面`。
- 它读 `data/responses.jsonl` 与 `soulprint_bank.json`，不发网络请求；即使 `server.py` 没在运行也能查看。

---

## 十一、本地回放与带入原版人格拓印机

### 11.1 本地回放页 `/admin/replay/<submitId>`

- 只读展示；按章节顺序逐题高亮并自动勾选该份答案（单选/多选/量表/文本都支持），进度条「已回放 n / 总题数」。
- 可暂停/继续、可「跳过动画，直接看结果」。
- 结束面板：`在人格拓印机中打开（带入答卷）`、`下载 SOULPRINT 答卷 JSON`、`回答详情 / 可读版`、`返回收件箱`、`重新播放`。
- 不修改任何数据。回放用于确认“对方到底选了什么”，修改答案请走原版或重新提交。

### 11.2 原版人格拓印机（面具镜）导入

上游项目：**面具镜 / SOULPRINT·人格拓印机** — <https://github.com/God-ATian/persona-mirror>（MIT）。
按上游说明运行它（默认 `http://127.0.0.1:8787`）；如端口不同改 `.env` 的 `SOULPRINT_URL`。

打补丁（只需一次；上游更新覆盖 `app.js` 后要重打）：

```bash
python tools/patch_soulprint.py --dir "<人格拓印机目录>"
# 或 set SOULPRINT_APP_DIR=... 然后 python tools/patch_soulprint.py
```

- 修的是 `public/app.js`；修改前自动备份 `public/app.js.pre-wechat-survey.bak`；
- 没有 hash 时完全不影响原版；带 `#soulprint-import=<base64url>` 时校验并导入 `localStorage['soulprint.survey.v1']`，清 hash，直接 `state.screen="review"`（还会响应 `hashchange`）；
- 刷新人格拓印机页面即可生效（无需重启原版 `server.mjs`）；
- 还原：`python tools/patch_soulprint.py --dir "..." --revert`；
- 原版为 MIT（Copyright (c) 2026 God-ATian）。

使用：后台详情页 / 回放结束 / 桌面收件箱 →「在人格拓印机中打开（带入答卷）」→ 原版跳到「最后检查」页，答案已带入 → 可「← 再改改回答」修改 → 选写实复刻/柔光滤镜/戏剧放大 → 填 API Key（原版只放 sessionStorage）→ 生成人格提示词。

> 这个链接只对「运行原版的那台电脑（127.0.0.1:8787）」有效。若你在别的设备打开后台，链接会指向那台设备自己的 127.0.0.1:8787，不适用。

---

## 十二、AI 生成与 Webhook（可选）

### 12.1 后台生成六段人格稿（Codex 模板，开箱可用）

模板文件：`templates/通用-六段生成模板-校订稿.txt`，**由 Codex 提供（校订稿）**。适合 52 题、204 题及不完整资料，输出中文第一人称人格稿（六节：我是谁 / 我的性格 / 我和别人怎么相处 / 我怎么说话 / 我的表情和分寸 / 我最在意的事，目标约 2500–2800 汉字）。

`.env` 只需要配置模型接口：

```ini
OPENAI_API_KEY=...
OPENAI_BASE_URL=https://你的网关/v1
OPENAI_MODEL=你的模型ID
# 可选
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=6144
```

后台详情页会出现「**AI 生成六段人格稿（Codex 模板）**」区域，点「用六段模板生成人格稿（Codex）」：

- 只发送当前这份答卷（`<survey>` 形式），不发送其他填写人的回答；
- 不需要 `data/prompts.json`；没有提示词文件也能用；
- 生成结果写入 `personas` 表（`portrait = six_section`），显示为「六段人格稿正文（可直接作为系统提示词）」，可下载人格 JSON/TXT；同一答卷只保留最近一次生成结果；
- 如果模型没有按六个小标题输出，详情页会提示「可能没有严格按六段模板组织，请通读后使用」；
- 生成通常需要 15–120 秒。自动兼容不支持 `temperature/max_tokens` 的接口（自动去掉重试一次）。

也可以手动复制这个模板到任意兼容的聊天模型，把答卷附在模板末尾的「【待处理的资料】」处。

### 12.2 后台生成原版三风格人格提示词（需本机提示词）

`.env` 配置：

```ini
PROMPTS_FILE=data/prompts.json
OPENAI_API_KEY=...
OPENAI_BASE_URL=https://你的网关/v1
OPENAI_MODEL=你的模型ID
# 可选
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=6144
```

行为：系统提示词与三种风格指令来自本机 `PROMPTS_FILE` 文件（默认 `data/prompts.json`，文件格式：`{"meta_system_prompt": "...", "portrait_instructions": {"faithful": "...", "soft": "...", "drama": "..."}}`，**不随公共仓库/发行包分发**）；使用你的系统提示词 + 原版摘要格式（`## 章节` / `### 题目` / 缩进答案）+ 风格指令（写实复刻 / 柔光滤镜 / 戏剧放大）→ `POST <OPENAI_BASE_URL>/chat/completions`；若接口报不支持 temperature/max_tokens 的参数错误，自动去掉重试一次；按原版 `parseModelOutput` 思路解析 `name/tagline/keywords/system_prompt/compact_prompt/voice_samples`；结果存 `personas` 表，可下载 JSON/TXT。每次只发送当前这一份提交，通常 15–120 秒。没有提供提示词时，原版三风格不可用，但六段模板、问卷、下载、回放与带入原版照常使用。

### 12.3 Webhook

`.env` 填 `RESULT_WEBHOOK_URL=...`。每份**新**提交会 POST JSON（后台线程，失败仅日志）：`event=survey.submission`、`id`/`submitId`、`version`、`source_mode`、`attempt`、`submitterName`、`submitted_at`、`respondent`、`answers`、`soulprint_answer_export`。同一 submitId 重发不会重复触发。

---

## 十三、数据格式、submitId 与重复提交

- 每份提交：`submitId`（UUID）、`version`（sketch/deep）、`sourceMode`（quick/deep）、`attempt`（第几次）、`submitterName`（可空）、`respondent`（微信昵称/头像/openid/来源）、`answered`、`answers`、`soulprintAnswerExport`。
- `answers` 的 key 为原版题目 id，值为原版类型：量表是 1–5 数字、多选是数组、文本是字符串。
- 同一 `submitId` 重复到达 → 直接返回 `{"ok":true,"duplicate":true}`，**不校验、不落盘、不覆盖**。
- 同一身份（同一微信 openid 或同一浏览器 cookie）重复提交 → 新的 submitId + `attempt` 递增（旧记录保留）；前端会提示第 N+1 次。
- 网络失败重试会沿用当前 submitId；成功之后草稿清空，下次打开生成新 submitId。
- 管理员删除某份 → SQLite、personas、`responses.jsonl` 同步移除。
- 完整字段、接口校验规则、CSV/JSON 格式见 **[docs/数据格式.md](docs/数据格式.md)**。

---

## 十四、配置项（.env）

复制 `.env.example` 为 `.env`。常用项：

| 变量 | 默认 | 说明 |
|---|---|---|
| `BASE_URL` | `http://127.0.0.1:8788` | 固定对外地址；本地预览可写本地地址。没有 `PUBLIC_URL_FILE` 时使用它。 |
| `PUBLIC_URL_FILE` | 空 | 例如 `data/public_url.txt`；文件存在时优先用文件第一行的公网地址（隧道脚本会写）。固定域名/正式上线请留空。 |
| `HOST` / `PORT` | `127.0.0.1` / `8788` | 监听地址与端口。 |
| `ADMIN_PASSWORD` | 空 | 后台密码；留空则首次生成到 `data/admin_password.txt`。 |
| `SECRET_KEY` | 空 | cookie/state 签名密钥；留空自动生成 `data/secret.key`。 |
| `WECHAT_APPID` / `WECHAT_SECRET` | 空 | 公众号网页授权；都填才启用。 |
| `WECHAT_SCOPE` | `snsapi_userinfo` | 读取昵称头像需要用户点允许。 |
| `ALLOW_MANUAL` | `1` | 允许手动填昵称继续；`0` 强制微信授权。 |
| `WECHAT_MOCK` | `0` | 本地预览模拟微信授权；正式保持 0。 |
| `SOULPRINT_URL` | `http://127.0.0.1:8787` | 本机原版人格拓印机地址（带入答卷按钮用）。 |
| `PROMPTS_FILE` | `data/prompts.json` | 仅用于原版三风格的本机私有提示词文件；六段人格稿使用内置 Codex 模板，不需要它。格式见第十二节。**不要提交到 Git**。 |
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` | 空 | 可选，后台 AI 生成；BASE_URL 到 `/v1` 级别。 |
| `OPENAI_TEMPERATURE` / `OPENAI_MAX_TOKENS` | `0.7` / `6144` | 可选生成参数。 |
| `RESULT_WEBHOOK_URL` | 空 | 可选，新提交推送。 |
| `DATA_DIR` | `./data` | 运行时数据目录（SQLite/JSONL/密钥/密码/公网地址）。 |

---

## 十五、常见问题

更多见 **[docs/常见问题.md](docs/常见问题.md)**。常见几条：

- **临时链接打不开**：隧道断了或换地址；重跑 `启动隧道.bat`/`启动备用隧道.bat`，用新地址；后台二维码会自动更新。详见 [临时公网链接](docs/临时公网链接.md)。
- **Cloudflare 429**：匿名 Quick Tunnel 被限流；改用 `启动备用隧道.bat`（Tunnelmole）。
- **后台二维码还是 localhost**：`.env` 加 `PUBLIC_URL_FILE=data/public_url.txt` 并用隧道脚本启动服务；或刷新前确认 `data/public_url.txt` 存在。
- **点下载 JSON 没反应**：用电脑 Edge/Chrome 打开后台（不要在微信内置浏览器点），登录后到后台顶部「下载中心」；旧页面请 `Ctrl+F5` 刷新。
- **微信授权 10003**：域名不一致；临时隧道不能用于认证服务号网页授权。
- **回放页不能改答案**：回放是只读；修改请带入原版或重新提交。
- **原版没变化**：补丁改的是 `public/app.js`，刷新原版页面；更新覆盖后重新跑补丁。
- **AI 生成失败**：检查 `.env` 三项，查看详情页错误。

---

## 十六、测试与已知限制

**已验证（本地，开发时）：**

- 52/204 题页面、7 章、单选/多选/量表/文本；服务端校验（最少题数、必填、选项、上限、量表 1–5）。
- localStorage 草稿刷新恢复、提交人字段、检查→提交→二次确认→确认上传、只显示已完成。
- submitId 重复忽略、同人重复提交第 2 次保留、旧库迁移。
- `responses.jsonl` 追加，CSV/JSON/可读 Markdown、后台下载中心（`export.json`/`export.zip`/`bank.json`）。
- 本地回放（52 题 24 答 / 204 题 60 答自动勾选完成）。
- 补丁后原版导入：quick/deep 都直接进入 review 并 `validateForGeneration` 通过。
- 动态 `PUBLIC_URL_FILE`：修改文件后后台链接、OAuth redirect_uri 跟随，删除后回退 BASE_URL。
- 假 OpenAI 兼容接口跑通六段人格稿（Codex 模板）和本机三风格生成流程；桌面收件箱自检通过。
- 隧道实测：Cloudflare Quick Tunnel 429；localhost.run 很快失效；serveo 可用但可能断；Tunnelmole 可用（当前备用默认）。

**未实测 / 已知限制：**

- 真实微信网页授权需要你的认证服务号/测试号 + 固定 HTTPS 域名（仓库不能自带凭据）。
- 临时隧道无法稳定用于服务号网页授权；地址会变/会断，不适合长期正式收集。
- 不提供预编译 exe；需要 Python 3.9+（桌面收件箱要 tkinter）。
- 发行包不含 cloudflared 二进制，需要时自行安装/放入 `tools/`。
- 上游人格拓印机更新覆盖 `public/app.js` 后需重跑补丁。

---

## 十七、项目结构

```
.
├─ server.py                  HTTP 服务（问卷/授权/后台/下载中心/回放/AI/导出）
├─ soulprint_bank.json        从上游面具镜/persona-mirror 导出的题库（不含提示词）
├─ static/
│  ├─ style.css
│  ├─ survey.js               填写端（localStorage 草稿、提交人、二次确认、submitId）
│  └─ replay.js               本地回放页（只读自动勾选）
├─ inbox.py                   桌面收件箱（Tkinter）
├─ 打开收件箱.bat
├─ start.bat / start.sh       启动问卷服务
├─ start-tunnel.py / .bat     Cloudflare Quick Tunnel
├─ start-tunnelmole.py         Tunnelmole 备用隧道
├─ 启动备用隧道.bat            双击运行 Tunnelmole 备用隧道
├─ start-ssh-tunnel.py         serveo.net SSH 备用
├─ tools/patch_soulprint.py    原版 app.js 导入补丁（可 --revert）
├─ templates/
│  ├─ 通用-六段生成模板-校订稿.txt   Codex 提供的六段人格稿模板（后台直接使用）
│  └─ README.md
├─ docs/
│  ├─ 临时公网链接.md
│  ├─ 网站链接来源与前后台.md
│  ├─ 微信公众号授权配置.md
│  ├─ 使用说明-填写到回放.md
│  ├─ 数据格式.md
│  └─ 常见问题.md
├─ vendor/segno/              二维码库（BSD，已附带）
├─ verify/                    MP_verify_*.txt
├─ data/                      运行时生成（已 .gitignore；可放 prompts.json 本机提示词）
├─ .env.example
├─ CHANGELOG.md / VERSION
├─ LICENSE / THIRD_PARTY_NOTICES.md
└─ requirements.txt
```

---

## 十八、许可与致谢

- 本项目：**MIT**（[LICENSE](LICENSE)），Copyright (c) 2026 Soulprint WeChat Survey contributors。
- 上游 **面具镜 / SOULPRINT·人格拓印机**：<https://github.com/God-ATian/persona-mirror>（v1.4.0，作者 神-阿提安 / God-ATian，MIT）—— 题库与选项的来源；本项目仅导出题目数据快照（**不含上游提示词文本**）并提供可还原的导入补丁，不打包上游程序本体。原版三风格所需提示词请自行在本机提供；六段模板由 Codex 提供。详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- **六段人格生成模板**：`templates/通用-六段生成模板-校订稿.txt` 由 **Codex** 提供（校订稿），随本仓库分发，用于后台「六段人格稿（Codex 模板）」。
- 二维码：segno 1.6.6（BSD，见 `vendor/segno/LICENSE`）。
- 隧道工具：Cloudflare cloudflared、Tunnelmole、serveo.net 等各自遵循其许可/服务条款。

欢迎 Star / Issue / PR。问题反馈请尽量附上：使用的版本、教程章节、报错截图/日志（注意打码 token、openid 等隐私信息）。
