#!/usr/bin/env node
/** Exercise both deliverables with native keyboard, pointer and green-flag events. */
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const H = require('./vm_harness.cjs');

const [studio, output, component] = process.argv.slice(2).filter(a => !a.startsWith('--'));
if (!studio || !output) {
    throw Error('Usage: node tools/test_system_controls.cjs Studio.sb3 report.json [Component.sprite3] [--interpreted]');
}
const compiler = !process.argv.includes('--interpreted');
const report = {compiler, suite: compiler ? 'full' : 'smoke', runs: []};
const spriteName = 'Liquid Glass';
const digest = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');

// Independent damped oscillator reference for the shared Menu/Button spring.
function springPosition(p, v, target, period, bounce, t) {
    const omega = 2 * Math.PI / period, loss = (1 - bounce) * omega;
    const f = Math.sqrt(omega * omega - loss * loss);
    const d = p - target, transient = (v + loss * d) * (f ? Math.sin(f*t) / f : t);
    return target + Math.exp(-loss*t) * (d * Math.cos(f*t) + transient);
}
function checkSpring(name, actual, expected) {
    assert.ok(Math.abs(actual - expected) < .00066, name + ' deviated from the shared spring by ' + (actual-expected));
}

// Measured in Scratch stage units at the default switch scale. Spring state
// can retain a subpixel residual, so compare only after the motion settles.
function expectThumb(s, x, held) {
    const expected = {x, width: held ? 58 : 38, height: held ? 38 : 24};
    assert.equal(s.num('UI switch width'), 64);
    assert.equal(s.num('UI switch height'), 28);
    for (const [field, target] of Object.entries(expected)) {
        const actual = s.num('UI thumb ' + field);
        assert.ok(Math.abs(actual - target) < .001,
            'Expected ' + (held ? 'held' : 'resting') + ' thumb ' + field + ' ' + target + ', got ' + actual);
    }
}

async function importSprite() {
    const {JSZip, VM, Storage} = H.libraries();
    const zip = await JSZip.loadAsync(fs.readFileSync(studio));
    const doc = JSON.parse(await zip.file('project.json').async('string'));
    const stage = doc.targets.find(t => t.isStage);
    Object.assign(stage, {blocks: {}, comments: {}, variables: {}, lists: {}, broadcasts: {}});
    doc.targets = [stage];
    doc.monitors = [];
    const host = new JSZip();
    host.file('project.json', JSON.stringify(doc));
    for (const asset of [...stage.costumes, ...stage.sounds]) {
        host.file(asset.md5ext, await zip.file(asset.md5ext).async('nodebuffer'));
    }
    const vm = new VM();
    vm.attachStorage(new Storage());
    vm.setCompilerOptions({enabled: compiler});
    await vm.loadProject(await host.generateAsync({type: 'nodebuffer'}));
    await vm.addSprite(fs.readFileSync(component));
    assert.deepEqual(vm.runtime.getTargetForStage().blocks._scripts, []);
    return vm;
}

function scene(vm) {
    const errors = [];
    vm.on('COMPILE_ERROR', (...args) => errors.push(args.map(String)));
    const clock = vm.runtime.ioDevices.clock._projectTimer;
    let ms = 0;
    clock.nowObj = {now: () => ms};
    clock.startTime = 0;
    const get = name => H.getVariable(vm, spriteName, name).value;
    const num = name => Number(get(name));
    const slot = (name, id) => Number(get(name)[id - 1]);
    const value = id => slot('UI value', id);
    const events = () => num('UI event number');
    const mouse = (x, y, isDown) => vm.postIOData('mouse',
        {x: x + 240, y: 180 - y, canvasWidth: 480, canvasHeight: 360, isDown});
    // Interpreted optical rendering may yield repeatedly before a frame is presented.
    function frame(count = 1) {
        const deadline = Date.now() + 90000;
        for (let i = 0; i < count; i++) {
            const before = num('Frames');
            ms += 1000 / 30;
            do {
                vm.runtime._step();
                if (Date.now() > deadline) throw Error('Timed out waiting for a presented Scratch frame');
            } while (num('Frames') === before);
        }
    }
    function key(key) {
        vm.postIOData('keyboard', {key, isDown: true});
        vm.postIOData('keyboard', {key, isDown: false});
        frame(compiler ? 4 : 2);
    }
    function point(x, y, down) {
        mouse(x, y, down);
        frame();
    }
    function click(id, x, y) {
        const before = events();
        point(x, y, true);
        assert.equal(num('UI pressed id'), id, 'Wrong control captured pointer at ' + [x, y]);
        point(x, y, false);
        assert.equal(num('UI pressed id'), 0);
        assert.equal(events(), before + 1, 'Expected one activation at ' + [x, y]);
        assert.equal(num('UI source'), id);
        assert.ok(String(get('UI action')).length, 'Expected a public action');
        frame(compiler ? 2 : 1);
        assert.equal(num('UI fired'), 0, 'Activation flag remained set');
        assert.equal(events(), before + 1, 'Activation repeated');
    }
    return {get, num, slot, value, events, mouse, point, frame, key, click, errors};
}

async function exercise(imported) {
    const file = imported ? component : studio;
    const run = {artifact: imported ? 'sprite3' : 'sb3', sha256: digest(file), checks: []};
    report.runs.push(run);
    const vm = imported ? await importSprite() : await H.loadProject(studio, {compiler});
    const s = scene(vm);
    const {get, num, slot, value, events, mouse, point, frame, key, click} = s;
    function action(label, path) {
        assert.equal(get('UI action'), label);
        assert.equal(num('UI path'), path);
    }
    function scrub(id, x, y, expected, radius) {
        point(x, y, true);
        assert.equal(num('UI pressed id'), id);
        assert.equal(value(id), expected);
        assert.ok(slot('w', id) * slot('scaleX', id) > 0 && slot('h', id) * slot('scaleY', id) > 0,
            'Slider geometry inverted during reversal');
        assert.ok(slot('r', id) >= radius && radius > 0, 'Slider corner radius shrank during reversal');
        // In both layouts the active slider is drawn after every other track.
        assert.ok(num('UI knob size') >= 24 && num('UI knob span') >= num('UI knob size') + 13,
            'Pressed thumb shrank below its resting diameter');
        assert.ok(num('UI filled') >= 0 && num('UI filled') <= num('UI track span'),
            'Painted fill extended beyond a track endpoint');
    }
    function check(name, test) {
        run.current = name;
        test();
        run.checks.push(name);
        delete run.current;
    }
    function pressSlider(id, x, y) {
        const thumb = () => [num('UI knob span'), num('UI knob size')];
        assert.deepEqual(thumb(), [37, 24]);
        point(x, y, true);
        assert.equal(num('UI pressed id'), id);
        frame(16);
        assert.deepEqual(thumb(), [57, 38]);
    }
    function seekSlider(id, vertical) {
        frame(16);
        const start = value(id);
        const span = slot(vertical ? 'h' : 'w',id)-44;
        const at = (percent,down) => {
            const offset = span*(percent/100-.5);
            point(slot('x',id)+(vertical?0:offset), slot('y',id)+(vertical?offset:-10), down);
        };
        const sample = (percent,down) => {
            const position=slot('UI indicator',id), velocity=slot('UI momentum',id);
            at(percent,down);
            const next=slot('UI indicator',id);
            checkSpring('Track click',next,springPosition(position,velocity,percent/100,
                slot('UI response',id),slot('UI bounce',id),num('UI motion dt')));
            assert.equal(slot('UI scrubbing',id),0);
            assert.equal(value(id),percent);
            checkSpring('Thumb and fill',num('UI filled')/span,next);
            return next;
        };
        const before=events();
        const contact=sample(90,true);
        assert.ok(contact>start/100 && contact<.9);
        const release=sample(90,false);
        assert.ok(release>contact && release<.9);
        const retarget=sample(10,true);
        sample(10,false);
        frame(24);
        assert.equal(slot('UI indicator',id),.1);
        assert.equal(events(),before+2);
        at(start,true);at(start,false);frame(24);
        assert.equal(slot('UI indicator',id),start/100);
        (run.trackClicks ||= []).push({axis:vertical?'vertical':'horizontal',start,contact,release,retarget});
    }
    function switchPose() {
        const pose = {x: num('UI thumb x'), w: num('UI thumb width'), h: num('UI thumb height')};
        assert.ok(pose.h > 0 && pose.w >= pose.h && pose.w <= num('UI switch width'),
            'Invalid switch thumb dimensions ' + JSON.stringify(pose));
        return pose;
    }
    function testSwitch(id, x, y) {
        const before = events();
        assert.equal(value(id), 0);
        assert.equal(num('UI switch x'), x);
        assert.equal(num('UI switch y'), y);
        const left = x - 11, right = x + 11;
        const rest = switchPose();
        expectThumb(s, left, false);
        if (id === 8) {
            assert.deepEqual([slot('w', id), slot('h', id)], [64, 28]);
            // The 44-high hit target extends beyond the visible rail.
            point(x, y + 23, true);
            assert.equal(num('UI pressed id'), 0);
            point(x, y + 23, false);
        }
        point(left, y + 19, true);
        assert.equal(num('UI pressed id'), id, 'Press inside the extended touch target was missed');
        frame(16);
        assert.equal(num('UI pressed id'), id);
        const held = switchPose();
        expectThumb(s, left, true);
        point(right, y, true);
        frame(14);
        const pulled = switchPose();
        expectThumb(s, right, true);
        assert.equal(value(id), 0);
        point(left, y, true);
        frame(14);
        const reversed = switchPose();
        expectThumb(s, left, true);
        assert.equal(events(), before);
        point(right, y, true);
        const outside = y + 29;
        point(right, outside, true);
        point(right, outside, false);
        frame(16);
        const cancelled = switchPose();
        assert.equal(num('UI pressed id'), 0);
        assert.equal(events(), before);
        assert.equal(value(id), 0);
        expectThumb(s, left, false);
        (run.switches ||= []).push({id, rest, held, pulled, reversed, cancelled});
    }
    const classic = () => assert.deepEqual(get('UI kind').slice(0, 3), ['Background', 'Button', 'Menu']);
    try {
        if (compiler && !imported) check('Home and back respond this frame, including with Animations off', () => {
            vm.greenFlag();
            frame(4);
            for (let i=1;i<=4;i++) {
                point(-204,-38,false);
                checkSpring('Home hover',slot('UI surface lift',5),
                    springPosition(0,0,.05,num('App time'),num('App spring'),i/30));
            }
            function tap(x,y) { point(x,y,true); point(x,y,false); }
            tap(-204,-91); frame(25);
            tap(-157,-48); frame(27);
            assert.equal(num('App section'),4);
            tap(slot('UI rail x',2),slot('y',2)); frame(3);
            assert.equal(num('App time'),0);
            tap(-157,-87); frame(4);
            tap(160,-124); frame(4);
            assert.equal(num('App screen'),2);
            for (const [id,x,y] of [[4,-205,146],[5,-204,-38]]) {
                if (id===5) key('h');
                point(x,y,false);
                assert.equal(slot('UI surface lift',id),.05);
                point(x,y,true);
                assert.equal(slot('UI surface lift',id),.16);
                point(x+50,y,true);
                assert.ok(slot('x',id)>x+10);
                point(x+50,y,false);
                assert.equal(slot('x',id),x);
                for (const lane of ['surface lift','surface velocity','contact velocity x','grip reach x']) {
                    assert.equal(slot('UI '+lane,id),0);
                }
            }
        });
        check('The classic shortcut after the green flag leads to the N system demo', () => {
            mouse(220, -174, false);
            H.startClassic(vm,frame);
            frame(compiler ? 4 : 1);
            classic();
            key('n');
            assert.equal(num('System demo'), 1);
            assert.deepEqual(get('UI kind').slice(0, 5),
                ['Tab Bar', 'Navigation Bar', 'Slider', 'Toggle', 'Segmented Control']);
            assert.deepEqual(get('UI live').slice(0, 5).map(Number), [1, 1, 1, 1, 1]);
            assert.deepEqual([value(1), value(3), value(4)], [1, 50, 0]);
            assert.equal(num('System sidebar'), 0);
            assert.equal(num('System detail'), 0);
        });
        if (compiler) check('Horizontal track taps slide and rapid retaps carry momentum',()=>seekSlider(3,false));
        if (!compiler) {
            // A complete optical pass is expensive without the compiler. Exercise
            // both switch layouts and a slider using the same unmodified project.
            check('Interpreter delivers live drag events and shares the switch binding across layouts', () => {
                point(-116, 58, true);
                assert.equal(value(3),10);
                checkSpring('Interpreter track click',slot('UI indicator',3),
                    springPosition(.5,0,.1,slot('UI response',3),slot('UI bounce',3),num('UI motion dt')));
                scrub(3, 87, 58, 80, slot('r', 3));
                action('Brightness', 80);
                point(87, 58, false);
                click(4, 123, 2);
                assert.equal(num('Background'), 2);
                click(2, 126, 140);
                assert.equal(num('System detail'), 1);
                assert.equal(value(8), 1);
                const rest = switchPose();
                expectThumb(s, -35, false);
                point(-35, -41, true);
                assert.equal(num('UI pressed id'), 8);
                assert.ok(switchPose().w > rest.w);
                point(-57, -60, true);
                point(-57, -60, false);
                frame();
                assert.equal(value(8), 0);
                assert.equal(num('Background'), 1);
                assert.equal(num('UI source'), 8);
            });
            assert.deepEqual(s.errors, []);
            assert.equal(digest(file), run.sha256);
            return;
        }
        check('Lens stretch follows signed speed and settles during the same drag', () => {
            point(0, 58, false);
            frame(9);
            assert.equal(num('UI knob span'), 37, 'Hover lifted an idle thumb');
            pressSlider(3, 0, 58);
            const track = (x) => {
                const p = slot('UI lens pull',3), v = slot('UI pull speed',3), center = slot('UI indicator',3);
                point(x, 58, true);
                const dt = num('UI motion dt');
                const speed = (slot('UI indicator',3)-center) * num('UI track span') / dt;
                const drive = Math.min(5.7, Math.max(-5.7, .08 * .095 * speed));
                checkSpring('Signed pull', slot('UI lens pull',3),
                    springPosition(p,v,drive,.18,slot('UI bounce',3),dt));
                const width = num('UI knob span'), height = num('UI knob size');
                assert.ok(Math.abs(width * height - 57 * 38) < .001, 'Reciprocal scale changed');
                assert.ok(width >= 57 && width < 65 && height > 33);
                return {width, height, pull: slot('UI lens pull', 3)};
            };
            let slow, fast, reverse;
            for (let x=2; x<=12; x+=2) slow = track(x);
            for (let x=30; x<=120; x+=18) fast = track(x);
            assert.ok(fast.width > slow.width + 4 && slow.width > 57 && fast.pull > 0);
            const turn = track(102);
            assert.ok(turn.width < fast.width, 'Pull did not unwind on reversal');
            for (let x=84; x>=0; x-=21) reverse = track(x);
            assert.ok(reverse.pull < 0 && reverse.width > 61);
            frame(17);
            assert.deepEqual([num('UI knob span'), num('UI knob size')], [57,38]);
            assert.equal(num('UI pressed id'), 3);
            point(0,58,false);
            frame(16);
            assert.deepEqual([num('UI knob span'),num('UI knob size')],[37,24]);
            run.velocity = {slow,fast,turn,reverse};
        });
        check('Quick switch tap lifts fully, color matches travel and dragging has bounded overrun', () => {
            point(112,2,true);
            point(112,2,false);
            frame(2);
            const tap = {position:slot('UI indicator',4), dye:slot('UI dye',4), lift:slot('UI lift',4)};
            const bounce = slot('UI bounce',4);
            checkSpring('Switch lift',tap.lift,springPosition(0,0,1,.34,bounce,4/30));
            checkSpring('Switch travel',tap.position,springPosition(0,0,1,.34,bounce,3/30));
            checkSpring('Switch dye',tap.dye,springPosition(0,0,1,.34,bounce,3/30));
            assert.ok(tap.dye > 0 && tap.dye === tap.position);
            assert.equal(value(4), 1);
            frame(3);
            tap.peak = slot('UI lift',4);
            assert.ok(tap.peak > 1 && tap.peak < 1.05, 'Expected a small spring overshoot before settling');
            frame(16);
            expectThumb(s,134,false);
            point(134,2,true);
            point(30,2,true);
            frame(5);
            const beyond = num('UI thumb x');
            assert.ok(beyond > 101 && beyond < 108);
            assert.equal(value(4),1);
            assert.equal(slot('UI preview',4),0);
            point(30,2,false);
            frame(20);
            assert.equal(value(4),0);
            expectThumb(s,112,false);
            run.tap = {...tap, overrun:112-beyond};
        });
        check('Tab and segment lift, scrub between cells, then settle without duplicate actions', () => {
            for (const [id,x,y] of [[1,-111,-140],[5,-107,-56]]) {
                const before=events();
                point(x,y,true);
                frame(4);
                point(x+42,y,true);
                frame(3);
                assert.ok(slot('UI lift',id)>.95);
                assert.ok(slot('UI indicator',id)>.14 && slot('UI indicator',id)<.24);
                assert.equal(value(id),1);
                point(x,y,false);
                frame(20);
                assert.equal(slot('UI lift',id),0);
                assert.equal(slot('UI indicator',id),0);
                assert.equal(events(),before);
            }
        });
        check('Slider follows a continuous scrub, reverses, clamps off-track and releases capture', () => {
            const before = events();
            pressSlider(3, 0, 58);
            const signature = get('displayedScene');
            point(87, 58, true);
            assert.equal(value(3), 80);
            assert.ok(events() > before);
            assert.equal(num('UI source'), 3);
            assert.equal(num('UI fired'), 1);
            action('Brightness', 80);
            frame();
            assert.notEqual(get('displayedScene'), signature, 'Slider motion reused a stale frame');
            const radius = slot('r', 3);
            scrub(3, 215, 8, 100, radius);
            const capped = events();
            point(220, 9, true);
            assert.equal(events(), capped, 'Clamped slider emitted a duplicate value');
            scrub(3, -213, 6, 0, radius);
            scrub(3, 230, 58, 100, radius);
            scrub(3, -230, 58, 0, radius);
            scrub(3, -58, 58, 30, radius);
            point(-58, 58, false);
            assert.equal(num('UI pressed id'), 0);
            point(145, 58, false);
            assert.equal(value(3), 30);
            assert.equal(value(4), 0, 'Slider drag accidentally switched the toggle');
        });
        check('Row switch lifts, tracks reversals and cancels outside its track',
            () => testSwitch(4, 123, 2));
        check('Tapping and dragging the switch update the value and the actual backdrop', () => {
            click(4, 130, 2);
            assert.equal(value(4), 1);
            assert.equal(num('Background'), 2);
            action('Grid', 1);
            const before = events();
            point(134, 2, true);
            point(85, 2, true);
            point(85, 2, false);
            frame(2);
            assert.equal(value(4), 0);
            assert.equal(num('Background'), 1);
            assert.equal(events(), before + 1);
            assert.equal(num('UI source'), 4);
            action('Grid', 0);
        });
        check('Segments and tabs select independently and a tab drag snaps to the destination', () => {
            const target = value(5) === 3 ? 1 : 3;
            click(5, target === 3 ? 106 : -106, -56);
            assert.equal(value(5), target);
            assert.equal(value(1), 1);
            click(1, 0, -140);
            assert.equal(value(1), 2);
            action('Glass', 2);
            const before = events();
            point(0, -140, true);
            point(110, -140, true);
            point(110, -140, false);
            frame(3);
            assert.equal(value(1), 3);
            assert.equal(events(), before + 1);
            assert.equal(num('UI source'), 1);
            action('Motion', 3);
        });
        check('Navigation hover invalidates the cached wash and cross-zone releases cancel', () => {
            const before = events();
            point(-126, 140, false);
            frame(44);
            const left = get('displayedScene');
            frame(2);
            assert.equal(get('displayedScene'), left, 'Navigation did not settle');
            point(126, 140, false);
            assert.notEqual(get('displayedScene'), left, 'Stale highlight after crossing the title');
            point(126, 140, true);
            point(-126, 140, false);
            assert.equal(events(), before);
            assert.deepEqual([num('System sidebar'), num('System detail')], [0, 0]);
        });
        check('Sidebar preserves tab selection, relays row clicks and reflows the content', () => {
            click(2, -126, 140);
            action('Sidebar', 1);
            assert.equal(num('System sidebar'), 1);
            assert.equal(get('UI kind')[0], 'Sidebar');
            assert.equal(value(1), 3);
            assert.equal(slot('x', 1), -158);
            assert.equal(slot('x', 2), 66);
            assert.equal(slot('w', 2), 286);
            click(1, -158, 0);
            assert.equal(value(1), 2);
            click(1, -158, 96);
            assert.equal(value(1), 1);
            action('Display', 1);
            assert.equal(value(3), 30, 'Display slider state was lost on section switch');
            click(2, -37, 140);
            assert.equal(num('System sidebar'), 0);
            assert.equal(get('UI kind')[0], 'Tab Bar');
            assert.equal(value(1), 1);
        });
        check('More presents a read-only progress indicator and a vertical slider', () => {
            click(2, 126, 140);
            action('More', 2);
            assert.equal(num('System detail'), 1);
            assert.equal(get('UI kind')[5], 'Progress View');
            assert.equal(slot('UI live', 6), 1);
            const before = events();
            const x = slot('x', 6), y = slot('y', 6);
            point(x, y, true);
            assert.equal(num('UI pressed id'), 0);
            point(x, y, false);
            assert.equal(events(), before);
            assert.equal(get('UI kind')[6], 'Slider');
            seekSlider(7,true);
            const thumbY=slot('y',7)+(slot('h',7)-44)*(slot('UI indicator',7)-.5);
            pressSlider(7, 99, thumbY);
            const radius = slot('r', 7);
            scrub(7, 99, -118, 0, radius);
            scrub(7, 99, 118, 100, radius);
            scrub(7, 99, -118, 0, radius);
            scrub(7, 99, 92, 100, radius);
            point(99, 92, false);
            frame(2);
            assert.equal(num('UI source'), 7);
            assert.equal(value(6), value(7), 'Progress view did not follow its binding');
            click(2, 126, 140);
            action('Reset', 2);
            assert.notEqual(value(7), 100);
            assert.equal(value(6), value(7));
        });
        check('Standalone switch lifts, tracks reversals and cancels outside its track', () => {
            assert.equal(get('UI kind')[7], 'Toggle');
            testSwitch(8, -46, -60);
            click(8, -57, -41);
            assert.equal(value(8), 1);
            assert.equal(num('Background'), 2);
        });
        check('Back restores the row binding and removes the detail controls', () => {
            click(2, -126, 140);
            action('Back', 1);
            assert.equal(num('System detail'), 0);
            assert.equal(slot('UI live', 6), 0);
            assert.equal(slot('UI live', 7), 0);
            assert.equal(slot('UI live', 8), 0);
            assert.equal(get('UI kind')[3], 'Toggle');
            assert.equal(value(4), 1);
        });
        check('N returns to a working classic button and the green flag clears a held press', () => {
            key('n');
            assert.equal(num('System demo'), 0);
            classic();
            click(2, 67, -96);
            assert.equal(get('UI action'), 'Switch background');
            key('n');
            point(0, 58, true);
            assert.equal(num('UI pressed id'), 3);
            mouse(220, -174, false);
            H.startClassic(vm,frame);
            frame(4);
            classic();
            assert.equal(num('UI pressed id'), 0);
            assert.equal(events(), 0);
        });
        // Direct invocations stop the flag loop, so run them last.
        if (compiler) check('Button anchor, size and radius use one response and forget an absent slot',
            () => exerciseButton(vm,s));
        if (!imported) check('Custom stepped range, release-only reporting, disabled switch and blank-label capsule',
            () => exerciseAPI(vm, s));
        assert.deepEqual(s.errors, []);
        assert.equal(digest(file), run.sha256);
    } finally {
        vm.stopAll();
    }
}

function exerciseButton(vm, s) {
    const clock = vm.runtime.ioDevices.clock._projectTimer;
    let ms = clock.nowObj.now();
    clock.nowObj = {now: () => ms};
    const target = vm.runtime.targets.find(t => t.getName() === spriteName);
    const proto = Object.values(target.blocks._blocks).find(b =>
        b.opcode === 'procedures_prototype' && b.mutation.proccode.startsWith('Button %s x '));
    const call = (code, ...args) => H.invoke(vm, spriteName, code, args);
    const initial = [0,0,100,44,14], end = [48,75,180,64,22];
    const pose = () => ['x','y','w','h','r'].map(key => s.slot(key,1));
    function sample(values) {
        ms += 1000/30;
        call('UI begin');
        if (values) {
            const [x,y,width,height,radius] = values;
            const args = {id:1, x, y, width, height, radius, shape:'rectangle', label:'', pull:1, bounce:.30};
            call(proto.mutation.proccode, ...JSON.parse(proto.mutation.argumentnames).map(name => args[name] ?? 0));
        }
        call('UI input');
        call('LG advance');
        call('UI settle');
    }
    call('LG initialize');
    s.mouse(220,-158,false);
    sample(initial);
    assert.deepEqual(pose(),initial);
    for (let frame=1; frame<=7; frame++) {
        sample(end);
        pose().forEach((p,j) => checkSpring('Button '+j,p,springPosition(initial[j],0,end[j],.34,.30,frame/30)));
    }
    assert.ok(pose()[2]>end[2], 'Button did not overshoot the target');
    sample(null);
    sample(initial);
    assert.deepEqual(pose(),initial);
    for (const dim of 'xywhr') assert.equal(s.slot('UI button velocity '+dim,1),0);
}

function exerciseAPI(vm, s) {
    const {get, num, value, events, mouse} = s;
    const target = vm.runtime.targets.find(t => t.getName() === spriteName);
    const call = (code, ...args) => H.invoke(vm, spriteName, code, args, {maxMilliseconds: 60000});
    function control(kind, args) {
        const proto = Object.values(target.blocks._blocks).find(b =>
            b.opcode === 'procedures_prototype' && b.mutation.proccode.startsWith(kind + ' %s '));
        assert.ok(proto, 'Missing ' + kind + ' definition');
        const names = JSON.parse(proto.mutation.argumentnames);
        const defaults = JSON.parse(proto.mutation.argumentdefaults);
        for (const key of Object.keys(args)) assert.ok(names.includes(key), 'Missing ' + kind + ' input ' + key);
        call(proto.mutation.proccode, ...names.map((name, i) => args[name] ?? defaults[i]));
    }
    // Exercise the public blocks apart from the sample scene. Feed back the last
    // reported value, as an application receiving the UI activated event would.
    let setting = 10, response = .34;
    function sample(x, y, down) {
        mouse(x, y, down);
        call('UI begin');
        control('Slider', {id: 3, x: 0, y: 0, width: 244, height: 62, label: 'Offset',
            value: setting, minimum: -10, maximum: 30, step: 5, continuous: 0,
            axis: 'horizontal', enabled: 1, response});
        control('Toggle', {id: 4, x: 0, y: -82, width: 200, height: 48, label: 'Locked',
            value: 1, enabled: 0});
        control('Toggle', {id: 8, x: -42, y: 84, label: '', style: 'capsule',
            value: 0, enabled: 1, 'on color': '#CC55AA'});
        call('UI input');
        if (num('UI fired') === 1 && num('UI source') === 3) setting = num('UI path');
        call('LG advance');
        call('UI settle');
    }
    call('LG initialize');
    sample(200, -155, false);
    assert.deepEqual([value(3), value(4)], [10, 1]);
    const before = events();
    sample(56, -82, true);
    assert.equal(num('UI pressed id'), 0);
    sample(56, -82, false);
    assert.equal(events(), before);
    assert.equal(value(4), 1);
    sample(0, -10, true);
    assert.equal(num('UI pressed id'), 3);
    sample(42, -10, true);
    assert.equal(s.slot('UI preview', 3), 20);
    assert.equal(value(3), 10);
    sample(-70, -10, true);
    assert.equal(s.slot('UI preview', 3), -5);
    assert.equal(value(3), 10);
    assert.equal(events(), before, 'Release-only slider reported during capture');
    sample(-70, -10, false);
    assert.equal(events(), before + 1);
    assert.equal(num('UI pressed id'), 0);
    assert.equal(num('UI source'), 3);
    assert.equal(get('UI action'), 'Offset');
    assert.equal(setting, -5);
    sample(200, -155, false);
    assert.equal(value(3), -5);
    assert.equal(events(), before + 1);
    assert.equal(s.slot('UI capsule', 8), 1);
    assert.equal(s.slot('UI rail x', 8), -42);
    assert.equal(s.slot('UI rail', 8), 64);
    assert.deepEqual([s.slot('w', 8), s.slot('h', 8)], [64, 28]);
    call('UI foreground');
    assert.equal(num('UI switch x'), -42);
    assert.equal(num('UI switch y'), 84);
    expectThumb(s, -53, false);
    assert.equal(get('UI accent')[7], '#CC55AA');
    sample(-42, 84, true);
    assert.equal(num('UI pressed id'), 8);
    sample(-42, 84, false);
    assert.equal(value(8), 1);
    assert.equal(get('UI action'), 'Toggle');
    assert.equal(events(), before + 2);
    response = 0;
    sample(-75,-10,true);
    sample(25,-10,true);
    assert.equal(s.slot('UI indicator',3),.625, 'Zero response should move immediately');
    assert.equal(s.slot('UI lift',3),1);
    assert.equal(s.slot('UI lens pull',3),0);
    assert.equal(s.slot('UI pull speed',3),0);
    sample(25,-10,false);
    assert.equal(s.slot('UI lift',3),0);
}

async function main() {
    await exercise(false);
    if (component) await exercise(true);
    report.passed = true;
}
main().catch(error => {
    report.passed = false;
    report.error = String(error.stack || error);
}).finally(() => {
    fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
    console.log(JSON.stringify(report, null, 2));
    process.exit(report.passed ? 0 : 1);
});
