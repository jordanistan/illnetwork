// Browser validation for a local static export; no dependency installs or external navigation.
import { existsSync, mkdtempSync, readFileSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { createServer } from 'node:http';
import { spawn } from 'node:child_process';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import assert from 'node:assert/strict';

const root = resolve(process.argv[2] ?? '_illnetwork-review');
const output = resolve(process.argv[3] ?? '_illnetwork-screenshots');
const chrome = ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(existsSync);
if (!chrome) throw Error('Chrome/Chromium executable not available');
const allowed = {
  '/': ['index.html', 'text/html; charset=utf-8'],
  '/index.html': ['index.html', 'text/html; charset=utf-8'],
  '/reports/': ['reports/index.html', 'text/html; charset=utf-8'],
  '/reports/index.html': ['reports/index.html', 'text/html; charset=utf-8'],
  '/illnetwork-brand/site.css': ['illnetwork-brand/site.css', 'text/css; charset=utf-8'],
};
const csp = "default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; script-src 'none'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";
const server = createServer((req, res) => {
  const path = new URL(req.url, 'http://127.0.0.1').pathname;
  if (path === '/favicon.ico') { res.writeHead(204); res.end(); return; }
  if (!Object.hasOwn(allowed, path)) { res.writeHead(404); res.end(); return; }
  const [file, type] = allowed[path];
  res.writeHead(200, {'Content-Type': type, 'Content-Security-Policy': csp, 'X-Content-Type-Options': 'nosniff'});
  res.end(readFileSync(join(root, file)));
});
await new Promise((resolve, reject) => {server.once('error', reject);server.listen(0, '127.0.0.1', resolve);});
const origin = 'http://127.0.0.1:' + server.address().port;
const profile = mkdtempSync(join(tmpdir(), 'ill-landing-chrome-'));
const child = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', '--no-sandbox', '--disable-dev-shm-usage',
  '--disable-background-networking', '--no-first-run', '--no-default-browser-check',
  '--user-data-dir=' + profile, 'about:blank'], {stdio: 'ignore'});
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
let socket;
try {
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 120 && !existsSync(portFile); i++) {
    if (child.exitCode != null) throw Error('Chrome exited before startup');
    await delay(100);
  }
  const port = Number(readFileSync(portFile, 'utf8').split('\n')[0]);
  assert(Number.isInteger(port) && port > 0 && port < 65536);
  const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
  const target = pages.find(page => page.type === 'page');
  assert(target);
  const wsUrl = new URL(target.webSocketDebuggerUrl);
  assert.equal(wsUrl.hostname, '127.0.0.1');
  assert.equal(Number(wsUrl.port), port);
  socket = new WebSocket(wsUrl.toString());
  await new Promise((resolve, reject) => { socket.addEventListener('open', resolve, {once:true}); socket.addEventListener('error', reject, {once:true}); });
  let id = 0;
  const pending = new Map();
  const errors = [], external = [];
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const {resolve, reject, timeout} = pending.get(message.id);
      clearTimeout(timeout);
      pending.delete(message.id);
      if (message.error) reject(Error(message.error.message));
      else resolve(message.result);
    } else if (message.method === 'Runtime.exceptionThrown') errors.push('page exception');
    else if (message.method === 'Log.entryAdded' && message.params.entry.level === 'error') errors.push(message.params.entry.text);
    else if (message.method === 'Network.requestWillBeSent' && !message.params.request.url.startsWith(origin + '/')) external.push(message.params.request.url);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const n = ++id;
    const timeout = setTimeout(() => {pending.delete(n); reject(Error('CDP command timed out: ' + method));}, 8000);
    pending.set(n, {resolve, reject, timeout});
    socket.send(JSON.stringify({id:n, method, params}));
  });
  const evaluate = async expression => {
    const result = await send('Runtime.evaluate', {expression, returnByValue:true});
    if (result.exceptionDetails) throw Error('Browser evaluation failed');
    return result.result.value;
  };
  async function navigate(path) {
    await send('Page.navigate', {url:origin + path});
    for (let i = 0; i < 80; i++) {
      try {
        if (await evaluate('document.readyState === "complete" && location.pathname === ' + JSON.stringify(path))) return;
      } catch {}
      await delay(100);
    }
    throw Error('Page load timed out');
  }
  await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable');
  await send('Emulation.setEmulatedMedia', {features:[{name:'prefers-reduced-motion',value:'reduce'}]});
  mkdirSync(output, {recursive:true});
  for (const [width,height] of [[1440,1000],[390,844],[320,780]]) {
    await send('Emulation.setDeviceMetricsOverride', {width,height,deviceScaleFactor:1,mobile:false});
    await navigate('/');
    await delay(150);
    const metrics = await evaluate('({scroll:document.documentElement.scrollWidth, viewport:innerWidth, title:document.querySelector("h1")?.textContent, links:document.querySelectorAll("a").length})');
    assert(metrics.scroll <= metrics.viewport, 'horizontal overflow at ' + width);
    assert(metrics.title.includes('SHIP CODE.'));
    assert(metrics.links >= 11);
    const aboveFold = await send('Page.captureScreenshot', {format:'png'});
    writeFileSync(join(output, width + '-hero.png'), Buffer.from(aboveFold.data, 'base64'));
    if (width !== 320) {
      const layout = await send('Page.getLayoutMetrics');
      const full = await send('Page.captureScreenshot', {format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width,height:Math.ceil(layout.cssContentSize.height),scale:1}});
      writeFileSync(join(output,width + '-full.png'), Buffer.from(full.data,'base64'));
    }
    await send('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    assert(await evaluate('document.activeElement.classList.contains("skip")'), 'skip link focus at ' + width);
    await send('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    await delay(100);
    assert(await evaluate('document.activeElement.id === "main"'), 'skip link target at ' + width);
    const fragments = await evaluate('Array.from(new Set(Array.from(document.querySelectorAll("a[href^=\\\"#\\\"]"), a => a.getAttribute("href"))))');
    for (const fragment of fragments) {
      assert(await evaluate('((fragment) => { const link = Array.from(document.querySelectorAll("a")).find(a => a.getAttribute("href") === fragment); link.click(); return location.hash === fragment && Boolean(document.getElementById(fragment.slice(1))); })(' + JSON.stringify(fragment) + ')'), 'broken fragment ' + fragment);
    }
    assert(await evaluate('document.querySelector("details summary").click(); document.querySelector("details").open'));
    await navigate('/reports/');
    assert(await evaluate('document.title.includes("Reports")'));
    assert(await evaluate('document.documentElement.scrollWidth <= innerWidth'), 'legacy reports overflow at ' + width);
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
    console.log(width + 'px: layout, no external requests/errors, keyboard skip, all fragment links, FAQ and legacy reports passed');
  }
} finally {
  socket?.close();
  child.kill();
  await new Promise(resolve => {if(child.exitCode != null) resolve();else {child.once('exit',resolve);setTimeout(resolve,1000).unref();}});
  server.close();
  rmSync(profile, {recursive:true,force:true});
}

