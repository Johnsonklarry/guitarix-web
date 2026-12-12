const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const root = process.cwd();
const html = fs.readFileSync(root + '/templates/index.html', 'utf8');
assert(/<section class="live" id="live"[\s\S]*?<p class="alert live__offline" id="live-offline" hidden role="status" aria-live="polite">/.test(html),
  'accessible offline status is inside Live mode');

const source = fs.readFileSync(root + '/static/app.js', 'utf8');
const start = source.indexOf('function renderLinkState() {');
const end = source.indexOf('function renderReadout()', start);
assert(start >= 0 && end > start, 'production renderLinkState is present');
const code = source.slice(start, end);
function node() {
  return { hidden: true, textContent: '', classList: { toggle() {} } };
}
const elements = {
  pilot: node(), offline: node(), offlineText: node(), liveOffline: node(), liveOfflineText: node(), link: node(),
};
const ctx = {
  els: elements, linked: false, online: false, state: { engine: '192.0.2.1' },
  document: { body: node() }, lockControls() {}, renderReadout() {},
};
vm.runInNewContext(code, ctx);

ctx.linked = false; ctx.online = true; ctx.renderLinkState();
assert.strictEqual(elements.liveOffline.hidden, false);
assert.strictEqual(elements.liveOfflineText.textContent, elements.offlineText.textContent);
assert.match(elements.liveOfflineText.textContent, /Lost the connection to the web app/);

ctx.linked = true; ctx.online = false; ctx.renderLinkState();
assert.strictEqual(elements.liveOffline.hidden, false);
assert.match(elements.liveOfflineText.textContent, /can.t reach guitarix at 192\.0\.2\.1/);

ctx.linked = true; ctx.online = true; ctx.renderLinkState();
assert.strictEqual(elements.liveOffline.hidden, true);
assert.strictEqual(elements.liveOfflineText.textContent, '');
console.log('Live connection status behavior tests passed');
