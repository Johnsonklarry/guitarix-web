const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const source = fs.readFileSync('static/app.js', 'utf8');
const start = source.indexOf('function setLive(on) {');
const end = source.indexOf("document.getElementById('btn-live')", start);
assert(start >= 0 && end > start, 'live wake-lock code is present');
const code = source.slice(start, end);

function element() {
  return {
    hidden: true, attrs: {}, listeners: {}, classes: new Set(), textContent: '',
    classList: { toggle(name, on) { on ? this.owner.classes.add(name) : this.owner.classes.delete(name); } },
    setAttribute(name, value) { this.attrs[name] = value; },
    addEventListener(name, callback) { this.listeners[name] = callback; },
  };
}
const listeners = {};
const root = element();
const wakeBtn = element(); wakeBtn.classList.owner = wakeBtn;
const wakeSub = element();
const bodyClasses = new Set();
const locks = [];
let requestImpl = () => Promise.resolve(makeLock());
function makeLock() {
  const lock = { released: false, listeners: {}, addEventListener(n, f) { this.listeners[n] = f; },
    release() { this.released = true; return Promise.resolve(); } };
  locks.push(lock); return lock;
}
const ctx = {
  lv: { on: false, wakeEnabled: true, wake: null, wakePending: false, wakeToken: 0,
    root, wakeBtn, wakeSub, gridSig: '', pickSig: '' },
  document: { visibilityState: 'visible', body: { classList: { toggle(n, on) { on ? bodyClasses.add(n) : bodyClasses.delete(n); } } },
    addEventListener(n, f) { listeners[n] = f; } },
  navigator: { wakeLock: { request() { return requestImpl(); } } },
  window: { isSecureContext: true },
  localStorage: { setItem() {} }, renderLive() {},
};
vm.runInNewContext(code, ctx);

(async () => {
  ctx.setLive(true);
  await Promise.resolve(); await Promise.resolve();
  assert.strictEqual(ctx.lv.wake, locks[0], 'Live mode acquires a screen lock by default');
  assert.strictEqual(wakeBtn.attrs['aria-pressed'], 'true');

  wakeBtn.listeners.click();
  assert.strictEqual(ctx.lv.wakeEnabled, false, 'toggle disables wake lock');
  assert.strictEqual(locks[0].released, true, 'disabling releases acquired lock');

  wakeBtn.listeners.click();
  await Promise.resolve(); await Promise.resolve();
  assert.strictEqual(ctx.lv.wakeEnabled, true);
  assert.ok(ctx.lv.wake, 'reenabling requests a lock');
  const second = ctx.lv.wake;
  ctx.document.visibilityState = 'hidden'; listeners.visibilitychange();
  assert.strictEqual(second.released, true, 'hidden page releases lock');
  ctx.document.visibilityState = 'visible'; listeners.visibilitychange();
  await Promise.resolve(); await Promise.resolve();
  assert.ok(ctx.lv.wake, 'visible page reacquires lock while Live is active');
  const third = ctx.lv.wake;
  ctx.setLive(false);
  assert.strictEqual(third.released, true, 'leaving Live releases lock');

  let resolvePending;
  requestImpl = () => new Promise(resolve => { resolvePending = resolve; });
  ctx.setLive(true);
  ctx.setLive(false);
  const late = makeLock(); resolvePending(late);
  await Promise.resolve(); await Promise.resolve();
  assert.strictEqual(late.released, true, 'late lock is released if Live exited before acquisition');
  assert.strictEqual(ctx.lv.wake, null);

  ctx.navigator.wakeLock = null;
  ctx.setLive(true);
  assert.strictEqual(wakeSub.textContent, 'Unavailable', 'unsupported browsers show a clear state');
  console.log('Wake Lock behavior tests passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
