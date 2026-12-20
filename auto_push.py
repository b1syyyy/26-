# -*- coding: utf-8 -*-
"""
期末救急 - 自动推送守护进程
监控 *.html 和 assets/ 的变化，稳定 8 秒后自动：
  1. python build_mobile.py  重建手机单文件版
  2. git add -A && commit && push
效果：你在编辑器里保存文件，约 10 秒后线上就是最新的，全程不用点任何东西。

用法：双击「启动自动推送.bat」，或直接 pythonw auto_push.py
停止：双击「停止自动推送.bat」
日志：_auto_push.log
"""

import os
import sys
import time
import json
import subprocess
import traceback

os.chdir(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.getcwd()

POLL = 4          # 每 4 秒扫一次
QUIET = 8         # 连续 8 秒没有新改动才动手（防抖）
RETRY = 120       # 推送失败后等 2 分钟再试
LOG = os.path.join(ROOT, "_auto_push.log")
LOCK = os.path.join(ROOT, "_auto_push.pid")
SKIP = {"mobile.html"}      # 生成物，不算改动


def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    # 有控制台就顺便打印
    try:
        print(line, flush=True)
    except Exception:
        pass


def snapshot():
    """收集需要监控的文件的 mtime"""
    snap = {}
    for name in os.listdir(ROOT):
        if name.lower().endswith((".html", ".htm")) and name not in SKIP:
            p = os.path.join(ROOT, name)
            if os.path.isfile(p):
                snap[name] = os.path.getmtime(p)
    assets = os.path.join(ROOT, "assets")
    if os.path.isdir(assets):
        for dirpath, _dirs, files in os.walk(assets):
            for fn in files:
                p = os.path.join(dirpath, fn)
                try:
                    snap[os.path.relpath(p, ROOT)] = os.path.getmtime(p)
                except OSError:
                    pass
    return snap


def run(cmd, timeout=300):
    """跑一条命令，返回 (ok, 输出尾部)"""
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"     # 绝不在后台等输入
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        r = subprocess.run(
            cmd, cwd=ROOT, env=env, timeout=timeout,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        out = (r.stdout or b"").decode("utf-8", "replace").strip()
        return r.returncode == 0, out
    except subprocess.TimeoutExpired:
        return False, "命令超时: %s" % " ".join(cmd)
    except Exception as e:
        return False, "执行异常: %r" % (e,)


def pull():
    """先跟远端对齐（云端工作流可能刚自动提交过 mobile.html）"""
    ok, out = run(["git", "pull", "--rebase", "--autostash", "origin", "main"], timeout=180)
    if ok:
        log("· 已与远端对齐")
    else:
        log("! 拉取未成功（不影响继续尝试）: " + out[-300:].replace("\n", " "))
    return ok


def deploy():
    """构建 + 提交 + 推送，返回 True 表示成功/无变化"""
    log("── 检测到改动，开始同步 ──")

    # 0) 先同步远端，否则推送会被 reject
    pull()

    # 1) 重建手机版
    ok, out = run([sys.executable, "build_mobile.py"], timeout=180)
    if not ok:
        log("✗ 构建失败: " + out[-600:])
        return False
    tail = [l for l in out.splitlines() if l.strip()][-2:]
    log("✓ 构建完成 " + " | ".join(tail))

    # 2) 有变化吗
    ok, out = run(["git", "add", "-A"])
    if not ok:
        log("✗ git add 失败: " + out[-400:])
        return False
    ok, out = run(["git", "status", "--porcelain"])
    if not out.strip():
        log("· 没有实际变化，跳过")
        return True

    # 3) 提交
    msg = "auto update " + time.strftime("%Y-%m-%d %H:%M:%S")
    ok, out = run(["git", "commit", "-m", msg])
    if not ok:
        log("✗ git commit 失败: " + out[-400:])
        return False
    log("✓ 已提交: " + msg)

    # 4) 推送（被拒就先拉再推一次）
    ok, out = run(["git", "push", "origin", "main"], timeout=180)
    if not ok and ("rejected" in out or "fetch first" in out):
        log("· 远端有新提交，先 rebase 再推")
        pull()
        ok, out = run(["git", "push", "origin", "main"], timeout=180)
    if not ok:
        log("✗ 推送失败（网络/代理？）: " + out[-600:])
        return False
    log("✓ 已推送 → 约 1 分钟后线上生效")

    return True


def alive(pid):
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "PID eq %d" % pid, "/NH"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
        ).stdout.decode("utf-8", "replace")
        return str(pid) in out
    except Exception:
        return False


def main():
    # ── 单实例保护 ──
    if os.path.exists(LOCK):
        try:
            old = int(open(LOCK).read().strip())
            if old != os.getpid() and alive(old):
                log("已有实例在运行 (PID %d)，本实例退出" % old)
                return
        except Exception:
            pass
    with open(LOCK, "w") as f:
        f.write(str(os.getpid()))

    log("=" * 52)
    log("自动推送已启动  PID=%d" % os.getpid())
    log("监控目录: %s" % ROOT)
    log("规则: 改动后静置 %d 秒自动构建并推送" % QUIET)
    log("=" * 52)

    last = snapshot()
    log("当前监控 %d 个文件，等待你保存改动…" % len(last))
    pending = False
    quiet_since = 0.0
    next_try = 0.0

    while True:
        try:
            time.sleep(POLL)
            cur = snapshot()
            if cur != last:
                changed = [k for k in cur if last.get(k) != cur.get(k)]
                added = [k for k in cur if k not in last]
                last = cur
                pending = True
                quiet_since = time.time()
                names = (changed + added)[:5]
                log("检测到 %d 个文件变化: %s%s"
                    % (len(changed) + len(added), ", ".join(names),
                       " …" if len(changed) + len(added) > 5 else ""))
                continue

            if pending and time.time() - quiet_since >= QUIET and time.time() >= next_try:
                ok = deploy()
                pending = False
                if not ok:
                    next_try = time.time() + RETRY
                    log("↻ %d 秒后重试" % RETRY)
        except KeyboardInterrupt:
            log("收到中断，退出")
            break
        except Exception:
            log("✗ 守护循环异常:\n" + traceback.format_exc()[-800:])
            time.sleep(30)
        finally:
            pass

    try:
        os.remove(LOCK)
    except Exception:
        pass


if __name__ == "__main__":
    main()