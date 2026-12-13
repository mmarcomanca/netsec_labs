import http.server
import json
import ssl
import secrets
import threading

SESSIONS = {}

class MyHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.end_headers()

        elif self.path == '/me':
            cookie_header = self.headers.get('Cookie', '')
            if cookie_header:
                data = cookie_header.split(';')[0]
                session_id = data.split('session_id=')[1]
                response = json.dumps({"user": SESSIONS[session_id]}).encode()
                if session_id in SESSIONS:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(response)
            else:
                self.send_response(401)
                self.end_headers()
        else:
            self.send_response(401)
            self.end_headers()

    def do_POST(self):
        if self.path == '/login':
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length))
            if data['password'] == 'netsec':
                session = secrets.token_hex(128)
                SESSIONS[session] = data['user']
                self.send_response(200)
                self.send_header(
                    'Set-Cookie',
                    f'session_id={session}; Path=/login; Secure; HttpOnly'
                )
                self.end_headers()
            else:
                self.send_response(401)
                self.end_headers()

class MyHandler_mTLS(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/whoami':
            cert = self.connection.getpeercert()
            data = cert.get('subject')
            data1 = data[0]
            data2 = data1[0]
            data3 = data2[1].encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(data3)

def run():
    server_address = ('0.0.0.0', 8443)
    httpd = http.server.ThreadingHTTPServer(server_address, MyHandler)

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('server.crt', 'server.key')

    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()

def run_mTLS():
    server_address = ('0.0.0.0', 8444)
    httpd = http.server.ThreadingHTTPServer(server_address, MyHandler_mTLS)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('server.crt', 'server.key')
    context.verify_mode = ssl.CERT_REQUIRED
    context.load_verify_locations('ca.crt')
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()

def main():
    threading.Thread(target=run_mTLS).start()
    run()

if __name__ == '__main__':
    main()
