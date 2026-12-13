import asyncio
import http.server
import ssl
import threading
import hashlib

from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import HeadersReceived, DataReceived
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import ProtocolNegotiated

PORT = 4433


class HTTP3RequestHandler(QuicConnectionProtocol):
    http = None
    streams = {}

    def quic_event_received(self, event):
        if isinstance(event, ProtocolNegotiated):
            self.http = H3Connection(self._quic)

        if self.http is not None:
            for ev in self.http.handle_event(event):
                self.h3_event(ev)

    def h3_event(self, ev):
        if isinstance(ev, HeadersReceived):
            headers = dict(ev.headers)
            self.do_GET(ev.stream_id, headers)
            self.do_POST(ev.stream_id, headers, ev.stream_ended)

        elif isinstance(ev, DataReceived):
            hasher = self.streams.get(ev.stream_id)
            if hasher is not None:
                hasher.update(ev.data)
                if ev.stream_ended:
                    self.send_hash(ev.stream_id)

    def do_POST(self, stream_id, headers, stream_ended):
        if headers.get(b':method') == b'POST' and headers.get(b':path') == b'/hash':
            self.streams[stream_id] = hashlib.sha256()

            if stream_ended:
                self.send_hash(stream_id)

    def send_hash(self, stream_id):
        digest = self.streams.pop(stream_id).hexdigest().encode()
        self.http.send_headers(stream_id, [(b':status', b'200')])
        self.http.send_data(stream_id, digest, end_stream=True)
        self.transmit()

    def do_GET(self, stream_id, headers):
        if headers.get(b':method') == b'GET':
            if headers.get(b':path') == b'/':
                self.http.send_headers(stream_id, [(b':status', b'200')], end_stream=True)
                self.transmit()

            if headers.get(b':path') == b'/proto':
                self.http.send_headers(stream_id, [(b':status', b'200')])
                self.http.send_data(stream_id, b'HTTP/3', end_stream=True)
                self.transmit()



class MyHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Alt-Svc', 'h3=":4433"')
            self.end_headers()

        if self.path == '/proto':
            body = b'HTTP/1.1'
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def run_tcp():
    httpd = http.server.ThreadingHTTPServer(('0.0.0.0', PORT), MyHandler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('server.crt', 'server.key')
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()


async def run_quic():
    config = QuicConfiguration(alpn_protocols=H3_ALPN, is_client=False)
    config.load_cert_chain('server.crt', 'server.key')
    await serve('0.0.0.0', PORT, configuration=config, create_protocol=HTTP3RequestHandler)
    await asyncio.Future()


def main():
    threading.Thread(target=run_tcp, daemon=True).start()
    asyncio.run(run_quic())


if __name__ == '__main__':
    main()
