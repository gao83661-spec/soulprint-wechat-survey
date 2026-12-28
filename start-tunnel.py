#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键启动：问卷服务 + Cloudflare Quick Tunnel。
- 需要本机已安装 cloudflared（winget install --id Cloudflare.cloudflared）
- 启动后把临时公网地址写到 data/public_url.txt；server.py 的 PUBLIC_URL_FILE 会读取它，
  所以后台二维码/链接、微信回调地址会自动跟着变成当前的 https://xxx.trycloudflare.com
- Quick Tunnel 每次启动地址都会变；按 Ctrl+C 停止（地址文件会被删除）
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
URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")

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


def find_cloudflared() -> str | None:
    env_path = os.environ.get("CLOUDFLARED_PATH", "").strip()
    if env_path and Path(env_path).is_file():
        return env_path
    found = shutil.which("cloudflared") or shutil.which("cloudflared.exe")
    if found:
        return found
    candidates = []
    for name in ("cloudflared.exe", "cloudflared-windows-amd64.exe", "cloudflared"):
        candidates.append(ROOT / "tools" / name)
    candidates += [
        Path.home() / "Downloads" / "cloudflared-windows-amd64.exe",
        Path.home() / "Downloads" / "cloudflared.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def main() -> int:
    port = int(os.environ.get("PORT") or 8788)
    public_url_file = ROOT / "data" / "public_url.txt"
    public_url_file.parent.mkdir(parents=True, exist_ok=True)

    cloudflared = find_cloudflared()
    if not cloudflared:
        print("未找到 cloudflared。")
        print("安装方法（任选其一）：")
        print("  1) winget install --id Cloudflare.cloudflared")
        print("  2) 把下载好的 cloudflared-windows-amd64.exe 放到本目录 tools\\ 里（或直接在 Downloads 里）")
        print("装好后重新运行 启动隧道.bat。")
        return 1

    try:
        public_url_file.unlink()
    except FileNotFoundError:
        pass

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
        print(f"检测到问卷服务已在 127.0.0.1:{port} 运行。")
        print("提示：如果是用旧的 start.bat 启动的，请确认 .env 里有 PUBLIC_URL_FILE=data/public_url.txt（或重启本服务）。")

    print("正在启动 Cloudflare Quick Tunnel ...")
    tunnel = subprocess.Popen(
        [cloudflared, "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"],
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
    deadline = time.time() + 45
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
        print("Cloudflare Quick Tunnel 启动失败，未获取到 trycloudflare.com 地址。")
        print("如果上面提示 429（Cloudflare 限流），请改用 启动备用隧道.bat（localhost.run 的 SSH 隧道）。")
        tunnel.terminate()
        if server_proc is not None:
            server_proc.terminate()
        return 1

    public_url_file.write_text(url + "\n", encoding="utf-8")
    print("=" * 64)
    print("临时公网地址（每次启动都会变）:")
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
            if line and ("ERR" in line or "error" in line.lower()):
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
