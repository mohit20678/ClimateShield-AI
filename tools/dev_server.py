"""Local dev server for ClimateShield AI.

Serves the static site from the repo root and routes /api/<name> to the
matching Vercel-style handler in api/<name>.py, so the site behaves the same
locally as it does on Vercel.

Run:  python tools/dev_server.py      ->  http://localhost:3000
Stop: Ctrl+C
"""
import importlib.util
import os
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_DIR = os.path.join(ROOT, "api")
sys.path.insert(0, API_DIR)  # handlers import `shared` directly

_cache = {}


def load_module(name):
    """Import api/<name>.py once and reuse it (models stay in memory)."""
    if name in _cache:
        return _cache[name]
    path = os.path.join(API_DIR, name + ".py")
    if not os.path.isfile(path):
        _cache[name] = None
        return None
    spec = importlib.util.spec_from_file_location("cs_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _cache[name] = mod
    return mod


class DevServer(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def _api(self):
        name = urllib.parse.urlparse(self.path).path.rsplit("/", 1)[-1]
        mod = load_module(name)
        fn = getattr(getattr(mod, "handler", None), "do_" + self.command, None)
        if fn is None:
            self.send_error(404, "Unknown API endpoint")
            return
        try:
            # Call the endpoint's method with this request object. The endpoint
            # uses the same BaseHTTPRequestHandler attributes as on Vercel.
            fn(self)
        except Exception as e:  # endpoint failed before replying
            try:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(('{"error": "dev server: %s"}' % str(e).replace('"', "'")).encode())
            except Exception:
                pass

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._api()
        else:
            super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._api()
        else:
            self.send_error(405, "Use POST only on /api/*")

    def log_message(self, fmt, *args):
        # Keep the console readable but show API calls.
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main():
    port = int(os.environ.get("PORT", "3000"))
    print(f"ClimateShield AI dev server -> http://localhost:{port}")
    print("Serving: index.html + /api/* from api/*.py  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), DevServer).serve_forever()


if __name__ == "__main__":
    main()
