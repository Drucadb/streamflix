# StreamFlix - servidor local (so no seu computador)
# Serve o site em http://localhost:8000 e ajuda a tocar canais que o navegador bloquearia sozinho.
import http.server, urllib.request, urllib.parse, os, re, sys, webbrowser, threading

PORT = int(os.environ.get("PORT", "8000"))
ROOT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

def via(base, ref):
    return "/_p?u=" + urllib.parse.quote(urllib.parse.urljoin(base, ref), safe="")

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass
    def send_bytes(self, b, ct, code=200):
        self.send_response(code)
        self.send_header("Content-Type", ct)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            self.wfile.write(b)
        except (ConnectionError, TimeoutError):
            pass
    def do_GET(self):
        try:
            self._get()
        except (ConnectionError, TimeoutError):
            pass
    def _get(self):
        p = urllib.parse.urlparse(self.path)
        if p.path == "/_ping":
            return self.send_bytes(b"ok", "text/plain")
        if p.path == "/_p":
            return self.proxy(urllib.parse.parse_qs(p.query).get("u", [""])[0])
        return super().do_GET()
    def proxy(self, u):
        if not re.match(r"^https?://", u):
            return self.send_bytes(b"url invalida", "text/plain", 400)
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        if self.headers.get("Range"):
            req.add_header("Range", self.headers["Range"])
        try:
            r = urllib.request.urlopen(req, timeout=20)
        except Exception as e:
            return self.send_bytes(("erro: %s" % e).encode(), "text/plain", 502)
        ct = r.headers.get("Content-Type", "application/octet-stream")
        final = r.geturl()
        if "mpegurl" in ct.lower() or final.split("?")[0].lower().endswith(".m3u8"):
            out = []
            for line in r.read().decode("utf-8", "replace").splitlines():
                if line.startswith("#"):
                    line = re.sub(r'URI="([^"]+)"', lambda m: 'URI="%s"' % via(final, m.group(1)), line)
                elif line.strip():
                    line = via(final, line.strip())
                out.append(line)
            return self.send_bytes("\n".join(out).encode(), "application/vnd.apple.mpegurl")
        try:
            self.send_response(r.status)
            self.send_header("Content-Type", ct)
            for h in ("Content-Length", "Content-Range", "Accept-Ranges"):
                if r.headers.get(h):
                    self.send_header(h, r.headers[h])
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)
        except Exception:
            pass

class Srv(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address):
        # o navegador cancela pedidos o tempo todo (ex.: trocar de canal); isso nao e erro
        if isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            return
        super().handle_error(request, client_address)

if __name__ == "__main__":
    srv = None
    for port in range(PORT, PORT + 10):
        try:
            srv = Srv(("127.0.0.1", port), H)
            break
        except OSError:
            continue
    if not srv:
        print("Nao consegui abrir uma porta."); sys.exit(1)
    url = "http://localhost:%d/" % srv.server_address[1]
    print("StreamFlix rodando em", url)
    print("Deixe esta janela aberta. Para fechar, aperte Ctrl+C.")
    if not os.environ.get("NOBROWSER"):
        threading.Timer(1, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
