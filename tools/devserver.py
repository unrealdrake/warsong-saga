"""Static file server for the editor that also accepts PUT /out/<name> (used only by automated tests)."""
import http.server, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def do_PUT(self):
        name = os.path.basename(self.path)
        if not self.path.startswith('/out/') or not name:
            self.send_error(403)
            return
        data = self.rfile.read(int(self.headers['Content-Length']))
        os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
        with open(os.path.join(ROOT, 'out', name), 'wb') as f:
            f.write(data)
        self.send_response(204)
        self.end_headers()


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
