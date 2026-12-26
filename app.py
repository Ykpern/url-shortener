import argparse
import json
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

class Store:

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS urls(code TEXT PRIMARY KEY, url TEXT UNIQUE)')

    def add(self, url):
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or '\r' in url or ('\n' in url):
            raise ValueError('Valid HTTP(S) URL required')
        row = self.db.execute('SELECT code FROM urls WHERE url=?', (url,)).fetchone()
        if row:
            return row[0]
        while True:
            code = secrets.token_hex(4)
            try:
                with self.db:
                    self.db.execute('INSERT INTO urls VALUES (?,?)', (code, url))
                return code
            except sqlite3.IntegrityError:
                continue

    def get(self, code):
        row = self.db.execute('SELECT url FROM urls WHERE code=?', (code,)).fetchone()
        return row[0] if row else None

def make_handler(store):

    class Handler(BaseHTTPRequestHandler):

        def json_response(self, status, data):
            body = json.dumps(data).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if self.path != '/urls':
                return self.json_response(404, {'error': 'not found'})
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 8192:
                    raise ValueError('Invalid body size')
                code = store.add(json.loads(self.rfile.read(size))['url'])
                self.json_response(201, {'code': code, 'path': '/r/' + code})
            except (ValueError, KeyError, TypeError):
                self.json_response(400, {'error': 'invalid request'})

        def do_GET(self):
            url = store.get(self.path[3:]) if self.path.startswith('/r/') else None
            if url:
                self.send_response(302)
                self.send_header('Location', url)
                self.end_headers()
            else:
                self.json_response(404, {'error': 'not found'})
    return Handler
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--port', type=int, default=8080)
    p.add_argument('--db', default='urls.db')
    a = p.parse_args()
    print(f'Listening on http://127.0.0.1:{a.port}')
    HTTPServer(('127.0.0.1', a.port), make_handler(Store(a.db))).serve_forever()
