# -*- coding: utf-8 -*-
"""本地 CONNECT 代理：绕过 DNS 污染，把 github.com 转发到真实 IP"""
import socket, threading, select, sys

LISTEN = ("127.0.0.1", 8443)
MAP = {
    "github.com":            "20.27.177.113",
    "api.github.com":        "20.27.177.113",
    "codeload.github.com":   "20.27.177.113",
    "objects.githubusercontent.com": "185.199.108.133",
    "raw.githubusercontent.com":     "185.199.108.133",
    "gist.github.com":       "20.27.177.113",
}

def pipe(a, b, tag):
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 60)
            if not r:
                break
            for s in r:
                try:
                    d = s.recv(65536)
                except Exception:
                    return
                if not d:
                    return
                try:
                    (b if s is a else a).sendall(d)
                except Exception:
                    return
    finally:
        for s in (a, b):
            try: s.close()
            except Exception: pass

def handle(c):
    try:
        data = b""
        while b"\r\n\r\n" not in data:
            d = c.recv(4096)
            if not d:
                return
            data += d
        line = data.split(b"\r\n")[0].decode("latin-1")
        if not line.upper().startswith("CONNECT"):
            c.sendall(b"HTTP/1.1 405 Only CONNECT\r\n\r\n")
            return
        hp = line.split()[1]
        host = hp.split(":")[0]
        port = int(hp.split(":")[1]) if ":" in hp else 443
        ip = MAP.get(host, host)
        s = socket.create_connection((ip, port), 20)
        c.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
        pipe(c, s, host)
    except Exception as e:
        try: c.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        except Exception: pass
        try: c.close()
        except Exception: pass

def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(LISTEN)
    srv.listen(64)
    print("proxy on http://127.0.0.1:8443", flush=True)
    while True:
        c, _ = srv.accept()
        threading.Thread(target=handle, args=(c,), daemon=True).start()

main()
