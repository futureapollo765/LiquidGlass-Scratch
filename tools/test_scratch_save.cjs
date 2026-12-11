#!/usr/bin/env node
/** Offline save/reopen with the Scratch Foundation VM, independent of TurboWarp.
 * Use NODE_PATH pointing at an external installation of @scratch/scratch-vm
 * (16.0.1), @scratch/scratch-storage, jszip and saxes. No editor account is needed.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const JSZip = require('jszip');
const {SaxesParser} = require('saxes');
const {ScratchStorage} = require('@scratch/scratch-storage');
// The distributed Node bundle looks up jsdom's CSS relative to the VM.
// Load the published JS source directly so jsdom resolves its own resources.
const root = path.resolve(path.dirname(require.resolve('@scratch/scratch-vm')), '../..');
const VM = require(path.join(root, 'src/index.js'));
const [file, output, component] = process.argv.slice(2);
if (!output) throw Error('Usage: node tools/test_scratch_save.cjs Studio.sb3 report.json [Component.sprite3]');
const bytes = fs.readFileSync(file);
const report = {
    sha256: crypto.createHash('sha256').update(bytes).digest('hex'),
    scratchVM: require(path.join(root, 'package.json')).version,
    saves: [], workspaces: [], checks: []
};

function workspace(vm, state) {
    // Read the exact workspace XML sent to Scratch Blocks. In particular,
    // verify the call socket IDs after reimport, not just the proccodes in JSON.
    const target = vm.runtime.targets.find(t => !t.isStage && t.isOriginal);
    vm.setEditingTarget(target.id);
    let xml;
    vm.once('workspaceUpdate', event => { xml = event.xml; });
    vm.emitWorkspaceUpdate();
    assert.ok(xml && xml.includes('UI component library'));
    const parser = new SaxesParser(), ids = new Set(), stack = [];
    const defs = new Map(), calls = [];
    const flags = [];
    parser.on('opentag', ({name, attributes: a}) => {
        if (name === 'block' || name === 'shadow') {
            assert.ok(a.id && !ids.has(a.id), 'Duplicate or missing block ID in workspace');
            ids.add(a.id);
            stack.push({type:a.type, procedures:[]});
            if (a.type === 'event_whenflagclicked') flags.push(stack.at(-1));
        }
        if (name === 'mutation' && a.proccode) {
            const owner = stack.at(-1);
            const sockets = JSON.parse(a.argumentids);
            if (owner.type === 'procedures_prototype') {
                assert.ok(!defs.has(a.proccode));
                assert.equal(sockets.length, JSON.parse(a.argumentnames).length);
                assert.equal(sockets.length, JSON.parse(a.argumentdefaults).length);
                defs.set(a.proccode, sockets);
            } else if (owner.type === 'procedures_call') {
                calls.push([a.proccode, sockets]);
                if (stack[0].type === 'event_whenflagclicked') stack[0].procedures.push(a.proccode);
            }
        }
    });
    parser.on('closetag', ({name}) => {
        if (name === 'block' || name === 'shadow') stack.pop();
    });
    parser.write(xml).close();
    // The independent pointer sampler and material reset also run on
    // the flag. Only the main loop may own the gallery and render pass.
    const main = flags.filter(f => f.procedures.includes('LG render'));
    assert.equal(main.length, 1);
    for (const name of ['LG initialize','UI begin','UI component library','UI input','UI settle']) {
        assert.ok(main[0].procedures.includes(name), name);
    }
    assert.equal(flags.filter(f => f.procedures.includes('UI capture pointer')).length, 1);
    for (const [code, args] of calls) assert.deepEqual(args, defs.get(code), code);
    const widgets = ['Stepper','Page Control','Toolbar','Wheel Picker','Activity Indicator',
        'Circular Progress','Pop-Up Button','Pull-Down Button','Action Sheet','Alert','Sheet','Popover'];
    for (const kind of widgets) {
        const names = [...defs.keys()].filter(code => code.startsWith(kind+' %s x '));
        assert.equal(names.length, 1, kind);
        assert.ok(calls.some(([code]) => code === names[0]), 'Missing example '+kind);
    }
    report.workspaces.push({state,blocksIncludingShadows:ids.size,definitions:defs.size,
        calls:calls.length,widgetExamples:widgets.length,greenFlags:flags.length,renderLoops:main.length});
}
function instance() {
    const vm = new VM();
    vm.attachStorage(new ScratchStorage());
    // Use a manually advanced clock and trigger the exact same scheduler
    // as start(). Wait for completion of the renderer's presenting frame.
    vm.runtime.currentStepTime = 1000/30;
    let time = 0;
    const clock = vm.runtime.ioDevices.clock._projectTimer;
    clock.nowObj = {now: () => time};
    clock.startTime = 0;
    const sprite = () => vm.runtime.targets.find(t => !t.isStage && t.isOriginal);
    const get = key => Object.values(sprite().variables).find(v => v.name === key).value;
    const advance = (dt = 1000/30) => {
        const before = get('Frames');
        const start = Date.now();
        time += dt;
        do {
            vm.runtime._step();
            assert.ok(Date.now() - start < 120000, 'A Scratch frame failed to finish');
        } while (get('Frames') === before);
    };
    const key = key => {
        for (const isDown of [true, false]) vm.postIOData('keyboard', {key, isDown});
        advance();
        advance();
    };
    const click = (x,y) => {
        for (const isDown of [true, false]) {
            vm.postIOData('mouse', {x:x+240, y:180-y, isDown, canvasWidth:480, canvasHeight:360});
            advance();
        }
    };
    return {vm, get, advance, key, click};
}
async function save(vm, state) {
    const blob = await vm.saveProjectSb3();
    const data = Buffer.from(await blob.arrayBuffer());
    const zip = await JSZip.loadAsync(data);
    const json = await zip.file('project.json').async('nodebuffer');
    const doc = JSON.parse(json);
    assert.deepEqual(doc.extensions, ['pen']);
    assert.ok(json.length < 5000000, 'Scratch save exceeds 5 MB at ' + state + ' ' + json.length);
    const t = doc.targets.find(t => !t.isStage);
    const blocks = Object.values(t.blocks);
    const call = blocks.find(b => b.opcode === 'procedures_prototype' && b.mutation.proccode.startsWith('Sheet %s '));
    assert.ok(call && JSON.parse(call.mutation.argumentnames).includes('medium'));
    report.saves.push({state, projectJsonBytes: json.length, blocks: blocks.length});
    return data;
}
async function run() {
    const {vm, advance, get, click, key} = instance();
    await vm.loadProject(bytes);
    workspace(vm, 'loaded');
    await save(vm, 'loaded');
    vm.greenFlag();
    advance();
    advance();
    await save(vm, 'green flag');
    key('u');
    assert.equal(get('UI kind')[1], 'Stepper');
    click(162,53);
    advance(600);
    assert.equal(Number(get('UI value')[1]), 7);
    await save(vm, 'stepper changed');
    click(145,-136);
    advance(900);
    advance(333);
    assert.equal(get('UI kind')[1], 'Sheet');
    click(96,53);
    advance(850);
    advance(350);
    assert.equal(Number(get('UI modal')), 2);
    assert.equal(Number(get('UI opening')), 1);
    const saved = await save(vm, 'medium sheet');
    click(0,10);
    advance(1000);
    advance(400);
    assert.equal(Number(get('UI large stop')), 1);
    await save(vm, 'expanded sheet');
    vm.stopAll();
    const reopened = instance();
    await reopened.vm.loadProject(saved);
    workspace(reopened.vm, 'reopened');
    reopened.vm.greenFlag();
    reopened.advance();
    reopened.advance();
    assert.equal(Number(reopened.get('UI modal')), 0);
    assert.equal(Number(reopened.get('Library open')), 0);
    assert.equal(reopened.get('UI kind')[6], 'Button');
    await save(reopened.vm, 'reopened and restarted');
    reopened.vm.stopAll();
    report.checks.push('Saved the gallery, both sheet sizes and a running Stepper with the official Scratch VM.',
                       'Reopened a saved sheet and confirmed the green flag returns to the three buttons.');
    if (component) {
        const host = instance();
        const zip = await JSZip.loadAsync(bytes);
        const doc = JSON.parse(await zip.file('project.json').async('string'));
        const stage = doc.targets[0];
        doc.targets = [stage];
        Object.assign(stage, {blocks:{}, variables:{}, lists:{}, comments:{}, broadcasts:{}});
        doc.monitors = [];
        const blank = new JSZip();
        blank.file('project.json', JSON.stringify(doc));
        for (const asset of [...stage.costumes, ...stage.sounds]) {
            blank.file(asset.md5ext, await zip.file(asset.md5ext).async('nodebuffer'));
        }
        await host.vm.loadProject(await blank.generateAsync({type:'nodebuffer'}));
        const sprite = fs.readFileSync(component);
        report.spriteSHA256 = crypto.createHash('sha256').update(sprite).digest('hex');
        await host.vm.addSprite(sprite);
        workspace(host.vm, 'sprite imported into blank project');
        host.vm.greenFlag();
        host.advance();
        host.key('u');
        assert.equal(host.get('UI kind')[0], 'Circular Progress');
        await save(host.vm, 'sprite imported into blank project');
        host.vm.stopAll();
        report.checks.push('Added the portable sprite to an empty Stage and opened the gallery with U.');
    }
}
run().then(() => { report.passed = true; }).catch(error => {
    report.passed = false;
    report.error = error.message;
    console.error(error.stack);
}).finally(() => {
    fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
    console.log(JSON.stringify(report));
    process.exit(report.passed ? 0 : 1);
});
