#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人格拓印机 · 本机收件箱（桌面小软件）

- 直接读取 data/responses.jsonl（服务器每次收到新答卷会追加一行）
- 左边列表：时间 / 提交人（自己填的微信名或真实姓名） / 微信昵称 / 版本 / 第几次 / 已答
- 右边：用看得懂的中文逐题显示答案；可一键把答卷带入本机人格拓印机（已打导入补丁）
- 只在本机运行，不联网；导入链接也只指向 127.0.0.1:8787
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.request
import webbrowser
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except Exception as exc:  # pragma: no cover
    print("当前 Python 没有 tkinter，无法打开桌面收件箱。")
    print("可以改用浏览器后台：双击 start.bat 后打开 http://127.0.0.1:8788/admin")
    print(f"详情: {exc}")
    raise SystemExit(1)

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "responses.jsonl"
BANK = json.loads((ROOT / "soulprint_bank.json").read_text(encoding="utf-8"))
SURVEYS = BANK.get("modes", {})
TZ_CN = timezone(timedelta(hours=8))


def load_env() -> dict:
    values = {}
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            values[key.strip()] = value
    return values


ENV = load_env()
SOULPRINT_URL = (os.environ.get("SOULPRINT_URL") or ENV.get("SOULPRINT_URL") or "http://127.0.0.1:8787").rstrip("/")


def survey_questions(version: str) -> list:
    mode = SURVEYS.get(version) or {}
    out = []
    for ch in mode.get("chapters", []):
        for q in ch.get("questions", []):
            out.append((ch, q))
    return out


def question_count(version: str) -> int:
    return len(survey_questions(version))


def has_answer(q: dict, value) -> bool:
    t = q.get("type")
    if t == "scale":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and 1 <= value <= 5
    if t == "multi":
        return isinstance(value, list) and any(isinstance(v, str) and v.strip() for v in value)
    return isinstance(value, str) and bool(value.strip())


def format_answer(q: dict, value) -> str:
    if not has_answer(q, value):
        return ""
    t = q.get("type")
    if t == "scale":
        n = int(value)
        left, right = q.get("left", ""), q.get("right", "")
        return {
            1: f"完全偏向「{left}」（1/5）",
            2: f"偏向「{left}」（2/5）",
            3: "两边差不多 / 看情况（3/5）",
            4: f"偏向「{right}」（4/5）",
            5: f"完全偏向「{right}」（5/5）",
        }.get(n, str(value))
    if t == "multi":
        return "；".join(v.strip() for v in value if isinstance(v, str) and v.strip())
    return str(value).strip()


def fmt_time(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).astimezone(TZ_CN).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return iso or ""


def load_records() -> list:
    if not DATA_FILE.is_file():
        return []
    seen = set()
    records = []
    try:
        with DATA_FILE.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if not isinstance(rec, dict):
                    continue
                sid = str(rec.get("submitId") or rec.get("id") or "")
                if not sid or sid in seen:
                    continue
                seen.add(sid)
                records.append(rec)
    except Exception:
        return []
    records.sort(key=lambda r: str(r.get("submittedAt") or ""), reverse=True)
    return records


def import_url(rec: dict) -> str:
    payload = {"mode": rec.get("sourceMode") or SURVEYS.get(rec.get("version", ""), {}).get("source_mode", "deep"),
               "answers": rec.get("answers") or {}}
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    token = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    return SOULPRINT_URL + "/#soulprint-import=" + token


def server_running(port: int = 8788) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=1.5) as resp:
            return resp.read().decode("utf-8", "replace").strip() == "ok"
    except Exception:
        return False


def readable_text(rec: dict) -> str:
    version = rec.get("version", "")
    label = rec.get("versionLabel") or SURVEYS.get(version, {}).get("label", version)
    answers = rec.get("answers") or {}
    respondent = rec.get("respondent") or {}
    src = {"wechat": "微信授权", "manual": "手动昵称", "mock": "模拟身份"}.get(respondent.get("source"), respondent.get("source") or "-")
    total = question_count(version)
    lines = [
        "【这份答卷是谁交的】",
        f"　提交人自己填写的微信名 / 真实姓名：{rec.get('submitterName') or '（未填写）'}",
        f"　微信昵称：{respondent.get('wechatNickname') or '（无）'}",
        f"　身份来源：{src}",
        f"　问卷版本：{label}（{total} 题）",
        f"　这是第 {rec.get('attempt', 1)} 次提交（旧记录不会覆盖）",
        f"　提交时间：{fmt_time(str(rec.get('submittedAt') or ''))}",
        f"　已答：{rec.get('answered', '?')} / {total}",
        f"　提交编号 submitId：{rec.get('submitId') or rec.get('id') or ''}",
        f"　答卷里的称呼：{answers.get('name') or '（未填）'}",
        "",
    ]
    last_ch = None
    for ch, q in survey_questions(version):
        if ch.get("id") != last_ch:
            last_ch = ch.get("id")
            lines.append("")
            lines.append(f"━━ {ch.get('no', '')} {ch.get('title', '')} ━━")
            if ch.get("subtitle"):
                lines.append(f"　（{ch.get('subtitle')}）")
        lines.append(f"【{q.get('title', '')}】")
        text = format_answer(q, answers.get(q.get("id")))
        lines.append(f"　→ {text}" if text else "　→ （未作答）")
    return "\n".join(lines)


class InboxApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("人格拓印机 · 本机收件箱")
        self.root.geometry("1180x780")
        self.root.minsize(920, 580)
        try:
            self.root.option_add("*Font", ("Microsoft YaHei UI", 10))
        except Exception:
            pass
        self.records = []
        self.shown = {}
        self.selected_id = None
        self.last_mtime = None
        self._build_ui()
        self.refresh(force=True)
        self.root.after(5000, self._auto_refresh)

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=(12, 10, 12, 6))
        top.pack(fill="x")
        title = ttk.Label(top, text="人格拓印机 · 本机收件箱", font=("Microsoft YaHei UI", 15, "bold"))
        title.pack(side="left")
        self.count_label = ttk.Label(top, text="", foreground="#666666")
        self.count_label.pack(side="left", padx=(12, 0))
        ttk.Button(top, text="刷新", command=self.refresh).pack(side="right", padx=(8, 0))
        ttk.Button(top, text="打开后台页面", command=self._open_admin).pack(side="right")

        tip = ttk.Label(
            self.root,
            text="左边选一份提交；右边用中文列出每一题和所选答案。点「带入人格拓印机」会把这份答卷送进本机人格拓印机的「最后检查」页。",
            foreground="#666666",
        )
        tip.pack(fill="x", padx=14, pady=(0, 6))

        paned = ttk.Panedwindow(self.root, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        left = ttk.Frame(paned)
        paned.add(left, weight=2)
        columns = ("time", "submitter", "wechat", "version", "attempt", "answered")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", selectmode="browse")
        headings = {
            "time": ("时间", 128, "center"),
            "submitter": ("提交人（自填）", 120, "w"),
            "wechat": ("微信昵称", 110, "w"),
            "version": ("版本", 70, "center"),
            "attempt": ("次数", 52, "center"),
            "answered": ("已答", 68, "center"),
        }
        for key, (text, width, anchor) in headings.items():
            self.tree.heading(key, text=text)
            self.tree.column(key, width=width, anchor=anchor, stretch=(key in ("submitter", "wechat")))
        ysb = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=ysb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        ysb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        right = ttk.Frame(paned)
        paned.add(right, weight=3)
        self.who_label = ttk.Label(right, text="还没有选择", font=("Microsoft YaHei UI", 12, "bold"))
        self.who_label.pack(anchor="w", padx=(10, 0), pady=(4, 2))
        self.meta_label = ttk.Label(right, text="", foreground="#666666", wraplength=560, justify="left")
        self.meta_label.pack(anchor="w", padx=(10, 0))
        btns = ttk.Frame(right)
        btns.pack(anchor="w", padx=(10, 0), pady=6)
        self.import_btn = ttk.Button(btns, text="带入人格拓印机（推荐）", command=self._open_import)
        self.import_btn.pack(side="left")
        self.copy_btn = ttk.Button(btns, text="复制提交编号", command=self._copy_submit_id)
        self.copy_btn.pack(side="left", padx=(8, 0))
        ttk.Label(btns, text=f"本机人格拓印机：{SOULPRINT_URL}", foreground="#888888").pack(side="left", padx=(12, 0))

        body = ttk.Frame(right)
        body.pack(fill="both", expand=True, padx=(10, 0), pady=(0, 0))
        self.text = tk.Text(body, wrap="word", relief="flat", padx=12, pady=10, background="#fffdf9",
                            foreground="#1f2328", insertbackground="#1f2328")
        tsb = ttk.Scrollbar(body, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=tsb.set, state="disabled")
        self.text.pack(side="left", fill="both", expand=True)
        tsb.pack(side="right", fill="y")
        self.text.tag_configure("title", font=("Microsoft YaHei UI", 11, "bold"), foreground="#9a4420")
        self.text.tag_configure("chapter", font=("Microsoft YaHei UI", 10, "bold"), foreground="#274764",
                                spacing1=8, spacing3=2)
        self.text.tag_configure("muted", foreground="#8a8377")

    def refresh(self, force: bool = False):
        try:
            mtime = DATA_FILE.stat().st_mtime if DATA_FILE.is_file() else 0
        except Exception:
            mtime = 0
        if not force and mtime == self.last_mtime:
            return
        self.last_mtime = mtime
        records = load_records()
        self.records = records
        self.count_label.config(text=f"共 {len(records)} 份提交")
        selected = self.selected_id
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.shown = {}
        for rec in records:
            sid = str(rec.get("submitId") or rec.get("id"))
            resp = rec.get("respondent") or {}
            total = question_count(rec.get("version", ""))
            values = (
                fmt_time(str(rec.get("submittedAt") or "")),
                rec.get("submitterName") or "（未填）",
                resp.get("wechatNickname") or "-",
                rec.get("versionLabel") or SURVEYS.get(rec.get("version", ""), {}).get("label", rec.get("version", "")),
                f"第 {rec.get('attempt', 1)} 次",
                f"{rec.get('answered', '?')} / {total}",
            )
            iid = self.tree.insert("", "end", values=values)
            self.shown[iid] = rec
        if not records:
            self.who_label.config(text="还没有人提交")
            self.meta_label.config(text="把问卷链接发给朋友即可；收到后会出现在左边。")
            self._set_text("还没有收到答卷。\n")
            return
        target = None
        if selected:
            for iid, rec in self.shown.items():
                if str(rec.get("submitId") or rec.get("id")) == selected:
                    target = iid
                    break
        if target is None:
            target = self.tree.get_children()[0]
        self.tree.selection_set(target)
        self.tree.focus(target)
        self._show_record(self.shown[target])

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        rec = self.shown.get(sel[0])
        if rec:
            self._show_record(rec)

    def _show_record(self, rec: dict):
        self.selected_id = str(rec.get("submitId") or rec.get("id"))
        resp = rec.get("respondent") or {}
        self.who_label.config(text=f"提交人：{rec.get('submitterName') or '（未填写姓名）'}")
        self.meta_label.config(
            text=(
                f"微信昵称：{resp.get('wechatNickname') or '（无）'} ｜ "
                f"{rec.get('versionLabel') or rec.get('version')} ｜ 第 {rec.get('attempt', 1)} 次提交 ｜ "
                f"已答 {rec.get('answered', '?')} / {question_count(rec.get('version', ''))} ｜ "
                f"提交编号：{rec.get('submitId') or rec.get('id')}"
            )
        )
        self._set_text(readable_text(rec))

    def _set_text(self, content: str):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for line in content.splitlines():
            tag = ()
            if line.startswith("【这份答卷是谁交的】"):
                tag = ("title",)
            elif line.startswith("━━"):
                tag = ("chapter",)
            elif line.startswith("　（"):
                tag = ("muted",)
            self.text.insert("end", line + "\n", tag)
        self.text.configure(state="disabled")
        self.text.yview_moveto(0)

    def _current(self):
        if not self.selected_id:
            return None
        for rec in self.records:
            if str(rec.get("submitId") or rec.get("id")) == self.selected_id:
                return rec
        return None

    def _open_import(self):
        rec = self._current()
        if not rec:
            return
        url = import_url(rec)
        # 不把超长 URL 直接塞进提示框；直接交给浏览器
        webbrowser.open(url)

    def _copy_submit_id(self):
        rec = self._current()
        if not rec:
            return
        sid = str(rec.get("submitId") or rec.get("id") or "")
        self.root.clipboard_clear()
        self.root.clipboard_append(sid)
        messagebox.showinfo("已复制", "提交编号已复制到剪贴板：\n" + sid)

    def _open_admin(self):
        port = int(ENV.get("PORT") or os.environ.get("PORT") or 8788)
        if not server_running(port):
            messagebox.showinfo(
                "服务还没启动",
                "需要先启动问卷服务：双击 start.bat（或 启动隧道.bat），\n"
                f"然后再打开 http://127.0.0.1:{port}/admin。",
            )
            return
        webbrowser.open(f"http://127.0.0.1:{port}/admin")

    def _auto_refresh(self):
        try:
            self.refresh()
        except Exception:
            pass
        self.root.after(5000, self._auto_refresh)

    def run(self, self_test: bool = False):
        if self_test:
            self.root.update()
            self.root.after(400, self.root.destroy)
        self.root.mainloop()


if __name__ == "__main__":
    InboxApp().run(self_test="--self-test" in sys.argv)
