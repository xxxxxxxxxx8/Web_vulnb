from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread


class AdminService(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'internal admin service\napi_key = lab-key-7f3a')

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), AdminService)
Thread(target=server.serve_forever, daemon=True).start()
ADMIN_URL = f'http://127.0.0.1:{server.server_port}/'
