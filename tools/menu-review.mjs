// Exercise real controls and capture both layouts without altering a player's save.
import assert from 'node:assert/strict';
import {p, close} from './play.mjs';
const errors = [];
p.on('pageerror', e => errors.push(e.message));
const capture = name => p.screenshot({path:name + '.png',timeout:120000});
try {
  await p.waitForFunction(() => window.G?.ready, null, {timeout:280000});
  await p.evaluate(() => draw());
  await capture('title');
  await p.evaluate(() => {
    document.querySelector('#play').click();
    run(1);
    G.ui.open('pause');
  });
  await p.waitForTimeout(900);
  await capture('jobs');
  await p.setViewportSize({width:390,height:844});
  await p.evaluate(() => G.ui.setMode('touch'));
  await capture('phone-jobs');
  assert.equal(await p.locator('#tabs button').count(),8);
  assert.ok(await p.locator('#tabs').evaluate(e => e.scrollWidth <= e.clientWidth));
  await p.locator('[data-t=settings]').click();
  await capture('phone-settings');
  const sound = p.locator('#o-vol');
  await sound.evaluate(e => { e.value = '.35'; e.dispatchEvent(new Event('input',{bubbles:true})); });
  assert.equal(await sound.getAttribute('aria-valuetext'),'35%');
  assert.equal(await p.evaluate(() => G.opt.vol),.35);
  await p.evaluate(() => { G.money = 1e7; });
  await p.locator('[data-t=garage]').click();
  const purchase = await p.evaluate(() => {
    const body = document.querySelector('#pbody');
    const button = [...body.querySelectorAll('[data-b]:enabled')].at(-1);
    button.scrollIntoView({block:'center'});
    button.focus();
    document.body.classList.add('nav');
    const top = body.scrollTop, key = button.dataset.b;
    button.click();
    return {top, after:body.scrollTop, owned:G.own.includes(key),
      focused:document.activeElement.dataset.v === key};
  });
  assert.ok(purchase.top > 0 && Math.abs(purchase.top - purchase.after) < 2, JSON.stringify(purchase));
  assert.ok(purchase.owned && purchase.focused, JSON.stringify(purchase));
  assert.match(await p.locator('.section-head span').innerText(),/\$/);
  await p.locator('#resume').click();
  assert.ok(await p.locator('#panel').isHidden());
  assert.deepEqual(errors,[]);
  console.log('PASS menus');
} finally {
  await close();
}
