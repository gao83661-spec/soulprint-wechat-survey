#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
备用隧道：问卷服务 + serveo.net 的 SSH 反向隧道（https://xxx.serveousercontent.com）。

当 Cloudflare Quick Tunnel 返回 429 / 连不上时使用。
- 使用 Windows 自带的 OpenSSH（ssh.exe），无需安装其他软件。
- 地址每次启动都会变；运行期间请保持窗口打开。
- 会把 https 地址写入 data/public_url.txt，server.py 的 PUBLIC_URL_FILE 会自动采用。
"""
from __future__ import annotations

import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL_RE = re.compile(r"https://[a-z0-9.\-]+\.serveousercontent\.com")

for stream in (sys.stdout, sys.stderr):
    try:
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def find_ssh() -> str | None:
    found = shutil.which("ssh") or shutil.which("ssh.exe")
    if found:
        return found
    candidates = []
    windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if windir:
        candidates.append(Path(windir) / "System32" / "OpenSSH" / "ssh.exe")
    for env_name in ("ProgramFiles", "ProgramFiles(x86)"):
        base = os.environ.get(env_name)
        if base:
            candidates.append(Path(base) / "Git" / "usr" / "bin" / "ssh.exe")
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def main() -> int:
    port = int(os.environ.get("PORT") or 8788)
    public_url_file = ROOT / "data" / "public_url.txt"
    public_url_file.parent.mkdir(parents=True, exist_ok=True)

    ssh = find_ssh()
    if not ssh:
        print("未找到 ssh.exe。Windows 10/11 可以在「设置 → 可选功能」里安装 OpenSSH 客户端。")
        print("也可以继续用 Cloudflare Quick Tunnel（启动隧道.bat），或使用自己的域名 + 反向代理。")
        return 1

    env = os.environ.copy()
    env.setdefault("PORT", str(port))
    env.setdefault("PUBLIC_URL_FILE", "data/public_url.txt")

    server_proc = None
    if not port_open(port):
        print(f"正在启动问卷服务 127.0.0.1:{port} ...")
        server_proc = subprocess.Popen([sys.executable, "server.py"], cwd=str(ROOT), env=env)
        for _ in range(100):
            if port_open(port):
                break
            if server_proc.poll() is not None:
                print("问卷服务启动失败，请直接运行 python server.py 查看原因。")
                return 1
            time.sleep(0.15)
        else:
            print("问卷服务启动超时。")
            server_proc.terminate()
            return 1
    else:
        ok = False
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2) as r:
                ok = r.read().decode("utf-8", "replace").strip() == "ok"
        except Exception:
            ok = False
        if not ok:
            print(f"端口 {port} 被其他程序占用，请先关掉它或修改 .env 里的 PORT。")
            return 1
        print(f"检测到问卷服务已在 127.0.0.1:{port} 运行，将继续使用它。")

    print("正在启动备用隧道（serveo.net）...")
    cmd = [
        ssh,
        "-T",
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "UserKnownHostsFile=NUL" if os.name == "nt" else "UserKnownHostsFile=/dev/null",
        "-o", "ServerAliveInterval=30",
        "-o", "ExitOnForwardFailure=yes",
        "-R", f"80:127.0.0.1:{port}",
        "serveo.net",
    ]
    tunnel = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    lines: "queue.Queue[str | None]" = queue.Queue()

    def reader():
        try:
            for line in iter(tunnel.stdout.readline, ""):
                lines.put(line)
        finally:
            lines.put(None)

    threading.Thread(target=reader, daemon=True).start()

    url = None
    deadline = time.time() + 30
    while time.time() < deadline and tunnel.poll() is None:
        try:
            line = lines.get(timeout=0.3)
        except queue.Empty:
            continue
        if line is None:
            break
        m = URL_RE.search(line)
        if m:
            url = m.group(0)
            break

    if not url:
        print("备用隧道启动失败，没有拿到 serveousercontent.com 地址。")
        tunnel.terminate()
        if server_proc is not None:
            server_proc.terminate()
        return 1

    public_url_file.write_text(url + "\n", encoding="utf-8")
    print("=" * 64)
    print("临时公网地址（serveo.net，每次启动都会变；保持窗口打开）:")
    print("  " + url)
    print("速写版（52 题）: " + url + "/s/sketch")
    print("深描版（204 题）: " + url + "/s/deep")
    print("后台（收件箱）: " + url + "/admin")
    print("按 Ctrl+C 停止（停止后地址失效，data/public_url.txt 会被删除）")
    print("=" * 64)
    sys.stdout.flush()

    try:
        while tunnel.poll() is None:
            try:
                line = lines.get(timeout=0.5)
            except queue.Empty:
                continue
            if line and ("error" in line.lower() or "denied" in line.lower() or "failed" in line.lower()):
                sys.stderr.write(line)
    except KeyboardInterrupt:
        print("\n正在停止 ...")
    finally:
        try:
            tunnel.terminate()
            tunnel.wait(timeout=5)
        except Exception:
            try:
                tunnel.kill()
            except Exception:
                pass
        if server_proc is not None:
            try:
                server_proc.terminate()
            except Exception:
                pass
        try:
            public_url_file.unlink()
        except FileNotFoundError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
