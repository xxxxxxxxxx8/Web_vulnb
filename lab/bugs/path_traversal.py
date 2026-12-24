from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / 'files' / 'public'

name = 'Path traversal'
feature = 'A download page for public documents: rates.txt and terms.txt.'
task = 'Read private/passwords.txt, which sits next to the public folder.'
fields = {'file': 'rates.txt'}
attack = {'file': '../private/passwords.txt'}
why = (
    'The broken version trusts the file name, and ../ climbs out of the folder. The fixed version works out where '
    'the file really is and refuses anything outside the public folder.'
)
links = {
    'PortSwigger': 'https://portswigger.net/web-security/file-path-traversal',
    'OWASP': 'https://owasp.org/www-community/attacks/Path_Traversal',
}


def broken(form):
    return read(PUBLIC / form['file'])


def fixed(form):
    try:
        path = (PUBLIC / form['file']).resolve()
    except ValueError:
        return 'File not found.'
    if not path.is_relative_to(PUBLIC):
        return 'File not found.'
    return read(path)


def read(path):
    try:
        with open(path, 'rb') as file:
            return file.read(4000).decode(errors='replace')
    except (OSError, ValueError):
        return 'File not found.'
