import http.server
import socketserver
import urllib.request
import urllib.error
import sys

TARGET_HOST = 'http://localhost:11434'

def add_cors(handler):
    handler.send_header('Access-Control-Allow-Origin', 'http://localhost:8000')
    handler.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
    handler.send_header('Access-Control-Allow-Headers', 'Content-Type')

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        add_cors(self)
        self.end_headers()

    def do_GET(self):
        if self.path.startswith('/api/tags'):
            self.proxy('GET')
        else:
            self.send_response(404)
            add_cors(self)
            self.end_headers()

    def do_POST(self):
        if self.path.startswith('/api/generate'):
            length = int(self.headers.get('Content-Length','0'))
            body = self.rfile.read(length) if length>0 else b''
            self.proxy('POST', body)
        else:
            self.send_response(404)
            add_cors(self)
            self.end_headers()

    def proxy(self, method, body=None):
        url = TARGET_HOST + self.path
        req = urllib.request.Request(url, data=body if body else None, method=method)
        req.add_header('Content-Type','application/json')
        try:
            with urllib.request.urlopen(req) as resp:
                data = resp.read()
                self.send_response(resp.getcode())
                add_cors(self)
                self.send_header('Content-Type', resp.headers.get('Content-Type','application/json'))
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            add_cors(self)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(e.read())
        except Exception as e:
            msg = ('{"error":"'+str(e).replace('"','\"')+'"}').encode('utf-8')
            self.send_response(502)
            add_cors(self)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(msg)

def main():
    port = 11534
    if len(sys.argv)>1:
        port = int(sys.argv[1])
    if len(sys.argv)>2:
        global TARGET_HOST
        TARGET_HOST = sys.argv[2]
    with socketserver.TCPServer(('', port), ProxyHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == '__main__':
    main()

