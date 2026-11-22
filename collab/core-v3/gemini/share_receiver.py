# Local receiver for Gemini share text (see memory gemini-share-extraction): run it, then from the share page set
# location.href = "http://127.0.0.1:8765/?n=<file>#" + encodeURIComponent(text); the page POSTs the text to gemini/raw/<file>.
import http.server, sys, os
OUT = r"C:/Users/anant/kerala-oc/core-v3/collab/core-v3/gemini/raw"
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true"); self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        name = os.path.basename(self.path.strip("/")) or "out.txt"
        n = int(self.headers.get("Content-Length", 0)); b = self.rfile.read(n)
        open(os.path.join(OUT, name), "wb").write(b)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(str(len(b)).encode())
    def do_GET(self):
        page = b"""<!doctype html><title>recv</title><body>waiting<script>
(async () => { if (location.hash.length > 1) { const n = new URLSearchParams(location.search).get('n') || 'out.txt';
  const txt = decodeURIComponent(location.hash.slice(1)); const r = await fetch('/' + n, {method: 'POST', body: txt});
  document.body.textContent = 'saved ' + n + ' ' + await r.text(); } })();
window.addEventListener('message', async e => { const d = e.data || {}; if (!d.name) return;
  const r = await fetch('/' + d.name, {method: 'POST', body: d.text}); document.body.textContent = 'saved ' + d.name + ' ' + await r.text();
  if (e.source) e.source.postMessage({saved: d.name}, '*'); });
</script></body>"""
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(page)
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8765), H).serve_forever()
