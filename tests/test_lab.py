import html

import pytest

from lab import bugs, create_app, store
from lab.admin_service import ADMIN_URL

LOOT = {
    'sql-injection': 'lab-admin-99zz',
    'stored-xss': '<img src=x onerror="alert(document.domain)">',
    'access-control': 'bob',
    'path-traversal': 'lab-4417',
    'ssrf': 'lab-key-7f3a',
    'mass-assignment': '<td>admin</td>',
}
NORMAL = {
    'sql-injection': 'Desk lamp',
    'stored-xss': 'Nice lamp!',
    'access-control': 'Desk lamp',
    'path-traversal': 'Shipping rates',
    'mass-assignment': '<td>customer</td>',
}


@pytest.fixture
def client():
    return create_app().test_client()


def answer(client, slug, version, data):
    page = client.post(f'/{slug}/{version}', data=data)
    assert page.status_code == 200
    return page.text.split('class="result"', 1)[1].split('</section>', 1)[0]


def test_every_bug_is_tested():
    assert LOOT.keys() == bugs.ALL.keys()


@pytest.mark.parametrize('slug', LOOT)
def test_attack_works_on_the_broken_version(client, slug):
    assert LOOT[slug] in answer(client, slug, 'broken', bugs.ALL[slug].attack)


@pytest.mark.parametrize('slug', LOOT)
def test_attack_fails_on_the_fixed_version(client, slug):
    assert LOOT[slug] not in answer(client, slug, 'fixed', bugs.ALL[slug].attack)


@pytest.mark.parametrize('version', ['broken', 'fixed'])
@pytest.mark.parametrize('slug', NORMAL)
def test_normal_use_works(client, slug, version):
    assert NORMAL[slug] in answer(client, slug, version, bugs.ALL[slug].fields)


def test_search_can_reveal_the_unreleased_product(client):
    trick = {'q': "' OR released = 0 --"}
    assert 'Secret prototype' in answer(client, 'sql-injection', 'broken', trick)
    assert 'Secret prototype' not in answer(client, 'sql-injection', 'fixed', trick)


@pytest.mark.parametrize('file', ['/etc/hostname', '../private/passwords.txt', '..', '\0', 'x/../../private/passwords.txt'])
def test_fixed_download_stays_in_its_folder(client, file):
    assert 'File not found.' in answer(client, 'path-traversal', 'fixed', {'file': file})


@pytest.mark.parametrize('url', [
    'http://example.com/', 'https://example.com@127.0.0.1/', 'https://example.com:8443/',
    'https://127.0.0.1/', 'https://example.com.evil.test/', 'https://example.com:99999/', 'https://[::1',
    'https://example.com\\@127.0.0.1/', 'file:///etc/hostname', ADMIN_URL])
def test_fixed_preview_only_opens_allowed_sites(client, url):
    assert 'not on the list' in answer(client, 'ssrf', 'fixed', {'url': url})


@pytest.mark.parametrize('version', ['broken', 'fixed'])
@pytest.mark.parametrize('slug, field, value', [
    ('ssrf', 'url', 'https://example.com/a b'), ('ssrf', 'url', 'nonsense'), ('path-traversal', 'file', '/dev/zero'),
    ('path-traversal', 'file', 'x' * 5000), ('sql-injection', 'q', "'"), ('access-control', 'id', '\0')])
def test_strange_input_never_crashes_the_lab(client, slug, version, field, value):
    answer(client, slug, version, {field: value})


def test_reset_brings_the_data_back(client):
    client.post('/stored-xss/broken', data={'name': 'mallory', 'text': 'hello'})
    client.post('/reset')
    assert store.comments == [('bob', 'Does it come in blue?')]


def test_an_attack_on_the_broken_form_does_not_reach_the_fixed_one(client):
    client.post('/mass-assignment/broken', data={'role': 'admin'})
    assert NORMAL['mass-assignment'] in client.post('/mass-assignment/fixed', data={'role': 'admin'}).text


def test_other_websites_cannot_use_the_lab(client):
    assert client.get('/', headers={'Host': 'evil.test'}).status_code == 400
    assert client.post('/reset', headers={'Origin': 'https://evil.test'}).status_code == 403


def test_pages_show_the_code_that_runs(client):
    page = html.unescape(client.get('/access-control').text)
    assert 'def broken(form):' in page and 'def fixed(form):' in page


def test_unknown_pages(client):
    assert client.get('/nothing').status_code == 404
    assert client.post('/ssrf/other').status_code == 404
