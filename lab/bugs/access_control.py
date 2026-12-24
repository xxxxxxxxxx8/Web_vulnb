from .. import store

name = 'Broken access control (IDOR)'
feature = 'You are logged in as alice. This page shows one of your invoices.'
task = "Read bob's invoice."
fields = {'id': '1001'}
attack = {'id': '1002'}
loot = {'bob': 'You are alice, and this invoice belongs to bob.'}
why = (
    'The broken version checks that the invoice exists, but never asks whose it is. The fixed version makes the '
    'owner part of the question, so an invoice that is not yours looks the same as one that does not exist.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/access-control/idor',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html',
    'CWE-639': 'https://cwe.mitre.org/data/definitions/639.html',
}


def broken(form):
    return store.rows('SELECT id, owner, item, total FROM invoices WHERE id = ?', form['id'])


def fixed(form):
    sql = 'SELECT id, owner, item, total FROM invoices WHERE id = ? AND owner = ?'
    return store.rows(sql, form['id'], store.CURRENT_USER)
