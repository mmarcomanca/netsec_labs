import http.server
import urllib
import json
import random


class MyHandler(http.server.BaseHTTPRequestHandler):
    database = {}

    def unsupported_method(self):
        self.send_response(405)
        self.end_headers()

    def do_GET(self):
        print("GET request")
        if self.path == '/':
            self.send_response(200)
            self.end_headers()

        elif self.path.startswith('/echo'):
            self.send_response(200)
            self.content_type = 'application/json'
            self.send_header('Content-type', self.content_type)
            body_header = self.path.split('msg=', 1)[1]
            body_header = urllib.parse.unquote(body_header)
            print(body_header)
            body = json.dumps({"msg": body_header}).encode()
            self.end_headers()
            self.wfile.write(body)

        elif self.path.startswith('/notes'):
            data = self.path.split('/notes/')[1]
            try:
                id_get = int(json.loads(data))
                note = self.database.get(id_get)
                if note:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    response = self.database.get(id_get)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(response.encode())
                else:
                    self.send_response(404)
                    self.end_headers()
            except:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        print("POST request")
        if self.path == '/notes':
            if self.headers.get('content-type') != 'application/json':
                self.send_response(415)
                self.end_headers()
                return
            length = int(self.headers.get('Content-Length', 0))
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw)
                if not isinstance(data, dict) or not isinstance(data.get('text'), str):
                    self.send_response(400)
                    self.end_headers()
                    return
                id = random.randint(1000000000, 9999999999)
                object = json.dumps({'id': id, 'text': data.get('text')})
                self.database[id] = object
                self.send_response(201)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'id': id}).encode())
            except:
                self.send_response(400)
                self.end_headers()

    def do_DELETE(self):
        print("DELETE request")
        if self.path.startswith('/notes'):
            id = int(self.path.split('notes/')[1])
            self.database.pop(id)
            self.send_response(204)
            self.end_headers()

    def do_PUT(self):
        self.unsupported_method()

    def do_HEAD(self):
        self.unsupported_method()

    def do_OPTIONS(self):
        self.unsupported_method()

    def do_PATCH(self):
        self.unsupported_method()

    def do_TRACE(self):
        self.unsupported_method()



def run_server():
    print("Server started")
    server_address = ('0.0.0.0', 8080)
    httpd = http.server.HTTPServer(server_address, MyHandler)
    httpd.serve_forever()


def main():
    run_server()


if __name__ == "__main__":
    main()
