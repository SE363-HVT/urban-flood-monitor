// Execute the dashboard's actual polling functions against a minimal in-memory DOM.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = fs.readFileSync('dashboard/index.html', 'utf8');
const code = html.slice(html.indexOf('const reviewPanel ='), html.indexOf('function formatModeLabel'));
const panel = {open:false, addEventListener: (event, fn) => panel.toggle = fn};
const list = {replaceChildren(...children) {this.items = children;}};
const els = {'review-panel':panel, 'review-count':{}, 'review-list':list};
const calls = [];
const payload = '<img onerror="invalid">';
const context = {
    document:{getElementById: id=>els[id], createElement: tag=>({tag})},
    lastEventsSignature:'', updateModeBadgeUI(){}, updateModeButtonUI(){},
    renderLiveMapAndFeed(events){calls.push(events.map(e=>e.id));},
    renderLeaderboard(){},
    fetch: async url=>({ok:true, json:async()=>url==='/api/review-events'
        ? {events:[{id:'pending',text:payload}]} : {mode:'live',review_count:1,events:[{id:'ok'}]}}),
};
vm.runInNewContext(code,context);
(async()=>{
    await context.fetchRealtimeEvents();
    assert.equal(els['review-count'].textContent,1);
    assert.equal(list.items,undefined);
    panel.open=true;
    await panel.toggle();
    assert.equal(list.items.length,1);
    assert.ok(list.items[0].textContent.includes(payload));
    assert.equal(list.items[0].innerHTML,undefined);
    assert.deepEqual(calls,[['ok']]);
    console.log('Confirmed map, closed panel, pending text escaping and separate review feed OK');
})().catch(err=>{console.error(err);process.exitCode=1;});
