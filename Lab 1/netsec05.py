from http.server import HTTPServer, BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

HOST = '127.0.0.1'
VPN = '10.8.0.34'
DATABASE = []
db_lock = threading.Lock()

class My8080RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/claim':
            length = self.headers.get('Content-Length', 0)
            raw_data = self.rfile.read(int(length))
            data = raw_data.decode('utf-8')
            with db_lock:
                DATABASE.append(data)
            self.send_response(200)
            self.end_headers()

class My8090RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/claim':
            body = DATABASE[-1].encode('utf-8')
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.send_header('Context-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def run8080():
    server = ThreadingHTTPServer((HOST, 8080), My8080RequestHandler)
    server.serve_forever()
def run8090():
    server = ThreadingHTTPServer((VPN, 8090), My8090RequestHandler)
    server.serve_forever()

if __name__ == '__main__':
    threading.Thread(target=run8090).start()
    run8080()
