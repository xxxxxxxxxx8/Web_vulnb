from .. import store

name = 'Mass assignment'
feature = 'A profile form with two fields: name and city.'
task = 'Become an admin. The form has no field for that, but a request can carry more than its form.'
fields = {'name': 'alice', 'city': 'Rabat'}
attack = {'name': 'alice', 'city': 'Rabat', 'role': 'admin'}
raw_request = True
loot = {"'role': 'admin'": 'You are an admin now.'}
why = (
    'The broken version saves every field it receives, including ones the form never had. '
    'The fixed version copies only the fields a user is allowed to change.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/api-testing#mass-assignment-vulnerabilities',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html',
    'CWE-915': 'https://cwe.mitre.org/data/definitions/915.html',
}


def broken(form):
    profile = store.load_profile()
    profile.update(form)
    return [profile]


def fixed(form):
    profile = store.load_profile()
    profile.update(name=form['name'], city=form['city'])
    return [profile]
