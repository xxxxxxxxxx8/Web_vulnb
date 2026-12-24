"""Answers for the page in web/. There is no network inside a browser tab, so the few sites the lab can reach are here."""
import json
import sys
from types import SimpleNamespace
from urllib.parse import urlsplit

ADMIN_URL = 'http://127.0.0.1:8025/'
sys.modules['lab.admin_service'] = SimpleNamespace(ADMIN_URL=ADMIN_URL)

from lab import create_app  # noqa: E402
from lab.bugs import ssrf  # noqa: E402

EXAMPLE = '<!doctype html><title>Example Domain</title><h1>Example Domain</h1><p>This domain is for use in examples.</p>'
SITES = {
    ('127.0.0.1', 8025): 'internal admin service\napi_key = lab-key-7f3a',
    ('localhost', 8025): 'internal admin service\napi_key = lab-key-7f3a',
    ('example.com', None): EXAMPLE,
    ('example.com', 443): EXAMPLE,
}


def fetch(url, *handlers):
    if not url.startswith(('http://', 'https://')):
        return 'Only web addresses are supported.'
    try:
        place = urlsplit(url)
        return SITES[place.hostname, place.port]
    except (KeyError, ValueError):
        return 'Could not open the page. In this browser version, only example.com and the admin service exist.'


ssrf.fetch = fetch
client = create_app().test_client()


def answer(method, path, body):
    form = {'data': body, 'content_type': 'application/x-www-form-urlencoded'} if method == 'POST' else {}
    reply = client.open(path, method=method, base_url='http://127.0.0.1:5000', follow_redirects=True, **form)
    return json.dumps({'method': reply.request.method, 'path': reply.request.path, 'html': reply.text})
