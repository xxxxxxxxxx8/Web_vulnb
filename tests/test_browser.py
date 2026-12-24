import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ask(*request):
    code = 'import browser, sys; print(browser.answer(*sys.argv[1:]))'
    env = {**os.environ, 'PYTHONPATH': os.pathsep.join([str(ROOT), str(ROOT / 'web')])}
    done = subprocess.run([sys.executable, '-c', code, *request], env=env, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def test_front_page():
    reply = ask('GET', '/', '')
    assert reply['method'] == 'GET' and reply['path'] == '/' and 'Break it' in reply['html']


def test_request_forgery_works_without_a_network():
    assert 'lab-key-7f3a' in ask('POST', '/ssrf/broken', 'url=http://127.0.0.1:8025/')['html']
    assert 'lab-key-7f3a' not in ask('POST', '/ssrf/fixed', 'url=http://127.0.0.1:8025/')['html']
