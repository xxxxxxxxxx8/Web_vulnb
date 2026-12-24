#!/bin/sh
# Packs the lab for the browser into site/. It is the same Python code, run by Pyodide.
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

python3 -m pip install --quiet --no-compile --no-warn-conflicts --target "$work" -r requirements.txt
find "$work" -name '*.so' -delete
rm -rf "$work/bin"
cp -r lab web/browser.py "$work"

mkdir -p site
cp -r lab/static web/index.html web/style.css web/page.js web/worker.js web/preview.png site
PYTHONPATH="$work" python3 -c 'import browser, json; print(json.dumps(browser.pages()))' > site/pages.json

# Compiled files save about a second at the start. They only fit the Python version that made them, so the sources stay.
python3 -m compileall -q --invalidation-mode unchecked-hash "$work"
rm -f site/app.zip site/first.html
(cd "$work" && python3 -m zipfile -c "$OLDPWD/site/app.zip" ./*)
echo "Done. Try it with: python3 -m http.server --directory site"
