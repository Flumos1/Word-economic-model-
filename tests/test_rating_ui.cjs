const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const dir = path.resolve(__dirname, '../site/rating');
const html = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
const snapshot = JSON.parse(fs.readFileSync(path.join(dir, 'rating-data.json'), 'utf8'));
const script = html.split('<script>').pop().split('</script>')[0];
new vm.Script(script); // Syntax-check the full page before testing its calculation functions.
const resources = [...html.matchAll(/class="resource" data-key="(\w+)"[^>]*value="(\d+)"/g)]
    .map(([, key, value]) => ({dataset: {key}, value}));
assert.deepEqual(resources.map(x => x.dataset.key).sort(), ['gdp_nominal', 'gdp_ppp', 'population', 'trade']);
const elements = new Map();
const document = {
    querySelector(key) {
        if (!elements.has(key)) elements.set(key, {style: {}, value: ''});
        return elements.get(key);
    },
    querySelectorAll(key) {
        if (key === '.resource') return resources;
        if (key === 'input[data-part="A"]') return [{dataset: {iso: 'CHN'}, value: '100'}];
        if (key === 'input[data-part="B"]') return [{dataset: {iso: 'USA'}, value: '100'}];
        return [];
    },
};
const ctx = vm.createContext({document, snapshot});
vm.runInContext(script.split("fetch('rating-data.json')")[0] + '\ndata=snapshot;podium();', ctx);
const podium = document.querySelector('#podium').innerHTML;
const top = [...snapshot.countries].sort((a,b) => a.economic_rank - b.economic_rank).slice(0,3);
assert.deepEqual([...podium.matchAll(/— ([A-Z]{3})<\/span>/g)].map(m => m[1]), top.map(c => c.iso3));
const values = iso => snapshot.countries.find(c => c.iso3 === iso).economic_values;
for (const key of [...resources.map(r => r.dataset.key), null]) {
    for (const slider of resources) slider.value = slider.dataset.key === key ? '100' : '0';
    vm.runInContext('calcCoalition()', ctx);
    const a = document.querySelector('#scoreA').textContent;
    const b = document.querySelector('#scoreB').textContent;
    if (key) {
        const expected = 100 * values('CHN')[key] / (values('CHN')[key] + values('USA')[key]);
        assert.equal(a, expected.toFixed(1));
        assert.equal(b, (100 - expected).toFixed(1));
    } else {
        assert.equal(a, '—');
        assert.equal(b, '—');
        assert.equal(document.querySelector('#advantage').textContent, '—');
    }
}
console.log('EPI podium, four independent resource controls and zero total passed');
