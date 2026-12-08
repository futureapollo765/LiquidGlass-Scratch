#!/usr/bin/env node
/** Check exact capsule clipping, undistorted glyphs and the opaque row substrate. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const crypto = require('node:crypto');
const H = require('./vm_harness.cjs');

const [file, output] = process.argv.slice(2);
if (!output) throw Error('Usage: node tools/test_lens_ink.cjs Studio.sb3 report.json');
const report = {sha256: crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'), runs: []};
const near = (a, b) => assert.ok(Math.abs(a - b) < .0001, 'Expected ' + b + ', received ' + a);

async function compare(compiler) {
    const vm = await H.loadProject(file, {compiler});
    vm.setCompilerOptions({enabled: compiler});
    const target = vm.runtime.targets.find(t => t.getName() === 'Liquid Glass');
    const vars = new Map(Object.values(target.variables).map(v => [v.name, v]));
    const get = k => vars.get(k).value;
    const set = (k, value) => { vars.get(k).value = value; };
    const assign = values => { for (const [k, v] of Object.entries(values)) set(k, v); };
    const run = {compiler, samples: 0, poses: []};
    const ops = [];
    vm.runtime.renderer = {
        createPenSkin: () => 1, createDrawable: () => 2, updateDrawableSkinId() {}, draw() {},
        pick: () => -1, penClear() {}, penPoint() {}, penLine() {},
        penStamp() {
            const name = target.sprite.costumes[target.currentCostume].name;
            const [x, y] = H.inkStampCenter(target);
            ops.push({name, x, y, size: target.size, tone: target.effects.brightness});
        }
    };
    const call = (code, ...args) => H.invoke(vm, 'Liquid Glass', code, args, {maxMilliseconds: 90000});
    try {
        call('LG initialize');
        assign({'UI art id': 1, 'UI view': 1, 'UI draw layer': 0, 'UI ink opacity': 1,
            'UI cx': 0, 'UI cy': 0, 'UI ink scale x': 1, 'UI ink scale y': 1, 'UI lens ink': 1,
            'UI ink radius': 25, 'UI ink half': 50, 'UI ink spine': 25, 'UI ink zoom': .16,
            'UI ink inverse': .16/1.16, 'UI lens tone': -22});
        for (const x of [-90, -50, 0, 60, 120]) {
            ops.length = 0;
            set('UI selection x', x);
            call('UI text %s x %s y %s width %s align %s', 'Hello', 0, 0, 90, 'center');
            const tiles = ops.filter(o => o.name.startsWith('UI ink sample '));
            if (x === 0) {
                assert.equal(ops.length, 5);
                for (const op of ops) near(op.size, 116);
            } else if (Math.abs(x) >= 90) {
                assert.equal(ops.length, 5);
                assert.ok(ops.every(o => o.size === 100 && o.tone === 0));
            } else {
                assert.ok(tiles.some(o => o.tone === 0) && tiles.some(o => o.tone === -22),
                    'A partially covered glyph must retain ink on both sides of the optical edge');
            }
            for (const o of tiles) {
                const dx = Math.max(Math.abs(o.x - x) - 25, 0);
                assert.equal(o.tone, Math.hypot(dx, o.y) < 25 ? -22 : 0, 'Ink escaped the curved rim');
            }
            run.poses.push({x, stamps: ops.length - tiles.length, pixels: tiles.length});
            assert.equal(get('UI ink scale x'), 1);
            assert.equal(get('UI ink scale y'), 1);
            assert.equal(target.effects.brightness, 0);
        }
        // The native sample grid is three times the stage resolution.
        assign({'UI selection x': 0, 'UI mask left': 0, 'UI mask top': 0, 'UI letter world x': 0});
        for (const y of [0, 6, 12, 17, 24, 26]) {
            for (const x of [-53, -50, -48, -42, -29, 0, 17, 39, 47, 49, 52]) {
                assign({'UI mask x': x, 'UI mask y': y});
                call('UI locate selection ink');
                const depth = 25 - Math.hypot(Math.max(0, Math.abs(x) - 25), y);
                const p = Math.max(0, Math.min(1, depth/14));
                const scale = 1 - .16/1.16 * p*p*(3-2*p);
                near(get('UI grid x'), 3*x*scale);
                near(get('UI grid y'), -3*y*scale);
                run.samples++;
            }
        }
        assign({'UI raised': 1, 'UI lift size': 1, 'App flat': 1, 'UI track span': 100, 'UI filled': 50,
            'UI cx': 0, 'UI cy': 0, 'UI lens ink': 0});
        for (const [key, value] of Object.entries({reflection: .5, distortion: 1, matBlur: 4,
            quality: 2, 'UI control': 'Slider'})) get(key)[0] = value;
        call('UI thumb x %s y %s width %s height %s', 0, 0, 57, 38);
        assign({'UI thumb x': 0, 'UI switch y': 0, 'UI thumb width': 57, 'UI thumb height': 38,
            'UI lens mode': 1, 'UI rail origin': -50});
        for (const [x, y] of [[0, 8], [0, 15], [-5, 0]]) {
            set('UI chord y', y);
            call('UI transmit glass from %s to %s', x - .5, x + .5);
            if (y === 8) {
                run.center = ['R', 'G', 'B'].map(get);
                assert.ok(run.center.every((c, i) => Math.abs(c - [57, 57, 61][i]) < 1));
            }
            if (y === 15) assert.ok(get('R') > run.center[0] && get('R') < 70, 'Excessive edge highlight');
            if (x === -5) assert.equal(get('UI glass RGB'), 0x42b5ff);
        }
        report.runs.push(run);
    } finally {
        vm.stopAll();
    }
}

(async () => { await compare(true); await compare(false); report.passed = true; })()
    .catch(error => { report.passed = false; report.error = String(error.stack || error); })
    .finally(() => {
        fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
        console.log(JSON.stringify(report));
        process.exit(report.passed ? 0 : 1);
    });
