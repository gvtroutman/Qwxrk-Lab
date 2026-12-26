"""Optional local simulation service for a coordinator still running pre-upgrade code."""
import sys
import threading
from http.server import ThreadingHTTPServer


import field

ORIGINS = ('http://127.0.0.1:8731', 'http://localhost:8731')


class SimulationHandler(field.Handler):
    def valid(self):
        paths = ('/question-campaign','/question-queue') if self.server.server_port == 8733 else ('/simulate', '/build-simulation')
        return (self.path in paths and self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'
                and self.headers.get('Origin') in ORIGINS)

    def do_GET(self):
        self.send_error(404)

    def valid_origin(self):
        return self.headers.get('Origin') in ORIGINS

    def do_OPTIONS(self):
        if not self.valid():
            return self.send_error(403)
        self.send_response(204)
        self.send_header('Access-Control-Allow-Methods', 'POST')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def end_headers(self):
        if self.valid():
            self.send_header('Access-Control-Allow-Origin', self.headers['Origin'])
        super().end_headers()


if __name__ == '__main__':
    # The helper exits with the original coordinator. It never opens the lab database.
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    handle = kernel.OpenProcess(0x100000, False, int(sys.argv[1]))
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    port = 8733 if '--campaign' in sys.argv else 8732
    server = ThreadingHTTPServer(('127.0.0.1', port), SimulationHandler)
    if port == 8733:
        field.question_director.attach(server, field.ROOT/'data', field.question_slot)
    def stop_on_exit():
        kernel.WaitForSingleObject(handle, 0xffffffff)
        if port == 8733:
            server.director.stop.set()
        server.shutdown()
    threading.Thread(target=stop_on_exit, daemon=True).start()
    server.serve_forever()
