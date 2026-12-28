# Third-party notices / 第三方许可

本项目包含或依赖以下第三方内容：

## 面具镜 / SOULPRINT·人格拓印机（persona-mirror）

- 项目：[God-ATian/persona-mirror](https://github.com/God-ATian/persona-mirror)（**面具镜** / SOULPRINT·人格拓印机），版本 v1.4.0
- 许可：MIT License
- 作者：神-阿提安（God-ATian）；Copyright (c) 2026 God-ATian
- 本项目的使用方式：
- `soulprint_bank.json` 是从上游项目导出的**题库、模式信息**快照（`questions.js` / `engine.js` 的题目数据部分）；**不包含上游提示词文本**（原版三风格所需提示词需使用者在本机自行提供）；
  - `tools/patch_soulprint.py` 是可选的本地补丁工具，用于给上游项目的前端 `public/app.js` 增加答卷导入支持；上游程序本体不包含在本仓库中。
  - 根据 MIT 许可，上述内容的使用、复制、修改与再分发需保留本版权与许可声明。

上游 MIT 许可原文：

```
MIT License

Copyright (c) 2026 God-ATian

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Codex 六段生成模板

- 文件：`templates/通用-六段生成模板-校订稿.txt`
- 来源：**由 Codex 提供（校订稿）**
- 用途：后台「AI 生成六段人格稿（Codex 模板）」的内置提示词；兼容 52/204 题与不完整资料，输出六节第一人称人格稿。
- 说明：该模板是用户为本项目提供的自定义提示词，不是上游 persona-mirror 的内容。

## segno

- 版本：1.6.6（`vendor/segno/`）
- 许可：BSD（见 `vendor/segno/LICENSE`）
- 用途：生成后台问卷二维码（PNG / SVG）。

## 公网隧道相关外部工具（本项目不打包其源代码）

- **Cloudflare cloudflared**（Quick Tunnel）：<https://github.com/cloudflare/cloudflared>，Apache-2.0；Quick Tunnel 文档 <https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/>。`*.trycloudflare.com` 临时域名由 Cloudflare 的 Quick Tunnel 服务分配。
- **Tunnelmole**：客户端 <https://github.com/robbie-cahill/tunnelmole-client>（MIT）；服务端 <https://github.com/robbie-cahill/tunnelmole-service>（AGPLv3）；文档 <https://tunnelmole.com/docs/>。本项目通过 npm 的 `tunnelmole` 包调用，`*.tunnelmole.net` 由 Tunnelmole 服务分配。
- **serveo.net**：<https://serveo.net>，第三方 SSH 转发服务；本项目仅用系统自带 `ssh` 显式连接，不包含或再分发其服务端代码。
- 以上工具/服务各自遵循其许可和服务条款；本项目不拥有它们分配的临时域名。
