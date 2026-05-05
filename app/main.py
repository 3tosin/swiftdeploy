#!/usr/bin/env python3
import json, os, random, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

START_TIME = time.time()
MODE    = os.environ.get("MODE",        "stable")
VERSION = os.environ.get("APP_VERSION", "1.0.0")
PORT    = int(os.environ.get("APP_PORT","3000"))

_chaos_lock = threading.Lock()
_chaos = {"active": False, "mode": None, "duration": 0.0, "rate": 0.0}

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class Handler(BaseHTTPRequestHandler):
    server_version = "SwiftDeploy/1.0"
    sys_version    = ""
    def log_message(self, fmt, *args): pass

    def _json(self, code, body, extra=None):
        payload = json.dumps(body, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type",   "application/json")
        self.send_header("Content-Length", str(len(payload)))
        if MODE == "canary":
            self.send_header("X-Mode", "canary")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _chaos(self):
        with _chaos_lock:
            if not _chaos["active"]: return False
            m, d, r = _chaos["mode"], _chaos["duration"], _chaos["rate"]
        if m == "slow":
            time.sleep(d); return False
        if m == "error" and random.random() < r:
            self._json(500, {"error":"chaos injected","mode":MODE}); return True
        return False

    do_HEAD = None  # defined after do_GET

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            if MODE == "canary" and self._chaos(): return
            self._json(200, {"message": f"Welcome — mode={MODE}",
                             "mode": MODE, "version": VERSION,
                             "timestamp": datetime.now(timezone.utc).isoformat()})
        elif p == "/healthz":
            self._json(200, {"status": "ok", "uptime": round(time.time()-START_TIME, 2)})
        else:
            self._json(404, {"error": "Not Found"})

    def do_POST(self):
        p = self.path.split("?")[0]
        if p == "/chaos":
            if MODE != "canary":
                self._json(403, {"error":"Chaos only in canary mode"}); return
            n = int(self.headers.get("Content-Length", 0))
            try:   data = json.loads(self.rfile.read(n)) if n else {}
            except: self._json(400, {"error":"Bad JSON"}); return
            m = data.get("mode")
            with _chaos_lock:
                if   m == "slow":    _chaos.update(active=True,  mode="slow",  duration=float(data.get("duration",1)), rate=0.0)
                elif m == "error":   _chaos.update(active=True,  mode="error", duration=0.0, rate=float(data.get("rate",0.5)))
                elif m == "recover": _chaos.update(active=False, mode=None,    duration=0.0, rate=0.0)
                else:
                    self._json(400, {"error":f"Unknown mode: {m}"}); return
                snap = dict(_chaos)
            self._json(200, {"status":"chaos applied","chaos":snap})
        else:
            self._json(404, {"error":"Not Found"})

Handler.do_HEAD = lambda self: self.do_GET()

if __name__ == "__main__":
    print(f"[swiftdeploy] mode={MODE} version={VERSION} port={PORT}")
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    try:    srv.serve_forever()
    except: srv.server_close()
