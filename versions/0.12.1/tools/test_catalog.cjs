#!/usr/bin/env node
/** Exercise the component library through its public My Blocks and real events. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const crypto = require('node:crypto');
const H = require('./vm_harness.cjs');
const [studio, output, sprite] = process.argv.slice(2).filter(x => !x.startsWith('--'));
if (!output) throw Error('Usage: node tools/test_catalog.cjs Studio.sb3 result.json [Component.sprite3] [--interpreted] [--mixed | --views | --hover | --api-only]');
const compiler = !process.argv.includes('--interpreted');
const report = {compiler, runs: []};
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const kinds = ['Stepper','Page Control','Toolbar','Wheel Picker','Activity Indicator','Circular Progress',
    'Pop-Up Button','Pull-Down Button','Action Sheet','Alert','Sheet','Popover',
    'Search Field','Hierarchical List','Date Picker','Time Picker','Context Menu','Text Field','Color Well',
    'Scroll View','Gauge','Disclosure Group','Collection View','Split View','Text View','Edit Menu'];
const close = (actual, expected, tolerance = .001) =>
    assert.ok(Math.abs(actual - expected) < tolerance, 'Expected ' + expected + ', got ' + actual);

async function portable() {
    const {JSZip, VM, Storage} = H.libraries();
    const source = await JSZip.loadAsync(fs.readFileSync(studio));
    const doc = JSON.parse(await source.file('project.json').async('string'));
    const blank = new JSZip();
    const stage = doc.targets[0];
    Object.assign(stage, {blocks:{}, comments:{}, variables:{}, lists:{}, broadcasts:{}});
    doc.targets = [stage];
    doc.monitors = [];
    blank.file('project.json', JSON.stringify(doc));
    for (const asset of [...stage.costumes, ...stage.sounds]) {
        blank.file(asset.md5ext, await source.file(asset.md5ext).async('nodebuffer'));
    }
    const vm = new VM();
    vm.attachStorage(new Storage());
    vm.setCompilerOptions({enabled: compiler});
    await vm.loadProject(await blank.generateAsync({type:'nodebuffer'}));
    await vm.addSprite(fs.readFileSync(sprite));
    return vm;
}

function clockwork(vm) {
    const clock = vm.runtime.ioDevices.clock._projectTimer;
    const get = k => H.getVariable(vm,'Liquid Glass',k).value;
    const num = k => Number(get(k));
    const item = (k, id=1) => Number(get(k)[id-1]);
    const events = () => num('UI event number');
    const mouse = (x,y,isDown) => vm.postIOData('mouse', {x:240+x,y:180-y,canvasWidth:480,canvasHeight:360,isDown});
    let time = 0;
    clock.nowObj = {now:()=>time};
    clock.startTime = 0;
    const elapse = (dt=1/30) => { time += dt * 1000; };
    const step = (n=1, dt=1/30) => {
        const limit = Date.now() + 180000;
        for (let j=0;j<n;j++) {
            elapse(dt);
            const before = get('Frames');
            do {
                vm.runtime._step();
                assert.ok(Date.now()<limit,'Timed out during a Scratch frame');
            } while (get('Frames')===before);
        }
    };
    const point = (x,y,down,n=1) => {mouse(x,y,down);step(n);};
    const key = name => {
        vm.postIOData('keyboard',{key:name,isDown:true});step();
        vm.postIOData('keyboard',{key:name,isDown:false});step();
    };
    const click = (x,y) => {point(x,y,true);point(x,y,false);};
    return {get,num,item,events,mouse,elapse,step,point,key,click};
}

function verifyPanel(s) {
    const {num} = s;
    const [x,y,w,h,r] = ['x','y','w','h','radius'].map(k=>num('UI panel '+k));
    assert.ok(w>0 && h>0 && r>0 && 2*r<=Math.min(w,h)+.00001, 'Invalid radius '+[w,h,r]);
    assert.ok(Math.abs(x)+w/2<=240.0001 && Math.abs(y)+h/2<=180.0001, 'Clipped '+[x,y,w,h]);
    if (num('UI zoom')===1) close(r-7.5,(num('UI row pitch')-3)/2);
    const n = s.get('UI layer owner').length;
    assert.ok(n<=1, 'Orphaned panel');
    return [x,y,w,h,r];
}

function api(vm, s, run) {
    const {get, num, item, events, mouse, elapse} = s;
    const target = vm.runtime.targets.find(t=>t.getName()==='Liquid Glass');
    const blocks = Object.values(target.blocks._blocks);
    const call = (code,...args)=>H.invoke(vm,'Liquid Glass',code,args,{maxMilliseconds:120000});
    const all = {};
    for (const kind of kinds) {
        const matches = blocks.filter(b=>b.opcode==='procedures_prototype'&&b.mutation.proccode.startsWith(kind+' %s x '));
        assert.equal(matches.length,1,kind);
        const m = matches[0].mutation;
        assert.ok(blocks.some(b=>b.opcode==='procedures_call'&&b.mutation.proccode===m.proccode),'Missing example '+kind);
        const names=JSON.parse(m.argumentnames), values=JSON.parse(m.argumentdefaults);
        assert.equal(names.length,values.length);
        const material = kind === 'Scroll View' ? ['content width','content height','enabled'] :
            ['distortion','tint color','transparency','brightness','blur','quality'];
        for (const f of ['id','x','y','width','height',...material,'response','bounce']) {
            assert.ok(names.includes(f), kind+' missing '+f);
        }
        all[kind] = input => {
            for(const k of Object.keys(input)) assert.ok(names.includes(k),'Unknown '+kind+' input '+k);
            call(m.proccode,...names.map((name,j)=>input[name]??values[j]));
        };
    }
    run.publicBlocks = kinds;
    // Leave Studio's launcher clock. Standalone controls use Scratch's
    // timer, including in a project that has no Studio settings screen.
    call('UI open library');
    let active = [];
    const frame = (x,y,d,seconds=1/30) => {
        mouse(x,y,d); elapse(seconds);
        call('UI begin');
        for (const [kind,config] of active) all[kind]({id:1,x:0,y:0,...config});
        call('UI input');call('LG advance');call('UI settle');
        if (num('UI modal')) verifyPanel(s);
    };
    function setup(kind, args={}) {
        mouse(228,170,false);call('LG initialize');
        active=[[kind, args]];
        frame(228,170,false);
        assert.equal(get('UI kind')[0],kind);
    }
    function tap(x,y) { frame(x,y,true);frame(x,y,false); }
    const value=()=>item('UI value');
    const settle=(x=225,y=158)=>frame(x,y,false,3);
    if (process.argv.includes('--views')) {
        return require('./test_views.cjs').apiChecks({s,run,call,setup,frame,tap,settle,value,
            replace:controls=>{active=controls;},bytes:()=>Buffer.byteLength(vm.toJSON())});
    }
    if (process.argv.includes('--mixed')) {
        return require('./test_fields.cjs').mixedChecks({
            s,run,call,frame,tap,settle,replace:controls=>{active=controls;},
            byteLength:()=>Buffer.byteLength(vm.toJSON())
        });
    }
    setup('Stepper',{width:-220,height:-50,value:2,minimum:3,maximum:1,step:1,wrap:1});
    assert.equal(item('w'),220);
    tap(88,0);assert.equal(value(),3);
    tap(88,0);assert.equal(value(),1);
    tap(40,0);assert.equal(value(),3);
    frame(88,0,true);frame(215,150,false);assert.equal(value(),3);
    active[0][1].enabled=0;
    tap(88,0);assert.equal(value(),3);assert.equal(num('UI hover id'),0);
    setup('Stepper',{width:220,value:0,minimum:0,maximum:20,step:.1});
    frame(88,0,true);
    const firing=[];
    for(let i=1;i<=65;i++) {frame(88,0,true);if(num('UI fired'))firing.push(i);}
    assert.ok(firing.length>=8 && firing.at(-1)-firing.at(-2)<firing[1]-firing[0],firing);
    const held=value();frame(88,0,false);assert.equal(value(),held);
    run.repeatFrames=firing;
    run.checks.push('Bounded, wrapped and fractional steppers, accelerating repeat, release outside and disabled input.');
    setup('Page Control',{pages:15,width:186,value:8,interaction:'touch'});
    tap(69,0);assert.equal(value(),9);
    active[0][1].interaction='pointer';
    tap(-68,0);assert.equal(value(),5);
    frame(0,0,true);frame(128,0,true);assert.equal(value(),15);
    frame(-125,0,true);assert.equal(value(),1);
    frame(-125,0,false);assert.equal(value(),1);
    active[0][1].pages=1;settle();assert.equal(value(),1);
    setup('Toolbar',{items:'Save|Share|Close',width:280});
    let old=events();
    frame(-92,0,true);frame(88,0,false);assert.equal(events(),old);
    tap(0,0);assert.equal(get('UI action'),'Share');assert.equal(num('UI path'),2);
    run.checks.push('Pointer and touch paging, more than nine pages, edge scrubs and toolbar cancellation.');
    setup('Wheel Picker',{items:'1|2|3|4|5|6|7',value:4,height:160});
    tap(0,-32);assert.equal(value(),5);
    assert.ok(item('UI indicator')>4&&item('UI indicator')<5);
    settle();
    frame(0,0,true);frame(0,-145,true);
    assert.ok(item('UI indicator')<1 && item('UI indicator')>.25);
    frame(0,-145,false);assert.equal(value(),1);settle();close(item('UI indicator'),1);
    frame(0,0,true);frame(0,42,true);frame(0,78,true);frame(0,84,false);
    assert.ok(value()>3&&value()<=7,'No velocity projection on wheel');
    const targetValue=value();settle();close(item('UI indicator'),targetValue);
    setup('Circular Progress',{value:3,total:10});
    active[0][1].value=9;
    const rates=[];
    for(let t=1;t<=15;t++) {
        frame(0,0,false);
        const w=2*Math.PI/.34, a=.77*w, b=Math.sqrt(w*w-a*a), t0=t/30;
        const ref=.9-.6*Math.exp(-a*t0)*(Math.cos(b*t0)+a/b*Math.sin(b*t0));
        close(item('UI indicator'),ref,.0007);
        rates.push(item('UI indicator'));
    }
    assert.ok(Math.max(...rates)>.9);
    active[0][1].response=0;active[0][1].value=-5;
    frame(0,0,false);assert.equal(item('UI indicator'),0);
    setup('Activity Indicator',{running:0,'hide stopped':1});
    assert.equal(item('active'),0);
    active[0][1].running=1;settle();assert.equal(item('active'),1);
    const spoke=item('UI indicator');frame(0,0,false,.1);assert.notEqual(item('UI indicator'),spoke);
    run.springSamples=rates;
    run.checks.push('Wheel tap, resistant overscroll, fling and snap. Circular progress matched an independent spring equation. Stopped activity can hide.');
    for (const [index,kind] of kinds.slice(6,12).entries()) {
        const x=index%2?166:-166, y=index%3?146:-146;
        setup(kind,{x,y,width:-120,height:-44,items:'One|Two|Three','panel width':-280});
        frame(x,y,false,.1);assert.ok(item('scaleX')>1);
        frame(x,y,true);frame(x+45,y-(y>0?36:-36),true,.14);
        assert.ok(item('scaleX')>1&&item('scaleY')>1);
        frame(x,y,true,.2);frame(x,y,false);settle(0,0);
        assert.equal(num('UI modal'),0,kind+' drag was treated as a tap');
        close(item('scaleX'),1);close(item('scaleY'),1);
        tap(x,y);
        let first = verifyPanel(s);
        assert.ok(num('UI opening')>0&&num('UI opening')<1);
        assert.ok(first[2]>120 && first[2]<280);
        for(let f=0;f<5;f++)frame(x,y,false);
        settle();assert.equal(num('UI modal'),1);
        const atRest = verifyPanel(s);
        if (kind==='Alert') {
            tap(0,166);assert.equal(num('UI presenting'),1,'Outside closed an alert');
            tap(0,num('UI row origin')-num('UI row pitch')*.5);
        } else tap(x>0?-230:230,0);
        settle();
        assert.equal(num('UI modal'),0,'Did not dismiss '+kind);
        assert.equal(get('UI layer owner').length,0);
        run.poses.push({kind,first,atRest});
    }
    setup('Pop-Up Button',{items:'One|Two|Three',value:2,response:0});
    tap(0,0);assert.equal(num('UI opening'),1);
    close(num('UI row origin')-num('UI row pitch')*1.5,0);
    tap(0,-36);assert.equal(value(),3);assert.equal(get('UI action'),'Three');assert.equal(num('UI modal'),0);
    setup('Pop-Up Button',{items:'PNG|JPEG|TIFF',value:1});
    tap(0,0);settle();
    const openY=num('UI panel y');
    close(openY,-36);
    call('UI draw presented control %s',1);
    assert.equal(get('UI word text'),'PNG');
    close(num('UI word y'),0);
    tap(0,-72);
    assert.equal(value(),3);assert.equal(num('UI anchor option'),1);
    assert.ok(num('UI panel y')>=openY-.1 && num('UI panel y')<0,'Pop-up recentered on selection');
    const journey=[];
    while(num('UI modal') && journey.length<12) {
        call('UI draw presented control %s',1);
        assert.equal(get('UI word text'),'TIFF');
        journey.push(num('UI word y'));
        frame(220,140,false);
    }
    assert.ok(journey.length>=4 && journey[0]<-42 && Math.abs(journey.at(-1))<2,journey);
    assert.ok(journey.some(y=>y>-46 && y< -4));
    run.selectionLabelY=journey;
    run.checks.push('The pop-up stays anchored to its original row and carries the new selection through intermediate positions.');
    setup('Pull-Down Button',{items:'One|Two|Three',response:0});
    frame(0,0,true);frame(0,0,true,.4);
    assert.equal(num('UI modal'),1);
    frame(0,-55,true);frame(0,-55,false);
    assert.equal(get('UI action'),'Three');assert.equal(num('UI modal'),0);
    setup('Pop-Up Button',{items:'One|Two|Three|Four|Five|Six|Seven|Eight|Nine',value:1,response:0});
    tap(0,0);tap(0,num('UI row origin')-6.5*num('UI row pitch'));
    assert.equal(num('UI panel start'),6);
    tap(0,num('UI row origin')-.5*num('UI row pitch'));assert.equal(value(),7);
    // Replace a live list while a later page is held. Neither the stale
    // selection nor the next control's first label may escape the slot.
    tap(0,0);
    const oldRow = num('UI row origin')-.5*num('UI row pitch');
    const countBefore = events();
    frame(0,oldRow,true);
    active[0][1].items='Small|Large';
    active.push(['Toolbar',{id:2,items:'Neighbor',y:-130}]);
    frame(0,oldRow,false);
    assert.equal(events(),countBefore);assert.equal(num('UI draft'),2);
    assert.equal(num('UI panel start'),0);assert.equal(num('UI visible rows'),2);
    tap(0,num('UI row origin')-.5*num('UI row pitch'));
    assert.equal(get('UI action'),'Small');assert.equal(value(),1);
    setup('Sheet',{items:'',response:0});
    tap(0,0);assert.equal(num('UI modal'),0);
    setup('Alert',{items:'',response:0});
    tap(0,0);assert.equal(item('UI choices'),1);tap(0,num('UI row origin')-15);
    assert.equal(get('UI action'),'OK');
    setup('Sheet',{items:'A|B|C',label:'Format',title:'Format',medium:176,large:320});
    tap(0,0);settle();
    call('UI draw presented control %s',1);
    assert.equal(get('UI word text'),'Format');
    close(num('UI word y'),num('UI panel top')-34);
    old=events();
    const handle=num('UI panel top')-10;
    frame(0,handle,true);frame(0,handle+65,true);
    assert.ok(num('UI detent')>.35&&num('UI detent')<.65);
    frame(0,handle+130,true);frame(0,handle+130,false);settle();
    assert.equal(num('UI large stop'),1);close(num('UI panel h'),320);
    tap(0,num('UI row origin')-1.5*num('UI row pitch'));
    assert.equal(item('UI preview'),2);assert.equal(value(),1);
    tap(-130,num('UI panel top')-34);settle();
    assert.equal(events(),old);assert.equal(value(),1);
    tap(0,0);settle();
    tap(0,num('UI row origin')-1.5*num('UI row pitch'));
    tap(130,num('UI panel top')-34);settle();
    assert.equal(value(),2);assert.equal(events(),old+1);
    tap(0,0);settle();tap(225,115);
    assert.ok(num('UI zoom speed')<0);
    frame(0,0,true);
    assert.equal(num('UI presenting'),1);assert.ok(num('UI zoom')>.2);
    frame(0,0,false);settle();
    active=[];settle();
    assert.equal(num('UI modal'),0);assert.equal(get('UI layer owner').length,0);
    run.checks.push('Tested all six overlays at the edges, reduced motion, press-and-sweep menus, long menus, interrupted dismissal, sheet drafts and removal.');
    require('./test_fields.cjs').apiChecks({s,run,call,setup,frame,tap,settle,value,
        replace:controls=>{active=controls;}});
}

async function exercise(imported) {
    const vm = imported ? await portable() : await H.loadProject(studio,{compiler});
    const run = {artifact:imported?'sprite3':'sb3',sha256:sha(imported?sprite:studio),checks:[],poses:[]};
    report.runs.push(run);
    const errors=[];
    vm.on('COMPILE_ERROR',(...args)=>errors.push(args.map(String)));
    const s=clockwork(vm);
    const {get,num,item,step,click,key,mouse}=s;
    if (process.argv.includes('--hover')) {
        assert.ok(!imported, 'The reference More menu belongs to Studio.');
        vm.greenFlag();step(3);
        require('./test_views.cjs').compareListMotion(s,run);
        vm.stopAll();
        assert.deepEqual(errors,[]);
        return;
    }
    if (process.argv.includes('--api-only') || process.argv.includes('--mixed') || process.argv.includes('--views')) {
        vm.greenFlag();step(2);vm.stopAll();
        api(vm,s,run);
        assert.deepEqual(errors,[]);
        return;
    }
    mouse(228,154,false);vm.greenFlag();step(3);
    if (imported || !compiler) key('u');
    else {
        click(-204,-144);step(20);
        assert.equal(get('App options'),'Background|Demo view|Components');
        click(-139,-143);step(24);
    }
    assert.equal(num('Library open'),1);
    assert.equal(get('UI kind')[0],'Circular Progress');
    click(162,52);step(1,.6);assert.equal(item('UI value',1),7);
    if (compiler) {
        click(15,-136);step(2,.7);
        assert.equal(get('UI kind')[3],'Wheel Picker');
        click(94,52);step(2,.6);assert.equal(num('UI modal'),5);
        click(94,16);step(2,.6);
        assert.equal(get('Library format name'),'JPEG');
        click(112,-136);step(2,.7);assert.equal(num('Library page'),3);
        click(95,52);step(2,.6);
        assert.equal(num('UI modal'),2);verifyPanel(s);
        click(0,10);step(2,.7);
        assert.equal(num('UI large stop'),1);verifyPanel(s);
        const before=s.events();
        click(-68,-135);step(2,.7);
        assert.equal(s.events(),before,'A covered toolbar received a click');
        run.liveJsonBytes=Buffer.byteLength(vm.toJSON());
        assert.ok(run.liveJsonBytes<5000000);
        click(220,0);step(2,.7);
        assert.equal(num('UI modal'),0);
        await require('./test_fields.cjs').galleryChecks(vm,s,run);
        require('./test_views.cjs').galleryChecks(vm,s,run);
        click(-66,-136);step(4);assert.equal(num('Library open'),0);
        run.checks.push('Green flag to all ten pages and Home, with no action sent through a presented sheet.');
    } else run.checks.push('Compiler off: green flag, U, click Stepper, observe ring value.');
    vm.stopAll();
    api(vm,s,run);
    assert.deepEqual(errors,[]);
}
(async()=>{
    await exercise(false);
    if (sprite) await exercise(true);
    report.passed=true;
})().catch(e=>{report.passed=false;report.error=String(e.message);console.error(e.stack);}).finally(()=>{
    fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report));
    process.exit(report.passed?0:1);
});
