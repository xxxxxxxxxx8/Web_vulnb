const holder = document.querySelector('#app');
const address = document.querySelector('#address');
const state = document.querySelector('#state');
const toast = document.querySelector('#toast');
const restart = document.querySelector('#restart');
const site = new URL('.', location.href).href;
const python = new Worker('worker.js', { type: 'module' });
const waiting = new Map();
// These pages were drawn when the site was built, so visitors can read before Python is ready.
const pages = fetch('pages.json').then(reply => reply.json()).catch(() => ({}));
let current = location.hash.slice(1) || '/';
let ready = false;
let count = 0;

// Runs inside the app's own frame. The frame has no origin, so messages are its only way out.
function bridge(here, anchor, focus) {
  const tell = message => parent.postMessage(message, '*');
  // A frame without an origin ignores javascript: links. On a page from a real server they run, so they run here too.
  const follow = (event, link, send) => {
    const url = new URL(link ?? '', here);
    const script = url.protocol === 'javascript:';
    if (!script && url.origin !== new URL(here).origin) return false;
    event.preventDefault();
    script ? (0, eval)(decodeURIComponent(url.href.slice(11))) : send(url.pathname + url.search + url.hash);
    return true;
  };
  addEventListener('click', event => {
    const link = event.target.closest?.('a[href]');
    if (!link || event.defaultPrevented) return;
    if (!follow(event, link.getAttribute('href'), path => tell({ method: 'GET', path }))) link.target = '_blank';
  });
  addEventListener('submit', event => {
    if (event.defaultPrevented) return;
    const form = event.target;
    const fields = new URLSearchParams(new FormData(form, event.submitter)).toString();
    const post = form.getAttribute('method')?.toLowerCase() === 'post';
    follow(event, event.submitter?.getAttribute('formaction') ?? form.getAttribute('action'), path =>
      tell(post ? { method: 'POST', path, body: fields } : { method: 'GET', path: `${path.split(/[?#]/)[0]}?${fields}` }));
  });
  for (const name of ['alert', 'confirm', 'prompt', 'print']) {
    window[name] = (text = '') => tell({ popup: name, text: String(text) });
  }
  // A frame without an origin may not even ask for these two, so scripts get what they would see on a real server.
  Object.defineProperty(document, 'domain', { value: '127.0.0.1' });
  Object.defineProperty(document, 'cookie', { get: () => '', set() {} });

  // A quick page can finish loading before its frame has a size, and until then there is nothing to scroll.
  const jump = () => document.getElementById(anchor)?.scrollIntoView({ block: 'nearest' });
  addEventListener('load', () => (innerHeight ? jump() : addEventListener('resize', jump, { once: true })));

  // Keyboard users go on where the answer is, not at the top of the page.
  if (focus) addEventListener('focus', () => {
    const place = document.getElementById(anchor);
    const target = place ?? document.querySelector('[aria-invalid="true"]') ?? document.querySelector('h1');
    if (!target || document.activeElement !== document.body) return;
    if (target.tabIndex < 0) target.tabIndex = -1;
    target.focus({ preventScroll: Boolean(place) });
  }, { once: true });
}

function ask(method, path, body) {
  const id = ++count;
  python.postMessage({ id, method, path, body });
  return new Promise((resolve, reject) => waiting.set(id, { resolve, reject }));
}

// The new page loads out of sight and then replaces the old one, so nothing flickers.
function show(html, path, anchor) {
  const old = [...holder.children];
  const settings = [address.dataset.host + path, anchor, old.length > 0].map(value => JSON.stringify(value).replaceAll('<', '\\u003c'));
  const script = `<script>(${bridge})(${settings})</script>`;
  const page = html.replaceAll(/(href|src)="\/static\//g, `$1="${site}static/`);
  const next = document.createElement('iframe');
  next.title = holder.dataset.title;
  next.sandbox = 'allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox';
  next.srcdoc = page.includes('<head>') ? page.replace('<head>', () => `<head>${script}`) : page + script;
  next.className = 'next';
  next.addEventListener('load', () => {
    old.forEach(frame => frame.remove());
    next.className = '';
    if (old.length) next.focus();
  }, { once: true });
  holder.append(next);
}

function save(name, text) {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([text]));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function say(title, text) {
  toast.querySelector('strong').textContent = title;
  toast.querySelector('p').textContent = text;
  toast.hidden = false;
}

async function visit(method, target, body = '', remember = true) {
  const url = new URL(target, address.dataset.host + current);
  const path = url.pathname + url.search;
  const html = method === 'GET' && !ready && (await pages)[path];
  let reply = { method, path, html };
  if (!html) {
    holder.ariaBusy = 'true';
    if (!ready) state.textContent = state.dataset.wait;
    try {
      reply = await ask(method, path, body);
    } catch (error) {
      return say('That request failed', error);
    } finally {
      holder.ariaBusy = String(waiting.size > 0);
    }
  }
  if (reply.file) return save(reply.file, reply.text);
  toast.hidden = true;
  if (reply.note) say('Demo account', reply.note);
  address.textContent = address.dataset.host + reply.path;
  if (reply.method === 'GET') {
    if (remember && reply.path !== current) history.pushState(null, '', `#${reply.path}`);
    current = reply.path;
  }
  document.title = new DOMParser().parseFromString(reply.html, 'text/html').title;
  show(reply.html, reply.path, url.hash.slice(1));
}

addEventListener('message', ({ data, source }) => {
  if (![...holder.children].some(frame => frame.contentWindow === source)) return;
  if (data.popup) say(`${data.popup}() ran${data.text && `: ${data.text}`}`, toast.dataset.popup);
  else visit(data.method, data.path, data.body);
});

addEventListener('popstate', () => visit('GET', location.hash.slice(1) || '/', '', false));
toast.querySelector('button').addEventListener('click', () => { toast.hidden = true; });
restart.addEventListener('click', () => {
  if (ready && restart.dataset.path) return visit('POST', restart.dataset.path);
  history.replaceState(null, '', location.pathname);
  location.reload();
});

python.addEventListener('message', ({ data }) => {
  if (data.id) {
    const { resolve, reject } = waiting.get(data.id);
    waiting.delete(data.id);
    data.error ? reject(data.error) : resolve(data.reply);
  } else if (data.started) {
    ready = state.hidden = true;
    document.documentElement.dataset.ready = '';
  } else {
    state.textContent = `Python could not start in this browser, so you can read but not send anything. ${data.failed}`;
  }
});

python.addEventListener('error', () => {
  state.textContent = 'Python could not be downloaded. Check your connection, then reload the page.';
});

visit('GET', current, '', false);
