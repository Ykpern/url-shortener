from link_store import Store, make_handler
from http.server import HTTPServer
from threading import Thread
from urllib.request import Request, urlopen
import json
s = Store(':memory:')
code = s.add('https://example.org')
assert s.get(code) == 'https://example.org'
assert code == s.add('https://example.org')
try:
    s.add('file:///tmp/test')
except ValueError:
    pass
else:
    raise AssertionError('Invalid scheme accepted')

def run(server):
    server.RequestHandlerClass = make_handler(Store(':memory:'))
    server.handle_request()
server = HTTPServer(('127.0.0.1', 0), make_handler(s))
t = Thread(target=run, args=(server,), daemon=True)
t.start()
try:
    request = Request(f'http://127.0.0.1:{server.server_port}/urls', data=b'{"url":"https://example.org"}', headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=3) as response:
        assert response.status == 201 and json.load(response)['path'].startswith('/r/')
finally:
    t.join(4)
    server.server_close()
print('4 checks passed')
