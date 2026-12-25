import json
import os
import re
import subprocess
import sys
from pathlib import Path

from lab.admin_service import ADMIN_URL
from lab.bugs import ssrf

ROOT = Path(__file__).resolve().parent.parent


def run(code, *words):
    env = {**os.environ, 'PYTHONPATH': os.pathsep.join([str(ROOT), str(ROOT / 'web')])}
    done = subprocess.run([sys.executable, '-c', f'import browser, json, sys; {code}', *words], env=env, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def ask(*request):
    return run('print(browser.answer(*sys.argv[1:]))', *request)


def test_front_page():
    reply = ask('GET', '/', '')
    assert reply['method'] == 'GET' and reply['path'] == '/' and 'Break it' in reply['html']


def test_request_forgery_works_without_a_network():
    assert 'lab-key-7f3a' in ask('POST', '/ssrf/broken', 'url=http://127.0.0.1:8025/')['html']
    assert 'lab-key-7f3a' not in ask('POST', '/ssrf/fixed', 'url=http://127.0.0.1:8025/')['html']


def test_the_tab_knows_this_computer_by_the_same_names_as_a_real_server():
    names = ['127.0.0.1', 'localhost', '127.1', '2130706433', '0x7f000001', '017700000001', '0', '0.0.0.0', '127.0.0.2', 'user@127.0.0.1']
    port = ADMIN_URL.split(':')[-1]
    real = ['lab-key-7f3a' in ssrf.fetch(f'http://{name}:{port}') for name in names]
    in_tab = run('print(json.dumps(["lab-key-7f3a" in browser.fetch(f"http://{name}:8025/") for name in sys.argv[1:]]))', *names)
    assert real == in_tab == [True] * 8 + [False] * 2


def test_every_page_is_drawn_beforehand():
    pages = run('print(json.dumps(browser.pages()))')
    assert len(pages) == 13 and '/ssrf?attack=1' in pages
    for text in pages.values():
        assert 'curl' not in text and 'your own computer' not in text and 'Reset the data' not in text


def test_the_page_is_built_with_the_python_of_the_browser():
    """With any other version the browser silently ignores the compiled files and starts more slowly."""
    pyodide = re.search(r'/pyodide/v(\d)(\d+)\.', (ROOT / 'web/worker.js').read_text())
    build = re.search(r'python-version: "(.+)"', (ROOT / '.github/workflows/page.yml').read_text())
    assert build[1] == '.'.join(pyodide.groups())
