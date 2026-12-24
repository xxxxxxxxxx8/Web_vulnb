from markupsafe import Markup

from .. import store

name = 'Stored cross-site scripting'
feature = 'A comment box. Everyone who opens the page sees every comment.'
task = 'Leave a comment that runs JavaScript in the browser of the next visitor. Then open the page again, as they would.'
fields = {'name': 'alice', 'text': 'Nice lamp!'}
on_open = True
attack = {'name': 'mallory', 'text': '<img src=x onerror="alert(document.domain)">'}
why = (
    'The broken version drops the comment into the page as HTML. The fixed version escapes it first, '
    'so the browser prints the characters instead of obeying them.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/cross-site-scripting/stored',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html',
    'CWE-79': 'https://cwe.mitre.org/data/definitions/79.html',
}


def broken(form):
    if form:
        store.comments.append((form['name'], form['text']))
    return Markup(''.join(f'<p><b>{name}</b>: {text}</p>' for name, text in store.comments))


def fixed(form):
    if form:
        store.comments.append((form['name'], form['text']))
    line = Markup('<p><b>{}</b>: {}</p>')
    return Markup('').join(line.format(name, text) for name, text in store.comments)
