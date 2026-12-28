# Third-party notices / 第三方许可

本项目包含或依赖以下第三方内容：

## 面具镜 / SOULPRINT·人格拓印机（persona-mirror）

- 项目：[God-ATian/persona-mirror](https://github.com/God-ATian/persona-mirror)（**面具镜** / SOULPRINT·人格拓印机），版本 v1.4.0
- 许可：MIT License
- 作者：神-阿提安（God-ATian）；Copyright (c) 2026 God-ATian
- 本项目的使用方式：
- `soulprint_bank.json` 是从上游项目导出的**题库、模式信息**快照（`questions.js` / `engine.js` 的题目数据部分）；**不包含提示词文本**（AI 生成所需的系统提示词/风格指令需使用者在本机自行提供）；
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

## segno

- 版本：1.6.6（`vendor/segno/`）
- 许可：BSD（见 `vendor/segno/LICENSE`）
- 用途：生成后台问卷二维码（PNG / SVG）。
