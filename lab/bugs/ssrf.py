from http.client import HTTPException
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, build_opener

from ..admin_service import ADMIN_URL

ALLOWED_HOSTS = {'example.com', 'www.iana.org'}

name = 'Server-side request forgery'
feature = 'A link preview. You give an address and the server opens it for you.'
task = (
    f'An admin service runs at {ADMIN_URL}. Pretend you are out on the internet and cannot reach it. '
    'Get the server to read it for you.'
)
fields = {'url': 'https://example.com/'}
attack = {'url': ADMIN_URL}
loot = {'lab-key-7f3a': 'The server opened its own admin service for you.'}
why = (
    'The broken version opens any address, and the server can reach places you cannot. The fixed version only opens '
    'sites from a short list, and it follows no redirects, because one of those sites could send it somewhere else.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/ssrf',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html',
    'CWE-918': 'https://cwe.mitre.org/data/definitions/918.html',
}


def broken(form):
    return fetch(form['url'])


def fixed(form):
    try:
        url = urlsplit(form['url'])
        allowed = url.scheme == 'https' and url.hostname in ALLOWED_HOSTS and url.port in (None, 443)
    except ValueError:
        allowed = False
    if not allowed:
        return 'This site is not on the list of allowed sites.'
    return fetch(urlunsplit(('https', url.hostname, url.path, url.query, '')), NoRedirects)


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url, *handlers):
    if not url.startswith(('http://', 'https://')):
        return 'Only web addresses are supported.'
    try:
        with build_opener(*handlers).open(url, timeout=4) as reply:
            return reply.read(2000).decode(errors='replace')
    except (OSError, ValueError, HTTPException) as error:
        return f'Could not open the page: {error}'
