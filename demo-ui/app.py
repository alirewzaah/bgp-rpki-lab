#!/usr/bin/env python3
"""Simple classroom dashboard for the BGP hijack + RPKI demo."""
from __future__ import annotations

import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"

CONTAINERS = {
    "client": "clab-bgp-rpki-client",
    "validator": "clab-bgp-rpki-validator",
    "transit": "clab-bgp-rpki-transit",
    "hijacker": "clab-bgp-rpki-hijacker",
    "origin": "clab-bgp-rpki-origin",
    "routinator": "clab-bgp-rpki-routinator",
}


def run(cmd: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout or "") + (("\n" + p.stderr) if p.stderr else "")
        return p.returncode, out.strip()
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def docker_exec(container: str, *args: str, timeout: int = 20) -> tuple[int, str]:
    return run(["docker", "exec", container, *args], timeout=timeout)


def vtysh(container: str, *commands: str) -> str:
    args: list[str] = ["vtysh"]
    for command in commands:
        for part in command.replace("\r", "").split("\n"):
            part = part.strip()
            if part:
                args.extend(["-c", part])
    _code, out = docker_exec(container, *args)
    lines = [
        ln
        for ln in out.splitlines()
        if "vtysh.conf" not in ln and "Can't open configuration" not in ln
    ]
    return "\n".join(lines)


def http_probe() -> dict:
    docker_exec(CONTAINERS["client"], "sh", "-c", "ip route replace default via 192.0.2.1 || true")
    code, body = docker_exec(
        CONTAINERS["client"],
        "curl",
        "-s",
        "--max-time",
        "3",
        "http://203.0.113.10",
    )
    if "You've been hijacked" in body:
        state = "hijacked"
        title = "You've been hijacked"
    elif "Welcome to Origin Server" in body:
        state = "origin"
        title = "Welcome to Origin Server"
    elif code != 0 or not body:
        state = "down"
        title = "No response"
    else:
        state = "unknown"
        title = "Unknown page"
    return {"state": state, "title": title, "body": body[:500]}


def bgp_table() -> str:
    return vtysh(CONTAINERS["validator"], "show bgp ipv4 unicast")


def rpki_table() -> str:
    return vtysh(CONTAINERS["validator"], "show rpki prefix-table")


RPKI_LABEL = {"V": "Valid", "I": "Invalid", "N": "NotFound", "?": "Unknown"}


def parse_prefixes(bgp: str) -> list[dict]:
    rows = []
    for ln in bgp.splitlines():
        m = re.search(
            r"([VIN])?\s*(\*>|>|\*)?\s*(203\.0\.113\.0/(?:24|25))\s+(\S+)\s+.*?\s+(\d+)\s+(\S.*)$",
            ln.strip(),
        )
        if not m:
            continue
        rpki, best_mark, prefix, nexthop, _weight, path = m.groups()
        code = rpki or "?"
        rows.append(
            {
                "rpki": code,
                "rpki_label": RPKI_LABEL.get(code, "Unknown"),
                "best": bool(best_mark and ">" in best_mark),
                "prefix": prefix,
                "nexthop": nexthop,
                "as_path": path.strip().rstrip("i").strip(),
                "origin_as": _origin_as(path),
            }
        )
    if not rows:
        for ln in bgp.splitlines():
            if "203.0.113.0/24" in ln or "203.0.113.0/25" in ln:
                rows.append(
                    {
                        "rpki": "?",
                        "rpki_label": "Unknown",
                        "best": "*" in ln or ">" in ln,
                        "prefix": "203.0.113.0/25" if "/25" in ln else "203.0.113.0/24",
                        "nexthop": "",
                        "as_path": ln.strip(),
                        "origin_as": "",
                    }
                )
    if rows and not any(r.get("best") for r in rows):
        # Longest prefix match fallback when marker missing
        rows.sort(key=lambda r: 25 if "/25" in r["prefix"] else 24, reverse=True)
        rows[0]["best"] = True
    return rows


def _origin_as(path: str) -> str:
    parts = [p for p in re.split(r"\s+", path.strip()) if p.isdigit()]
    return parts[-1] if parts else ""


def infer_phase(probe: dict, prefixes: list[dict]) -> dict:
    has25 = any("/25" in str(p.get("prefix", "")) for p in prefixes)
    invalid25 = any(
        "/25" in str(p.get("prefix", "")) and p.get("rpki") == "I" for p in prefixes
    )
    best = next((p for p in prefixes if p.get("best")), None)
    state = probe.get("state")
    if state == "hijacked":
        phase = "hijack"
        label = "Subprefix Hijack Active"
        detail = "Longest Prefix Match مسیر /25 جعلی را انتخاب کرده است."
        traffic = ["Client", "Validator", "Transit", "Hijacker", "Decoy-web"]
    elif state == "origin" and has25 and invalid25:
        phase = "rov"
        label = "ROV Enforcing"
        detail = "اعلان /25 نامعتبر است و ترافیک به Origin بازگشته است."
        traffic = ["Client", "Validator", "Transit", "Origin", "Origin-web"]
    elif state == "origin":
        phase = "baseline"
        label = "Baseline / Clean Path"
        detail = "فقط مسیر مجاز /24 از AS65010 در RIB دیده می‌شود."
        traffic = ["Client", "Validator", "Transit", "Origin", "Origin-web"]
    else:
        phase = "down"
        label = "Lab Unreachable"
        detail = "پاسخ HTTP از 203.0.113.10 دریافت نشد."
        traffic = []
    return {
        "id": phase,
        "label": label,
        "detail": detail,
        "traffic_path": traffic,
        "best_prefix": best.get("prefix") if best else None,
        "best_as_path": best.get("as_path") if best else None,
        "lpm_winner": "/25" if best and "/25" in str(best.get("prefix", "")) else "/24",
    }


def container_status() -> dict[str, str]:
    _code, out = run(["docker", "ps", "--format", "{{.Names}} {{.Status}}"])
    status = {name: "down" for name in CONTAINERS}
    for ln in out.splitlines():
        for key, cname in CONTAINERS.items():
            if ln.startswith(cname + " "):
                status[key] = "up" if "Up" in ln else ln[len(cname) + 1 :]
    return status


def snapshot() -> dict:
    probe = http_probe()
    bgp = bgp_table()
    prefixes = parse_prefixes(bgp)
    return {
        "http": probe,
        "bgp_text": bgp,
        "prefixes": prefixes,
        "rpki_text": rpki_table(),
        "containers": container_status(),
        "phase": infer_phase(probe, prefixes),
    }


def hijack_on() -> str:
    return vtysh(
        CONTAINERS["hijacker"],
        "configure terminal",
        "router bgp 65020",
        "address-family ipv4 unicast",
        "network 203.0.113.0/25",
        "end",
    )


def hijack_off() -> str:
    return vtysh(
        CONTAINERS["hijacker"],
        "configure terminal",
        "router bgp 65020",
        "address-family ipv4 unicast",
        "no network 203.0.113.0/25",
        "end",
    )


def rov_on() -> str:
    a = vtysh(
        CONTAINERS["validator"],
        "configure terminal",
        "router bgp 65001",
        "address-family ipv4 unicast",
        "neighbor 10.1.3.2 route-map RPKI-IN in",
        "end",
        "clear ip bgp * soft in",
    )
    b = vtysh(CONTAINERS["transit"], "rpki start")
    c = vtysh(
        CONTAINERS["transit"],
        "configure terminal",
        "router bgp 65000",
        "address-family ipv4 unicast",
        "neighbor 10.1.1.1 route-map RPKI-IN in",
        "neighbor 10.1.2.1 route-map RPKI-IN in",
        "neighbor 10.1.3.1 route-map RPKI-IN in",
        "end",
        "clear ip bgp * soft in",
    )
    return a + "\n" + b + "\n" + c


def rov_off() -> str:
    a = vtysh(
        CONTAINERS["validator"],
        "configure terminal",
        "router bgp 65001",
        "address-family ipv4 unicast",
        "no neighbor 10.1.3.2 route-map RPKI-IN in",
        "end",
        "clear ip bgp * soft in",
    )
    b = vtysh(
        CONTAINERS["transit"],
        "configure terminal",
        "router bgp 65000",
        "address-family ipv4 unicast",
        "no neighbor 10.1.1.1 route-map RPKI-IN in",
        "no neighbor 10.1.2.1 route-map RPKI-IN in",
        "no neighbor 10.1.3.1 route-map RPKI-IN in",
        "end",
        "clear ip bgp * soft in",
    )
    return a + "\n" + b


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:  # quieter
        pass

    def _json(self, code: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _html(self) -> None:
        data = INDEX.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._html()
            return
        if path == "/api/status":
            try:
                self._json(200, {"ok": True, **snapshot()})
            except Exception as exc:  # noqa: BLE001
                self._json(500, {"ok": False, "error": str(exc)})
            return
        self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        actions = {
            "/api/hijack/on": hijack_on,
            "/api/hijack/off": hijack_off,
            "/api/rov/on": rov_on,
            "/api/rov/off": rov_off,
        }
        if path not in actions:
            self._json(404, {"ok": False, "error": "not found"})
            return
        try:
            out = actions[path]()
            # give BGP a moment, then return fresh snapshot
            import time

            time.sleep(3)
            self._json(200, {"ok": True, "output": out, **snapshot()})
        except Exception as exc:  # noqa: BLE001
            self._json(500, {"ok": False, "error": str(exc)})


def main() -> None:
    host, port = "0.0.0.0", 8088
    print(f"Demo UI on http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
