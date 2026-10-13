#!/usr/bin/env python3
"""Exosoma LAN static file server: HTTPS on 5180 (TLS, LAN-exposed) with an
HTTP->HTTPS redirect on 5177 for anything still using the old URL.

Serves ~/exosoma/dash/frontend (admin/user/test pages). One process, both
sockets; auto-detects the current LAN IP at startup and logs it.
"""
import http.server
import re
import socket
import ssl
import subprocess
import sys
from pathlib import Path

FRONTEND = Path.home() / "exosoma/dash/frontend"
CERT = Path.home() / "exosoma/dash/certs/exosoma-lan.pem"
KEY = Path.home() / "exosoma/dash/certs/exosoma-lan.key"


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return "unknown"
    finally:
        s.close()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(FRONTEND), **kw)

    def log_message(self, format, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))

    def end_headers(self):
        # HSTS is pointless on a self-signed LAN cert; omit it.
        super().end_headers()


class RedirectHandler(http.server.BaseHTTPRequestHandler):
    """HTTP 301 -> same path on https://<LAN-IP>:5180."""

    def do_GET(self):
        self.send_response(301)
        self.send_header("Location", f"https://{self.headers.get('Host', 'atempral.local').split(':')[0]}:5180{self.path}")
        self.end_headers()

    do_HEAD = do_GET

    def log_message(self, format, *args):
        sys.stderr.write("[redirect] %s\n" % (format % args))


def local_addresses() -> list[str]:
    """All IPv4 addresses worth binding: loopback + every non-utun interface.
    macOS scoped routing (VPN utun links) makes wildcard 0.0.0.0 listeners
    unreacheable via the LAN IP from local processes — binding per-address
    sidesteps it and serves remote clients identically."""
    addrs = ["127.0.0.1"]
    try:
        out = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=5).stdout
        current_if = None
        for line in out.splitlines():
            if line and not line[0].isspace():
                current_if = line.split(":")[0]
            m = re.match(r"\s+inet (\d+\.\d+\.\d+\.\d+)", line)
            if m and current_if and not current_if.startswith("utun") \
                    and not current_if.startswith("lo") and not current_if.startswith("awdl") \
                    and not current_if.startswith("llw") and not current_if.startswith("bridge"):
                ip = m.group(1)
                if ip not in addrs:
                    addrs.append(ip)
    except Exception:
        pass
    return addrs


def main() -> int:
    addrs = local_addresses()
    print(f"frontend root : {FRONTEND}")
    print(f"bind addresses: {addrs}")
    print(f"HTTPS cert    : {CERT}")

    servers = []  # (server, label)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(str(CERT), str(KEY))
    for addr in addrs:
        https = http.server.ThreadingHTTPServer((addr, 5180), Handler)
        https.socket = ctx.wrap_socket(https.socket, server_side=True)
        servers.append((https, f"https://{addr}:5180"))
        redirect = http.server.ThreadingHTTPServer((addr, 5177), RedirectHandler)
        servers.append((redirect, f"http://{addr}:5177 -> 301"))
    for label in [s[1] for s in servers]:
        print(f"listening: {label}")

    import threading
    for srv, _ in servers:
        threading.Thread(target=srv.serve_forever, daemon=True).start()

    try:
        threading.Event().wait()  # serve until killed
    except KeyboardInterrupt:
        pass
    finally:
        for srv, _ in servers:
            srv.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())