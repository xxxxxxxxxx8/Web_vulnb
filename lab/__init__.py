import inspect
import shlex

from flask import Flask, abort, redirect, render_template, request, url_for

from . import bugs, store


def create_app():
    app = Flask(__name__)
    app.config['TRUSTED_HOSTS'] = ['127.0.0.1', 'localhost']
    store.reset()

    @app.before_request
    def refuse_forms_from_other_sites():
        origin = request.headers.get('Origin')
        if request.method == 'POST' and origin not in (None, request.host_url.rstrip('/')):
            abort(403)

    @app.context_processor
    def shared():
        return {'bugs': bugs.ALL, 'source': inspect.getsource}

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.get('/<slug>')
    def show(slug):
        return lesson(slug)

    @app.post('/<slug>/<version>')
    def run(slug, version):
        if slug not in bugs.ALL or version not in ('broken', 'fixed'):
            abort(404)
        bug = bugs.ALL[slug]
        form = dict.fromkeys(bug.fields, '') | request.form.to_dict()
        return lesson(slug, version=version, form=form, result=getattr(bug, version)(form))

    @app.post('/reset')
    def reset():
        store.reset()
        return redirect(url_for('index'))

    def lesson(slug, **context):
        if slug not in bugs.ALL:
            abort(404)
        bug = bugs.ALL[slug]
        data = ' '.join('--data-urlencode ' + shlex.quote(f'{key}={value}') for key, value in bug.attack.items())
        command = f'curl {data} {url_for("run", slug=slug, version="broken", _external=True)}'
        return render_template('bug.html', slug=slug, bug=bug, command=command, **context)

    return app
