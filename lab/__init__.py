import inspect
import shlex
from urllib.parse import parse_qsl, urlencode

from flask import Flask, abort, redirect, render_template, request, url_for

from . import bugs, store

SIDES = 'broken', 'fixed'


def create_app(in_tab=False):
    app = Flask(__name__)
    app.config['TRUSTED_HOSTS'] = ['127.0.0.1', 'localhost']
    app.config['IN_TAB'] = in_tab
    store.reset()

    @app.before_request
    def refuse_forms_from_other_sites():
        origin = request.headers.get('Origin')
        if request.method == 'POST' and origin not in (None, request.host_url.rstrip('/')):
            abort(403)

    @app.context_processor
    def shared():
        return {'bugs': bugs.ALL, 'source': inspect.getsource, 'encode': urlencode}

    @app.errorhandler(404)
    @app.errorhandler(405)
    def missing(error):
        return render_template('missing.html'), error.code

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.get('/<slug>')
    def show(slug):
        bug = find(slug)
        results = {side: getattr(bug, side)({}) for side in SIDES} if hasattr(bug, 'on_open') else {}
        return lesson(slug, results, bug.attack if 'attack' in request.args else {})

    @app.post('/<slug>/<version>')
    def run(slug, version):
        bug = find(slug)
        if version not in SIDES:
            abort(404)
        raw = request.form.get('request')
        sent = request.form.to_dict() if raw is None else dict(parse_qsl(raw, keep_blank_values=True))
        form = dict.fromkeys(bug.fields, '') | sent
        return lesson(slug, {version: getattr(bug, version)(form)}, form)

    @app.post('/reset')
    def reset():
        store.reset()
        return redirect(url_for('index'))

    def find(slug):
        return bugs.ALL.get(slug) or abort(404)

    def lesson(slug, results, form):
        bug = bugs.ALL[slug]
        data = ' '.join('--data-urlencode ' + shlex.quote(f'{key}={value}') for key, value in bug.attack.items())
        command = f'curl {data} {url_for("run", slug=slug, version="broken", _external=True)}'
        return render_template('bug.html', slug=slug, bug=bug, form=form, results=results, command=command)

    return app
