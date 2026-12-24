# Web bug lab

Six small web features, each written twice: once with a classic security hole, once without. Break the first version, throw the same attack at the second, then read both functions side by side to see which line made the difference.

**[Open the lab in your browser](https://xxxxxxxxxx8.github.io/Web_vulnb/)**. Nothing to install: it runs inside your own tab, with no server to hurt.

![The SQL injection page. The broken search has just handed over the API keys of two users.](docs/sql-injection.png)

| Bug | The feature | What you walk away with | Read more |
| --- | --- | --- | --- |
| SQL injection | Shop search | An unreleased product, then every API key in the database | [PortSwigger](https://portswigger.net/web-security/sql-injection), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) |
| Stored cross-site scripting | Comments | Your JavaScript in the next visitor's browser | [PortSwigger](https://portswigger.net/web-security/cross-site-scripting/stored), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) |
| Broken access control (IDOR) | Invoices | Somebody else's invoice | [PortSwigger](https://portswigger.net/web-security/access-control/idor), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html) |
| Path traversal | File download | The password file next door | [PortSwigger](https://portswigger.net/web-security/file-path-traversal), [OWASP](https://community.owasp.org/attacks/Path_Traversal) |
| Server-side request forgery | Link preview | A key from a service only the server can reach | [PortSwigger](https://portswigger.net/web-security/ssrf), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) |
| Mass assignment | Profile form | An admin account | [PortSwigger](https://portswigger.net/web-security/api-testing#mass-assignment-vulnerabilities), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html) |

![The home page of the lab, with its six bugs.](docs/home.png)

Stuck? Every page has a working attack hidden behind a click, an explanation of the fix, and the CWE number of the weakness.

## Run your own copy

The browser version is the quickest way in. A copy of your own can also be attacked with curl and Burp. You need Python 3.10 or newer.

```sh
git clone https://github.com/xxxxxxxxxx8/Web_vulnb.git
cd Web_vulnb
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/flask --app lab run
```

Open http://127.0.0.1:5000 and start with SQL injection.

The holes are real. The broken download page can read any file your account can read, so if that bothers you, run it in Docker instead:

```sh
docker build -t web-bug-lab .
docker run --rm -p 127.0.0.1:5000:5000 web-bug-lab
```

Either way it only answers on your own machine and ignores requests from other websites. Please don't put it on a public server.

## Add your own bug

Each bug is one file in [`lab/bugs`](lab/bugs) with two functions, `broken` and `fixed`, and a few lines of text for the page. `loot` holds what only a successful attack can bring back, so the page can say that it worked. Copy a file, change it, and add it to the list in [`lab/bugs/__init__.py`](lab/bugs/__init__.py).

The tests fire every attack at both versions. It has to work on the broken one and fail on the fixed one:

```sh
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## The browser version

It is the same lab. [Pyodide](https://pyodide.org/), a Python that runs in the browser, answers every request inside the tab. All pages are drawn once when the site is built, so you can read while Python is still loading. A tab has no network of its own to attack, so [`web/browser.py`](web/browser.py) makes up a small one for the request forgery page. Whatever you inject stays in a sandboxed frame that can't touch the rest of the page.

To build it and try it on your own machine:

```sh
web/build.sh
python3 -m http.server --directory site
```

`web/publish.sh` puts the result on GitHub Pages.

Practise here, and only test other systems when you have permission.
