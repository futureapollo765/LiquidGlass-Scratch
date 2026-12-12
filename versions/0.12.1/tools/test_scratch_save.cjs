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
        'Circular Progress','Pop-Up Button','Pull-Down Button','Action Sheet','Alert','Sheet','Popover',
        'Search Field','Hierarchical List','Date Picker','Time Picker','Context Menu','Text Field','Color Well',
        'Scroll View','Gauge','Disclosure Group','Collection View','Split View','Text View','Edit Menu'];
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
        vm.postIOData('keyboard', {key, isDown:true});advance();
        vm.postIOData('keyboard', {key, isDown:false});advance();
    };
    const point = (x,y,isDown,dt) => {
        vm.postIOData('mouse', {x:x+240, y:180-y, isDown, canvasWidth:480, canvasHeight:360});
        advance(dt);
    };
    const click = (x,y) => {point(x,y,true);point(x,y,false);};
    return {vm, get, advance, key, click, point};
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
    console.log('Verified', state, json.length);
    return data;
}
async function run() {
    const {vm, advance, get, click, key, point} = instance();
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
    click(112,-136);
    advance(900);
    advance(333);
    assert.equal(get('UI kind')[1], 'Sheet');
    click(96,-16);advance(950);
    assert.equal(Number(get('UI modal')),4);
    assert.equal(Number(get('UI morph id')),0);
    assert.ok(get('activeIDs').map(Number).includes(4));
    assert.ok(get('UI layer owner').map(Number).includes(4));
    assert.ok(get('UI panel y')-get('UI panel h')/2>=21.99);
    await save(vm,'Help with its button visible');
    click(96,46);advance(950);advance(400);
    assert.equal(get('UI action'),'Got it');
    assert.equal(Number(get('UI modal')),0);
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
    const settle=()=>{advance(950);advance(500);};
    click(219,0);settle();
    click(127,-136);settle();
    assert.equal(get('UI kind')[4],'Search Field');
    point(-100,29,false,850);
    point(-100,-39,false);
    assert.ok(get('UI band')[5]>17 && get('UI band')[5]<85);
    assert.equal(Number(get('UI value')[5]),5);
    await save(vm,'Browse highlight in motion');
    click(0,85);settle();
    for(const k of ['g','u','r','n','ArrowLeft']) key(k);
    assert.equal(get('Library filter'),'gur');
    assert.equal(Number(get('Library open')),1);
    click(101,85);settle();
    assert.equal(get('Library filter'),'');
    for(const k of 'post') key(k);
    settle();
    assert.equal(get('Library filter'),'post');
    assert.equal(Number(get('UI section')[5]),102);
    const filtered=await save(vm,'focused search with matching ancestors');
    key('Enter');settle();
    assert.equal(Number(get('UI text focus')),0);
    click(0,-39);settle();
    assert.equal(Number(get('Library folder')),3);
    click(143,-136);settle();
    click(-94,57);settle();
    assert.equal(get('UI modal kind'),'Date Picker');
    click(-68,85);settle();
    assert.equal(Number(get('UI month index')),2026*12);
    await save(vm,'six-week calendar after New Year');
    click(-79,-9);settle();
    assert.equal(Number(get('Library day')),20270106);
    click(94,57);settle();
    point(93,-51,true);point(93,-19,true);point(93,-19,true,300);
    await save(vm,'minute wheel held');
    point(93,-19,false);settle();
    assert.equal(Number(get('UI draft')),575);
    assert.equal(Number(get('Library time')),570);
    click(196,56);settle();
    assert.equal(Number(get('Library time')),575);
    point(0,-10,true);point(0,-10,true,550);settle();
    assert.equal(get('UI modal kind'),'Context Menu');
    point(0,-105,true);
    await save(vm,'sweep over second context action');
    point(0,-105,false);settle();
    assert.equal(Number(get('Library time')),720);
    assert.equal(Number(get('UI modal')),0);
    click(159,-136);settle();
    click(0,67);settle();click(101,67);settle();key('g');key('o');key('Enter');settle();
    assert.equal(get('Library name'),'go');
    click(0,5);settle();
    assert.equal(get('UI modal kind'),'Color Well');
    point(-112,-70,true);point(67,-70,true);
    assert.equal(get('UI preview')[4],'#157CFF');
    await save(vm,'palette with swatch preview');
    point(112,-70,false);settle();
    click(0,-60);settle();
    assert.equal(get('UI label')[2],'go');
    assert.equal(get('matToken')[2],'@#9763FF');
    await save(vm,'event with customized name and tint');
    click(175,-136);settle();
    assert.equal(get('UI kind')[0],'Scroll View');
    assert.equal(get('UI kind')[1],'Gauge');
    point(6,106,true);point(56,142,true);
    assert.equal(Number(get('LG view x')),50);
    assert.equal(Number(get('LG view y')),36);
    await save(vm,'moving backdrop under stationary controls');
    point(56,142,false);settle();
    click(145,53);settle();
    assert.equal(Number(get('Library zoom')),145);
    click(91,-16);settle();click(91,-50);settle();
    assert.equal(Number(get('Background')),2);
    click(191,-136);settle();
    assert.equal(Number(get('LG view scale')),1);
    point(72,84,false,850);
    assert.equal(Number(get('UI part')[5]),-1);
    assert.ok(get('UI head lift')>.4);
    await save(vm,'compact Finish hover');
    click(72,84);settle();
    assert.equal(Number(get('UI open')[5]),1);
    click(111,-5);settle();
    assert.equal(Number(get('Library finish')),2);
    click(-38,70);settle();
    assert.equal(get('Library color'),'#127865');
    await save(vm,'disclosure group and collection selection');
    click(206,-136);settle();
    point(-116,84,false,850);point(-116,8,false);
    assert.ok(get('UI band')[1]>19 && get('UI band')[1]<95);
    assert.equal(Number(get('Library interval')),1);
    await save(vm,'Intervals highlight in motion');
    click(-116,42);settle();
    assert.equal(Number(get('Library interval')),2);
    point(44,-77,true);point(48,-2,true);point(48,-2,false);settle();
    assert.equal(Number(get('UI scroll y')[2]),84);
    await save(vm,'split detail and scrolled text');
    click(222,-136);settle();click(0,48);settle();
    assert.equal(get('UI modal items'),'Cut|Copy');
    click(89,92);settle();click(0,-48);settle();
    await save(vm,'edit commands over the second selection');
    click(108,-4);settle();
    assert.deepEqual(get('Library notes'),['Design review','Design review']);
    vm.stopAll();
    const second = instance();
    await second.vm.loadProject(filtered);
    workspace(second.vm, 'reopened focused search');
    second.vm.greenFlag();second.advance();second.advance();
    assert.equal(Number(second.get('UI text focus')),0);
    second.key('u');
    assert.equal(Number(second.get('Library open')),1);
    second.vm.stopAll();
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
                       'Saved a separate Help anchor, compact Finish hover and two in-flight row highlights without changing the selection.',
                       'Typed launcher keys into a focused search, cleared it, selected a filtered leaf and reopened the search save.',
                       'Paged across New Year, selected a day, dragged a minute wheel, committed its draft and swept to a context action.',
                       'Changed an event name and tint through the field, swatch grid and the link back to Schedule.',
                       'Panned and zoomed the backdrop, switched to the grid and selected a swatch and finish.',
                       'Selected the second interval and scrolled the reader to its final line.',
                       'Copied text in the first edit strip and pasted it into the second note.',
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
