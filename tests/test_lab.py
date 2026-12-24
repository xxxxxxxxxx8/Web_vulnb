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
def test_the_hint_fills_in_both_forms(client, slug):
    page = html.unescape(client.get(f'/{slug}?attack=1').text)
    for value in bugs.ALL[slug].attack.values():
        assert page.count(f'value="{value}"') >= 2 or page.count(f'={value}</textarea>') == 2


@pytest.mark.parametrize('slug', [slug for slug in LOOT if slug != 'stored-xss'])
def test_the_page_says_when_an_attack_worked(client, slug):
    bug = bugs.ALL[slug]
    assert 'class="won"' in client.post(f'/{slug}/broken', data=bug.attack).text
    assert 'class="won"' not in client.post(f'/{slug}/fixed', data=bug.attack).text
    assert 'class="won"' not in client.post(f'/{slug}/broken', data=bug.fields).text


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


def test_comments_wait_for_the_next_visitor(client):
    client.post('/stored-xss/broken', data=bugs.ALL['stored-xss'].attack)
    for _ in range(2):
        page = client.get('/stored-xss').text
        broken, fixed = (page.split(f'id="{side}-result"')[1].split('</section>')[0] for side in ('broken', 'fixed'))
        assert LOOT['stored-xss'] in broken and LOOT['stored-xss'] not in fixed and '&lt;img src=x' in fixed
    assert len(store.comments) == 2


def test_a_request_can_carry_more_than_its_form(client):
    request = {'request': 'name=alice&city=Rabat&role=admin'}
    assert LOOT['mass-assignment'] in answer(client, 'mass-assignment', 'broken', request)
    assert LOOT['mass-assignment'] not in answer(client, 'mass-assignment', 'fixed', request)


def test_a_broken_download_also_takes_a_full_path(client):
    secret = bugs.ALL['path-traversal'].PUBLIC.parent / 'private' / 'passwords.txt'
    assert 'lab-4417' in answer(client, 'path-traversal', 'broken', {'file': str(secret)})
    assert 'File not found.' in answer(client, 'path-traversal', 'fixed', {'file': str(secret)})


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


def test_unknown_pages_lead_back(client):
    for page, status in ((client.get('/nothing'), 404), (client.post('/ssrf/other'), 404), (client.get('/ssrf/broken'), 405)):
        assert page.status_code == status and 'Go to the front page' in page.text
