"""Answers for the page in web/. There is no network inside a browser tab, so the few sites the lab can reach are here."""
import json
import re
import socket
import sys
from html import unescape
from types import SimpleNamespace
from urllib.parse import urljoin, urlsplit

ADMIN_URL = 'http://127.0.0.1:8025/'
sys.modules['lab.admin_service'] = SimpleNamespace(ADMIN_URL=ADMIN_URL)

from lab import create_app  # noqa: E402
from lab.bugs import ssrf  # noqa: E402

ADMIN = 'internal admin service\napi_key = lab-key-7f3a'
EXAMPLE = '<!doctype html><title>Example Domain</title><h1>Example Domain</h1><p>This domain is for use in examples.</p>'


def fetch(url, *handlers):
    if not url.startswith(('http://', 'https://')):
        return 'Only web addresses are supported.'
    try:
        place = urlsplit(url)
        if place.netloc.lower() in ('example.com', 'example.com:443'):
            return EXAMPLE
        if place.scheme == 'http' and place.port == 8025 and '@' not in place.netloc and is_this_computer(place.hostname):
            return ADMIN
    except ValueError:
        pass
    return 'Could not open the page. In this browser version, only example.com and the admin service exist.'


def is_this_computer(host):
    """Like a real computer, this knows 127.0.0.1 in all its spellings, such as 127.1 and 2130706433."""
    if host in ('localhost', '::ffff:127.0.0.1', '::ffff:7f00:1'):
        return True
    try:
        return socket.inet_aton(host) in (socket.inet_aton('127.0.0.1'), socket.inet_aton('0.0.0.0'))
    except OSError:
        return False


ssrf.fetch = fetch
client = create_app(in_tab=True).test_client()


def answer(method, path, body):
    form = {'data': body, 'content_type': 'application/x-www-form-urlencoded'} if method == 'POST' else {}
    reply = client.open(path, method=method, base_url='http://127.0.0.1:5000', follow_redirects=True, **form)
    return json.dumps({'method': reply.request.method, 'path': reply.request.full_path.rstrip('?'), 'html': reply.text})


def pages():
    """Every page that can be reached by links alone. Visitors read these while Python is still loading."""
    found, left = {}, ['/']
    while left:
        path = left.pop()
        if path not in found:
            found[path] = json.loads(answer('GET', path, ''))['html']
            links = [urljoin(path, unescape(link)) for link in re.findall(r'<a [^>]*href="([^"#]+)', found[path])]
            left += [link for link in links if link.startswith('/')]
    return found
