"""Local PaperLens server. Run python app.py."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json, webbrowser, threading
import requests
from analysis_local import explain
from vendor_scihub import SciHub, HEADERS

class LimitedSession(requests.Session):
    def get(self, url, **kw):
        if kw['params']['start'] >= 20:
            raise requests.RequestException('Page limit')
        response = super().get(url, timeout=8, **kw)
        response.raise_for_status()
        return response

class Scholar(SciHub):
    def __init__(self):
        # Only search is needed. Skip upstream mirror discovery.
        self.sess = LimitedSession()
        self.sess.headers.update(HEADERS)

def search(q):
    client = Scholar()
    try:
        records = client.search(q, limit=10)['papers']
        return [{'title': r['name'], 'link': r['url']} for r in records
                if urlsplit(r['url']).scheme in ('http', 'https')]
    finally:
        client.sess.close()

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path!='/analyze' or self.headers.get('Host')!='127.0.0.1:8765' or self.headers.get('X-PaperLens')!='1':
            return self.send_error(403)
        try:
            length=int(self.headers.get('Content-Length',0))
            if not 0<length<=65000:raise ValueError()
            title,abstract=json.loads(self.rfile.read(length))
            if not isinstance(title,str) or not isinstance(abstract,str) or not abstract:raise ValueError()
        except Exception:return self.send_error(400)
        try: body=json.dumps(explain(title,abstract)).encode()
        except Exception:return self.send_error(503)
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') != '127.0.0.1:8765':
            return self.send_error(403)
        url = urlsplit(self.path)
        if url.path == '/scholar':
            if self.headers.get('X-PaperLens') != '1':
                return self.send_error(403)
            q = parse_qs(url.query).get('q',[''])[0].strip()
            if not 1 <= len(q) <= 350:
                return self.send_error(400)
            try:
                body = json.dumps(search(q)).encode()
            except Exception:
                return self.send_error(502)
            mime = 'application/json'
        else:
            files = {'/':'PaperLensPlus.html','/seed.json':'seed.json','/methods.js':'methods.js','/model.js':'model.js'}
            if url.path not in files:
                return self.send_error(404)
            name = files[url.path]
            mime = {'html':'text/html','js':'text/javascript','json':'application/json'}[name.split('.')[-1]]
            body = Path(__file__).with_name(name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1',8765), Handler)
    address = 'http://127.0.0.1:8765/'
    print(address, flush=True)
    threading.Timer(.5,webbrowser.open,args=(address,)).start()
    server.serve_forever()
