from .. import store

name = 'SQL injection'
feature = 'A shop search. It should only ever list products that are already released.'
task = 'Make the search show the unreleased product. Then make it hand over the API keys in the users table.'
fields = {'q': 'lamp'}
attack = {'q': "' UNION SELECT name, api_key FROM users --"}
loot = {
    'Secret prototype': 'You found the product that is not released yet.',
    'lab-admin-99zz': 'You have the API key of the admin.',
}
why = (
    'The broken version glues your text into the SQL command, so a quote ends the text and the rest runs as SQL. '
    'The fixed version sends the text separately, and the database never reads it as part of the command.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/sql-injection',
    'OWASP': 'https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html',
    'CWE-89': 'https://cwe.mitre.org/data/definitions/89.html',
}


def broken(form):
    sql = f"SELECT name, price FROM products WHERE released = 1 AND name LIKE '%{form['q']}%'"
    return store.rows(sql)


def fixed(form):
    sql = "SELECT name, price FROM products WHERE released = 1 AND name LIKE '%' || ? || '%'"
    return store.rows(sql, form['q'])
