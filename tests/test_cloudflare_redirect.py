"""Authenticated Cloudflare calls never forward credentials through a redirect."""
import importlib.util
import json
import ssl
import subprocess
import sys
import threading
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest


@pytest.fixture
def api():
    path = Path(__file__).resolve().parents[1] / 'dashboard/plugin_api.py'
    spec = importlib.util.spec_from_file_location('pilotage_redirect_test_api', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize('status', [302, 307, 308])
@pytest.mark.parametrize('same_host', [True, False])
def test_authenticated_redirect_is_refused(api, tmp_path, monkeypatch, status, same_host):
    cert, key = tmp_path / 'cert.pem', tmp_path / 'key.pem'
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=localhost', '-keyout', str(key), '-out', str(cert)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    received = []
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            received.append((self.server.server_port, self.path))
            if self.path == '/start':
                self.send_response(status)
                self.send_header('Location', target)
                self.end_headers()
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({'success': True}).encode())
        def log_message(self, *args):
            pass
    servers = [ThreadingHTTPServer(('127.0.0.1', 0), Handler) for _ in range(2)]
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)
    threads = []
    try:
        for server in servers:
            server.socket = context.wrap_socket(server.socket, server_side=True)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            threads.append(thread)
        target = f'https://127.0.0.1:{servers[0 if same_host else 1].server_port}/destination'
        monkeypatch.setattr(api, 'CF_API', f'https://127.0.0.1:{servers[0].server_port}')
        monkeypatch.setattr(ssl, '_create_default_https_context', ssl._create_unverified_context)
        monkeypatch.setenv('NO_PROXY', '127.0.0.1')
        with pytest.raises(urllib.error.HTTPError) as error:
            api.cf_request('secret', '/start')
        assert error.value.code == status
        assert received == [(servers[0].server_port, '/start')]
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
        for thread in threads:
            thread.join()


def test_authenticated_http_is_refused(api, monkeypatch):
    monkeypatch.setattr(api, 'CF_API', 'http://127.0.0.1:1')
    with pytest.raises(ValueError, match='HTTPS'):
        api.cf_request('secret', '/start')
