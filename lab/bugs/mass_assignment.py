from .. import store

name = 'Mass assignment'
feature = 'A profile form with two fields: name and city.'
task = 'Become an admin. The form has no field for that, so send one yourself with curl, Burp or the browser tools.'
fields = {'name': 'alice', 'city': 'Rabat'}
attack = {'name': 'alice', 'city': 'Rabat', 'role': 'admin'}
why = (
    'The broken version saves every field it receives, including ones the form never had. '
    'The fixed version copies only the fields a user is allowed to change.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/api-testing',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html',
}


def broken(form):
    store.profile.update(form)
    return [dict(store.profile)]


def fixed(form):
    store.profile.update(name=form['name'], city=form['city'])
    return [dict(store.profile)]
