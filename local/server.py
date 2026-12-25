#!/usr/bin/env python3
"""All study hubs at one local address, with exams corrected by your own Claude Code.

    python3 local/server.py          # http://localhost:8640/  (local/start.sh does this in the background)

Serves this front page at / and every hub next to this folder at /<name>-study-hub/. A hub's own exams/server.py does the
exam part (saving answers, queue, `claude -p`), so nothing is duplicated here. Only this computer can reach it, and only the
pages themselves can submit. Standard library only; macOS and Linux.
"""
import argparse, importlib.util, json, os, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

SITE = Path(__file__).resolve().parent.parent
PORT = 8640
OLD = {8642: "ttcs", 8643: "csa", 8644: "algebra", 8645: "calculus", 8646: "python", 8647: "web"}  # one server per hub, before
CONFIG = Path.home() / ".config" / "study-hubs.json"      # {"app": "address of the claude-remote app"}: the update button
EXPORT = """<!doctype html><script>
// hands the progress saved under the old address to the new one, and to nobody else
const all = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); all[k] = localStorage.getItem(k); }
parent.postMessage({ hubProgress: all }, 'http://localhost:8640');
</script>"""


def load_hubs():
    hubs = {}
    for d in sorted(SITE.parent.glob("*-study-hub")):
        f = d / "exams" / "server.py"
        if not f.is_file():
            continue
        try:
            spec = importlib.util.spec_from_file_location("hub_" + d.name.replace("-", "_"), f)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        except Exception as e:  # one broken hub must not take the others down
            print(f"{d.name}: grading is off ({e})", flush=True); continue
        hubs[d.name] = m
    return hubs


HUBS = {}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(SITE), **kw)

    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def reply(self, code, body, kind="application/json; charset=utf-8", extra=()):
        body = body.encode("utf-8") if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)

    def allowed(self):
        """Other websites open in the browser must not be able to read answers or start gradings."""
        host = self.headers.get("Host", "")
        if host not in (f"localhost:{self.server.server_port}", f"127.0.0.1:{self.server.server_port}"):
            return False
        if self.command == "POST":
            return self.headers.get("Origin") in (None, "http://" + host)
        return self.headers.get("Sec-Fetch-Site") != "cross-site" or self.headers.get("Sec-Fetch-Mode") == "navigate"

    def route(self, method):
        if not self.allowed():
            return self.reply(403, {"error": "only from the study hub pages on this computer"})
        path, _, query = self.path.partition("?")
        name, _, rest = path.lstrip("/").partition("/")
        if any(p.startswith(".") for p in unquote(path).split("/")) or (name == "local" and rest not in ("icon.svg", "icon.png")):
            return self.reply(404, {"error": "unknown"})
        if name in HUBS:
            if path == "/" + name:
                return self.reply(301, "", extra=[("Location", f"/{name}/")])
            if method == "GET" and rest == "":
                rest = "index.html"
            # from here on this request behaves exactly like one to the hub's own server
            self.path = "/" + rest + ("?" + query if query else "")
            self.directory = str(HUBS[name].ROOT); self.__class__ = HUBS[name].Handler
            return getattr(self, "do_" + method)()
        if method != "GET":
            return self.reply(404, {"error": "unknown"})
        if path == "/local.json":
            try:
                app = json.loads(CONFIG.read_text()).get("app")
            except (OSError, ValueError):
                app = None
            return self.reply(200, {"grader": {n: bool(m.claude_bin()) for n, m in HUBS.items()}, "app": app, "old": OLD})
        return super().do_GET()

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")


class OldAddress(SimpleHTTPRequestHandler):
    """The old one-hub addresses: hand over saved progress, and send everything else to the new address."""
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        body = EXPORT.encode() if self.path == "/local-export.html" else b""
        self.send_response(200 if body else 302)
        if not body:
            self.send_header("Location", f"http://localhost:{PORT}/{OLD[self.server.server_port]}-study-hub{self.path if self.path != '/' else '/exams.html'}")
        self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--model", default="opus", help="model that corrects the exams (default: opus)")
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)  # first: a second copy stops here, before any grading starts
    HUBS.update(load_hubs())
    for m in HUBS.values():
        m.RESULTS.mkdir(exist_ok=True)
        threading.Thread(target=m.worker, args=(a.model,), daemon=True).start()
        m.pending_on_start()
    if a.port == PORT:
        for p in OLD:
            try:
                threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", p), OldAddress).serve_forever, daemon=True).start()
            except OSError:
                pass  # that hub's own server is still running; it can stay
    print(f"Study hubs: http://localhost:{a.port}/  ({', '.join(HUBS)})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
