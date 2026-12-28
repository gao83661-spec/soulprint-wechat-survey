#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
给本机人格拓印机（SOULPRINT）打一个很小的导入补丁：
在 public/app.js 里增加对 #soulprint-import=<base64url JSON> 的支持。

- 只新增逻辑，不改动原有答题、AI 调用、提示词生成代码。
- 只在 URL hash 带有 soulprint-import 时触发；正常使用完全不受影响。
- 修改前自动备份为 public/app.js.pre-wechat-survey.bak；--revert 可还原。
- 原项目是 MIT 许可（Copyright (c) 2026 God-ATian）。

用法：
  python tools/patch_soulprint.py
  python tools/patch_soulprint.py --dir "C:\\path\\to\\persona-mirror-v1.4.0"
  python tools/patch_soulprint.py --revert
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = "SOULPRINT_WECHAT_SURVEY_IMPORT"
BACKUP_NAME = "app.js.pre-wechat-survey.bak"


def find_app_dir(explicit: str | None) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    env_dir = os.environ.get("SOULPRINT_APP_DIR", "").strip()
    if env_dir:
        candidates.append(Path(env_dir))
    candidates += [
        Path.cwd(),
        ROOT.parent / "persona-mirror-v1.4.0",
        ROOT.parent / "persona-mirror-v1.4.0" / "persona-mirror-v1.4.0",
        ROOT / "persona-mirror-v1.4.0",
        ROOT.parent / "persona-mirror",
        ROOT / "persona-mirror",
    ]
    for base in candidates:
        if (base / "public" / "app.js").is_file():
            return base
    for base in (Path.cwd(), ROOT.parent, ROOT, Path.home() / "Downloads", Path.home()):
        try:
            for child in base.iterdir():
                if not child.is_dir():
                    continue
                name = child.name.lower()
                if ("persona-mirror" in name or "soulprint" in name) and (child / "public" / "app.js").is_file():
                    return child
        except Exception:
            pass
    for base in candidates:
        if base.is_dir():
            for app in base.glob("*/public/app.js"):
                return app.parent.parent
    raise SystemExit(
        "找不到人格拓印机目录（需要里面有 public/app.js）。\n"
        "请用 --dir 指定，例如：\n"
        '  python tools/patch_soulprint.py --dir "C:\\path\\to\\persona-mirror-v1.4.0"'
    )


IMPORT_FUNCTION = r"""
  // SOULPRINT_WECHAT_SURVEY_IMPORT_BEGIN
  // 由微信问卷工具注入：仅当 URL #soulprint-import=<base64url> 存在时，把答卷导入本机 localStorage
  // 并直接进入「最后检查」页。正常打开人格拓印机时不会触发。
  let __wechatImportReview = false;
  function importSoulprintAnswersFromHash() {
    try {
      const hash = String(location.hash || "");
      const m = hash.match(/^#soulprint-import=([A-Za-z0-9_-]+)$/);
      if (!m) return;
      let token = m[1].replace(/-/g, "+").replace(/_/g, "/");
      while (token.length % 4) token += "=";
      const bin = atob(token);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const payload = JSON.parse(new TextDecoder("utf-8").decode(bytes));
      if (!payload || !payload.answers || typeof payload.answers !== "object" || Array.isArray(payload.answers)) return;
      const mode = payload.mode === "quick" ? "quick" : "deep";
      const qs = E.getQuestions(mode);
      const answers = {};
      qs.forEach(function (q) {
        const v = payload.answers[q.id];
        if (Object.prototype.hasOwnProperty.call(payload.answers, q.id) && E.hasAnswer(q, v)) answers[q.id] = v;
      });
      if (!Object.keys(answers).length) return;
      const chapters = E.getChapters(mode);
      try {
        localStorage.setItem(LS_SURVEY, JSON.stringify({
          version: 1,
          mode: mode,
          answers: answers,
          chapterIndex: Math.max(0, chapters.length - 1),
          updatedAt: Date.now(),
        }));
      } catch (e) { return; }
      __wechatImportReview = true;
      try { sessionStorage.removeItem(SS_RESULT); } catch (e) { /* ignore */ }
      history.replaceState(null, "", location.pathname + location.search);
    } catch (e) { /* malformed import link: ignore */ }
  }
  window.addEventListener("hashchange", function () {
    if (!/^#soulprint-import=/.test(String(location.hash || ""))) return;
    importSoulprintAnswersFromHash();
    if (__wechatImportReview) {
      __wechatImportReview = false;
      loadStorage();
      state.screen = "review";
      try { render(); } catch (e) { /* ignore */ }
      try { if (typeof scrollTop === "function") scrollTop(); } catch (e) { /* ignore */ }
    }
  });
  // SOULPRINT_WECHAT_SURVEY_IMPORT_END

"""


def apply_patch(app_dir: Path) -> int:
    app_js = app_dir / "public" / "app.js"
    if not app_js.is_file():
        print(f"找不到 {app_js}", file=sys.stderr)
        return 1
    text = app_js.read_text(encoding="utf-8")

    if MARKER in text:
        print(f"已经打过补丁：{app_js}")
        print_instructions(app_dir)
        return 0

    backup = app_js.with_name(BACKUP_NAME)
    if not backup.exists():
        shutil.copy2(app_js, backup)
        print(f"已备份原文件：{backup}")
    else:
        print(f"备份已存在：{backup}")

    edits = []

    anchor_a = "  function loadStorage() {\n"
    if text.count(anchor_a) != 1:
        print("找不到唯一的 loadStorage() 锚点，未修改任何文件。", file=sys.stderr)
        return 1
    edits.append((anchor_a, IMPORT_FUNCTION + anchor_a))

    anchor_b = (
        "      const speaker = localStorage.getItem(LS_VOICE_SPEAKER);\n"
        "      if (speaker) state.voice.speaker = speaker;\n"
        "    } catch (e) { /* ignore */ }\n"
        "  }\n"
    )
    replacement_b = (
        "      const speaker = localStorage.getItem(LS_VOICE_SPEAKER);\n"
        "      if (speaker) state.voice.speaker = speaker;\n"
        "    } catch (e) { /* ignore */ }\n"
        "    if (__wechatImportReview) { __wechatImportReview = false; state.screen = \"review\"; }\n"
        "  }\n"
    )
    if text.count(anchor_b) != 1:
        print("找不到唯一的 loadStorage 结束锚点，未修改任何文件。", file=sys.stderr)
        return 1
    edits.append((anchor_b, replacement_b))

    anchor_c = "  async function boot() {\n    loadStorage();\n"
    replacement_c = "  async function boot() {\n    importSoulprintAnswersFromHash();\n    loadStorage();\n"
    if text.count(anchor_c) != 1:
        print("找不到唯一的 boot() 锚点，未修改任何文件。", file=sys.stderr)
        return 1
    edits.append((anchor_c, replacement_c))

    new_text = text
    for old, new in edits:
        new_text = new_text.replace(old, new, 1)

    app_js.write_text(new_text, encoding="utf-8", newline="\n")

    # 语法校验：node --check
    node = shutil.which("node")
    if node:
        result = subprocess.run([node, "--check", str(app_js)], capture_output=True, text=True)
        if result.returncode != 0:
            shutil.copy2(backup, app_js)
            print("补丁后语法校验失败，已还原原文件：", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            return 1
        print("语法校验通过（node --check）")
    else:
        print("未找到 node，跳过 node --check（原项目运行需要 Node，一般不会出现这种情况）")

    print(f"补丁完成：{app_js}")
    print("刷新/重新打开人格拓印机页面即可生效（无需重启 server.mjs）。")
    print_instructions(app_dir)
    return 0


def print_instructions(app_dir: Path) -> None:
    print("")
    print("现在可以：")
    print("  1) 在微信问卷后台的某份回答里点「在人格拓印机中打开（带入答卷）」；")
    print("  2) 或在本地回放页结束后点同名按钮；")
    print("  3) 人格拓印机会直接把这份答卷带进「最后检查」页，可改答案、选风格、配置 API 后生成。")
    print("")
    print(f"还原方法：python tools/patch_soulprint.py --dir \"{app_dir}\" --revert")


def revert(app_dir: Path) -> int:
    app_js = app_dir / "public" / "app.js"
    backup = app_js.with_name(BACKUP_NAME)
    if not backup.is_file():
        print(f"没有找到备份文件：{backup}", file=sys.stderr)
        return 1
    shutil.copy2(backup, app_js)
    backup.unlink(missing_ok=True)
    print(f"已还原：{app_js}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="给本机人格拓印机（SOULPRINT）添加答卷导入支持")
    parser.add_argument("--dir", dest="app_dir", help="人格拓印机目录（包含 public/app.js）")
    parser.add_argument("--revert", action="store_true", help="还原为打补丁前的 app.js")
    args = parser.parse_args()
    app_dir = find_app_dir(args.app_dir)
    if args.revert:
        return revert(app_dir)
    return apply_patch(app_dir)


if __name__ == "__main__":
    sys.exit(main())
