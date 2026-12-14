// K2 ☰ 메뉴 — Edge 헤드리스를 DevTools 프로토콜로 움직여, 유저가 보는 결과(☰가 보이는지, 메뉴가 열렸는지, 보이는 링크)만 돌려준다.
// 쓰는 법: node k02_menu_toggle.mjs <사이트 주소> <msedge.exe 경로>
// 출력: JSON 한 줄 { narrow: { initial, afterFirstClick, afterSecondClick }, wide }
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [, , siteUrl, edgePath] = process.argv;
if (!siteUrl || !edgePath) {
  console.error('usage: node k02_menu_toggle.mjs <url> <msedge.exe>');
  process.exit(2);
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function waitFor(check, what, ms = 20000) {
  const end = Date.now() + ms;
  let last;
  while (Date.now() < end) {
    try {
      const value = await check();
      if (value) return value;
    } catch (error) {
      last = error;
    }
    await sleep(100);
  }
  throw new Error(`timeout: ${what}${last ? ` (${last.message})` : ''}`);
}

const profile = mkdtempSync(join(tmpdir(), 'bakery-k2-'));
const edge = spawn(edgePath, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
  '--window-size=1280,900', 'about:blank',
], { stdio: 'ignore' });

let socket;
let nextId = 0;
const pending = new Map();

function send(method, params = {}) {
  const id = ++nextId;
  socket.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
  });
}

async function evaluate(expression) {
  const reply = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (reply.exceptionDetails) throw new Error(JSON.stringify(reply.exceptionDetails));
  return reply.result.value;
}

// 유저가 보는 결과만 읽는다: 접근성 이름으로 ☰ 단추와 주 메뉴를 찾는다.
const READ_STATE = `(() => {
  const button = document.querySelector('button[aria-label="Mobile menu"]');
  const nav = document.querySelector('nav[aria-label="Primary site navigation"]');
  const visible = (el) => {
    if (!el) return false;
    const box = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    return box.width > 0 && box.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
  };
  const links = nav ? [...nav.querySelectorAll('a')].filter(visible).map((a) => a.textContent.trim()).filter(Boolean) : [];
  const box = button ? button.getBoundingClientRect() : null;
  return {
    toggleVisible: visible(button),
    menuOpen: visible(nav) && links.length > 0,
    links,
    center: box ? { x: box.x + box.width / 2, y: box.y + box.height / 2 } : null,
  };
})()`;

async function openAt(width) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: siteUrl });
  await waitFor(async () => (await evaluate('document.readyState')) === 'complete', `load ${siteUrl}`);
  await sleep(300);
}

async function readState() {
  const state = await evaluate(READ_STATE);
  return state;
}

async function clickToggle(state) {
  if (!state.center) throw new Error('☰ 단추가 없다');
  const { x, y } = state.center;
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
  await sleep(1000); // 메뉴가 열리고 닫히는 움직임이 끝날 때까지
}

function strip(state) {
  const { center, ...rest } = state;
  return rest;
}

let exitCode = 0;
try {
  const portFile = join(profile, 'DevToolsActivePort');
  const port = await waitFor(() => existsSync(portFile) && readFileSync(portFile, 'utf8').split('\n')[0].trim(), 'Edge DevTools port');
  const target = await waitFor(async () => {
    const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    return list.find((t) => t.type === 'page');
  }, 'Edge page target');

  socket = new WebSocket(target.webSocketDebuggerUrl);
  socket.addEventListener('message', (event) => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(JSON.stringify(message.error)));
      else resolve(message.result);
    }
  });
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', () => reject(new Error('DevTools socket error')), { once: true });
  });
  await send('Page.enable');
  await send('Runtime.enable');

  await openAt(385);
  const initial = await readState();
  await clickToggle(initial);
  const afterFirstClick = await readState();
  await clickToggle(afterFirstClick);
  const afterSecondClick = await readState();

  await openAt(1280);
  const wide = await readState();

  console.log(JSON.stringify({
    narrow: { initial: strip(initial), afterFirstClick: strip(afterFirstClick), afterSecondClick: strip(afterSecondClick) },
    wide: strip(wide),
  }));
} catch (error) {
  console.error(error.stack || String(error));
  exitCode = 1;
} finally {
  try { socket?.close(); } catch {}
  edge.kill();
  await sleep(500);
  try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}
}
process.exit(exitCode);
