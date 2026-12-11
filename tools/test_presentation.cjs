#!/usr/bin/env node
/** Navigate the unmodified Studio project via green flag, keyboard and pointer.
 * Data is observed only. No private variables or block inputs are patched.
 */
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const H = require('./vm_harness.cjs');

const [file, output, version] = process.argv.slice(2);
if (!output) throw Error('Usage: node tools/test_presentation.cjs Studio.sb3 report.json [version]');
const report = {sha256: crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'), checks: [], pages: []};
const near = (x,y,t=.05) => assert.ok(Math.abs(Number(x)-y)<t, 'Expected '+x+' near '+y);

async function run() {
    const vm = await H.loadProject(file,{compiler:true});
    const errors = [];
    vm.on('COMPILE_ERROR',(...args)=>errors.push(args.map(String)));
    const clock = vm.runtime.ioDevices.clock._projectTimer;
    let ms = 0;
    clock.nowObj = {now:()=>ms};
    clock.startTime = 0;
    const sprite = vm.runtime.targets.find(t=>t.isOriginal && t.getName()==='Liquid Glass');
    const vars = new Map(Object.values(sprite.variables).map(v=>[v.name,v]));
    const get = name=>vars.get(name).value;
    const app = name=>get('App '+name);
    const slot = (name,id)=>Number(get(name)[id-1]);
    const setting = id=>slot('App values',id);
    const active = ()=>get('active').flatMap((v,i)=>Number(v)===1?[i+1]:[]);
    const snap = ()=>Object.fromEntries(['screen','section','goal','requested','hit','capture','popup',
        'selected','options','page','amount','phase','values'].map(name=>[name,app(name)]));
    const dock = [1,5,7];
    const controls = {
        5: {name:'About', y:-38, expanded:[-140,-38,168,46]},
        1: {name:'Settings', y:-91, expanded:[-157,0,142,300]},
        7: {name:'More', y:-144, expanded:[-140,-109,168,114]}
    };
    const pose = id=>['x','y','w','h'].map(k=>slot(k,id));
    function checkDock() {
        assert.deepEqual(active(),dock);
        for (const id of dock) {
            const [x,y,w,h]=pose(id);
            near(x,-204);near(y,controls[id].y);near(w,40);near(h,w);near(slot('r',id),20);
        }
    }
    // Inspect the actual lens every frame. A duplicate floating panel, a
    // missing frame, or a button that teleports to its final size must fail.
    const curves={};
    function morph(id,opening) {
        const {name,y,expanded}=controls[id];
        const channel=id===1?'reveal':'amount';
        const samples=[];
        for(let i=0;i<80;i++){
            step();
            const ids=active(), p=Number(app(channel));
            assert.ok(ids.includes(id) && ids.every(i=>dock.includes(i)),
                name+' changed its rendering slot: '+ids);
            const [cx,cy,w,h]=pose(id);
            assert.ok(cx-w/2>=-240.1 && cy-h/2>=-180.1 && cx+w/2<=240.1 && cy+h/2<=180.1,
                name+' clipped the stage at '+[cx,cy,w,h]);
            assert.ok(Math.abs(cx-w/2+224)<8,name+' left the dock at '+[cx,cy,w,h]);
            if(id===7) assert.ok(Math.abs(cy-h/2+164)<5,'More moved away from the lower edge');
            if (id!==1 && Number(app('popup'))>0 && Number(app('amount'))>.72) {
                near(slot('r',id)-8.5,(Number(app('option pitch'))-5)/2);
            }
            const returned=get('UI kind')[id-1]==='Button';
            const material=Object.fromEntries(['reflection','distortion','edge','highlight','light','tint','quality',
                'matBlur','matAlpha','matBrightness','matRed','matGreen','matBlue'].map(k=>[k,slot(k,id)]));
            const neighbors=id===1 ? [5,7].map(i=>active().includes(i)?slot('w',i):0) : [];
            samples.push({p,x:cx,y:cy,w,h,r:slot('r',id),returned,material,neighbors});
            if(opening ? p===1 : returned && p===0)break;
        }
        if(opening) {
            curves[id]=samples.map(s=>Math.min(1.04,s.p));
            if(id!==5) curves[id].slice(0,8).forEach((p,i)=>near(p,curves[5][i],.00001));
        }
        const middle=samples.find(s=>s.p>.25 && s.p<.75);
        assert.ok(middle && middle.w>40 && middle.w<expanded[2] &&
            middle.h>40 && middle.h<expanded[3],name+' has no intermediate panel pose');
        const end=opening ? expanded : [-204,y,40,40];
        pose(id).forEach((v,i)=>near(v,end[i],1));
        const last=samples.at(-1);
        assert.equal(last.p,opening?1:0);
        const result={name,slot:id,opening,frames:samples.length,first:samples[0],middle,last};
        if(!opening) {
            const deepest=samples.reduce((a,b)=>a.w<b.w?a:b);
            const approach=samples.find(s=>s.p>0 && s.p<.04);
            assert.ok(approach,name+' lacks a visible approach before reaching the resting diameter');
            assert.ok(2*approach.r/Math.min(approach.w,approach.h)>.90,
                name+' still has visibly flat corners near its circular resting pose');
            assert.ok(deepest.w<39.8 && deepest.p<0,name+' stopped at the first spring crossing');
            const rebound=samples.slice(samples.indexOf(deepest)+1).find(s=>s.w>deepest.w+.1 && !s.returned);
            assert.ok(rebound,name+' handed off before the visible rebound');
            const before=samples.at(-2);
            for(const property of ['x','y','w','h','r']) near(before[property],last[property],.5);
            assert.ok(last.returned && !before.returned,name+' failed to return its original button');
            for(const key of Object.keys(last.material)) {
                // The renderer encodes the tint channels in integer RGB units.
                const channel=['matRed','matGreen','matBlue'].includes(key);
                near(before.material[key],last.material[key],channel?.5:.02);
            }
            if(id===1) {
                for(const j of [0,1]) {
                    const widths=samples.map(s=>s.neighbors[j]);
                    assert.equal(widths[0],0);
                    assert.ok(widths.some(w=>w>2 && w<39),
                        'A Settings neighbor appeared at its full size');
                    near(widths.at(-2),widths.at(-1),.1);
                    assert.ok(widths.every(w=>w>=0 && w<=40.1));
                }
            }
            Object.assign(result,{approach,deepest,rebound,before});
            point(90,98,false);step(15);checkDock();
        }
        (report.morphs ||= []).push(result);
    }
    function step(count=1,dt=1000/30) {
        for (let i=0;i<count;i++) {
            ms+=dt;
            vm.runtime._step();
            const ids=active();
            if(Number(app('running'))===1 && Number(app('screen'))===0)
                assert.deepEqual(ids,dock,'A home lens disappeared or a second panel appeared');
            for (const id of ids) {
                const [x,y,w,h,r] = ['x','y','w','h','r'].map(k=>slot(k,id));
                assert.ok([x,y,w,h,r].every(Number.isFinite) && Math.min(w,h)>0 &&
                    r>=0 && r<=Math.min(w,h)/2+.01, 'Invalid geometry '+[id,x,y,w,h,r]);
            }
        }
    }
    function until(ready, label) {
        for(let i=0;i<64;i++) {
            step(1,1000/20);
            if (ready()) return;
        }
        throw Error('Did not settle at '+label);
    }
    function point(x,y,isDown) {
        vm.postIOData('mouse',{x:x+240,y:180-y,canvasWidth:480,canvasHeight:360,isDown});
        step();
    }
    function click(x,y) {point(x,y,true);point(x,y,false);}
    function button(id) {click(slot('x',id),slot('y',id));}
    function key(key) {
        vm.postIOData('keyboard',{key,isDown:true});
        vm.postIOData('keyboard',{key,isDown:false});
        step(3);
    }
    function view(screen) {
        until(()=>Number(app('screen'))===screen && Number(app('phase'))===(screen?1:0) &&
            Number(app('popup'))===0,'view '+screen);
        step();
    }
    function open(id) {
        until(()=>Number(app('popup'))===id && Number(app('amount'))===1,'picker '+id);
        const owner=id===31?5:id>31?7:8;
        if(owner===8) assert.deepEqual(active(),[1,8]);
        else {
            assert.deepEqual(active(),dock);
            pose(owner).forEach((v,i)=>near(v,controls[owner].expanded[i],1));
            if(owner===7) {
                const rise = slot('y',1)-controls[1].y;
                assert.ok(rise>=66 && rise<=68,'More must move both neighbors clear of its upper edge');
                near(slot('y',5)-controls[5].y,rise);
                report.neighborLift=rise;
            }
        }
        const [x,y,w,h]=pose(owner);
        assert.ok(Math.abs(x)+w/2<=240 && Math.abs(y)+h/2<=180,'Picker left the stage');
        assert.equal(Number(app('count')),app('options').split('|').length);
        near(slot('r',owner),23);
        near(Number(app('corner'))-8.5,(Number(app('option pitch'))-5)/2);
        near(h/2-slot('r',owner),(Number(app('count'))-1)*17);
    }
    function choose(row) {
        const pitch=(Number(app('pop h'))-12)/Number(app('count'));
        click(Number(app('pop x')),Number(app('pop y'))+pitch*((Number(app('count'))+1)/2-row));
    }
    function closed() {
        until(()=>Number(app('popup'))===0,'closed picker');
        step();
        assert.ok(!active().includes(8));
    }
    function page(id) {
        if (Number(app('section'))!==id) click(Number(app('side')),66-38.3*(id-1));
        until(()=>Number(app('section'))===id && Number(app('page'))===1,'page '+id);
        step();
        assert.deepEqual(active(),[1],'Settings rows must remain flat');
        const rows=app('types').slice((id-1)*5,id*5);
        const actual=get('UI kind').slice(1,6);
        assert.deepEqual(actual,rows.map(kind=>({slide:'Slider',toggle:'Toggle'}[kind]||'')));
        report.pages.push({name:app('page names')[id-1],rows});
    }
    function picker(id) {
        click(Number(app('column'))+87,89-51.5*((id-1)%5));
        open(id);
        assert.equal(app('options'),app('steps')[id-1]);
        assert.equal(Number(app('selected')),setting(id));
    }
    function toggle(id) {
        const slotId=(id-1)%5+2, before=setting(id);
        click(slot('UI rail x',slotId),slot('y',slotId));
        step(2);
        assert.equal(setting(id),1-before,'Failed to toggle '+app('labels')[id-1]);
    }
    function reset() {
        const offset=(Number(app('section'))-1)*5;
        click(Number(app('column'))+112,129);step(2);
        assert.deepEqual(app('values').slice(offset,offset+5).map(Number),app('defaults').slice(offset,offset+5).map(Number));
    }
    function check(name,fn) {
        report.current = name;
        fn();
        report.checks.push(name);
    }
    try {
        check('Green flag shows the three circular controls at lower left',()=>{
            vm.greenFlag();step(4);
            assert.equal(Number(app('running')),1);
            assert.equal(Number(app('screen')),0);
            checkDock();
            report.home=[5,1,7].map(id=>{
                const [x,y,w,h,r]=['x','y','w','h','r'].map(k=>slot(k,id));
                assert.ok(x< -165 && y<0 && x-w/2>=-240 && y-h/2>=-180);
                near(w,40);near(h,w);near(r,w/2);
                return {id,x,y,w,h,r};
            });
            assert.ok(report.home.slice(1).every((b,i)=>report.home[i].y-b.y>=40));
        });
        check('About expands to a single version row and dismisses without opening Settings',()=>{
            button(5);morph(5,true);
            open(31);
            report.about=app('options');
            assert.match(report.about,/^Version \d+\.\d+\.\d+$/);
            if(version) assert.equal(report.about,'Version '+version);
            const previousEvent=get('UI event number');
            button(1);morph(5,false);closed();assert.equal(Number(app('goal')),0);
            assert.equal(get('UI event number'),previousEvent,'Modal dismissal fired a hidden button');
        });
        check('More expands in place, moves both neighbors and returns to the same circle',()=>{
            button(7);morph(7,true);open(32);
            click(90,98);morph(7,false);closed();
        });
        check('More opens the three-shape demo and Back returns to the dock',()=>{
            button(7);open(32);
            assert.equal(app('options'),'Background|Demo view|Components');
            choose(2);step(2);
            assert.ok(app('phase')>0 && app('phase')<1);
            until(()=>app('phase')>.82,'early drag');
            point(-90,10,true);assert.equal(Number(get('grab')),1);
            point(-90,10,false);view(2);
            assert.deepEqual(active(),[1,2,3,4]);
            near(slot('w',1),156);near(slot('h',1),96);
            near(slot('r',2),38);near(slot('r',3),22);
            const x=slot('x',1),y=slot('y',1);
            point(x,y,true);step(2);assert.equal(Number(get('grab')),1);
            point(x+44,y-12,true);step(3);
            assert.ok(slot('x',1)>x && slot('y',1)<y);
            point(x+44,y-12,false);assert.equal(Number(get('grab')),0);
            button(4);view(0);
            checkDock();
        });
        check('Settings uses a blurred sidebar, flat rows and a modal quality picker',()=>{
            button(1);morph(1,true);
            view(1);page(1);
            assert.ok(slot('matBlur',1)>0);
            picker(5);
            const values=app('values').slice();
            click(182,84);closed();
            assert.deepEqual(app('values'),values,'A dismissal changed the slider underneath');
            picker(5);choose(4);closed();
            assert.equal(Number(get('Quality')),4);
            assert.equal(setting(5),4);
            picker(3);choose(3);closed();
            assert.equal(app('tint'),app('colors')[2]);
        });
        check('The inline value owns the full picker and the new selection returns with it',()=>{
            reset();
            const sample=()=>{
                const p=Number(app('size')), origin=Number(app('origin x')), y=Number(app('origin y'));
                const selected=Number(app('selected')), count=Number(app('count'));
                const rowY=Number(app('target y'))+34*((count+1)/2-selected);
                const left=origin-.49*Number(app('measured')), width=origin+72-left;
                const mix=(a,b)=>a+(b-a)*p;
                near(app('text left'),left);near(app('source w'),width);
                near(app('pop w'),mix(width,154));near(app('pop h'),mix(30,12+count*34));
                near(app('carry x'),mix(left,origin-64));near(app('carry y'),mix(y,rowY));
                near(Number(app('pop x'))+app('pop w')/2,mix(origin+62,origin+60));
                assert.equal(app('word'),app('options').split('|')[selected-1]);
                assert.ok(width>75 && app('carry x')>app('pop x')-app('pop w')/2);
                assert.ok(Math.abs(app('carry y')-app('pop y'))+7<app('pop h')/2);
                return {p,word:app('word'),width,x:app('carry x'),y:app('carry y')};
            };
            click(156,-117);
            const entering=[],leaving=[];
            for(let i=0;i<8;i++) {
                step();entering.push(sample()); near(app('size'),curves[5][i],.00001);
            }
            open(5);
            assert.equal(sample().word,'Balanced');
            choose(1); sample();  // the layout and ink must agree even on mouse-up
            for(let i=0;i<10;i++) {
                step();if(+app('popup')===0)break;
                leaving.push(sample());assert.equal(app('word'),'Fine');
            }
            closed();
            assert.ok(entering[0].width>leaving[0].width+10);
            assert.ok(leaving.length>=3 && leaving.at(-1).y< -110);
            report.handoff={entering,leaving};
            picker(4);choose(2);closed();picker(5);sample();click(0,150);closed();
            reset();picker(5);choose(4);closed();
            picker(3);choose(3);closed();
        });
        check('Switch, signed slider reversal and page-local Reset update the renderer',()=>{
            page(2);toggle(6);assert.equal(Number(app('power')),0);
            const x=slot('x',3), y=slot('y',3);
            point(x,y,true);assert.equal(Number(get('UI pressed id')),3);
            point(x+55,y,true);step(2);
            assert.ok(setting(7)>0);
            point(x-55,y,true);step(2);
            assert.ok(setting(7)<0);
            point(x-55,y,false);step(2);
            assert.equal(Number(get('UI pressed id')),0);
            toggle(6);assert.equal(Number(app('power')),setting(7));
            reset();assert.equal(setting(5),4);assert.equal(Number(app('power')),1);
            page(3);click(182,-72);step();
            assert.ok(setting(14)>15);assert.equal(Number(get('Join')),setting(14));reset();
        });
        check('Motion controls support immediate mode and restore spring timing',()=>{
            page(4);toggle(16);
            assert.equal(Number(app('time')),0);
            picker(19);choose(1);closed();
            click(Number(app('side'))-52,119);step();
            assert.equal(Number(app('screen')),0);
            checkDock();
            for(const [slotId,pickerId] of [[5,31],[7,32]]) {
                button(slotId);step();
                assert.equal(Number(app('amount')),1);
                assert.equal(Number(app('popup')),pickerId);
                click(90,98);step();
                assert.equal(Number(app('popup')),0);
                checkDock();
            }
            button(1);step();assert.equal(Number(app('phase')),1);page(4);
            toggle(16);near(app('time'),1.38*setting(18),.0001);
            reset();
        });
        check('Menu finish updates its material and can be reset independently',()=>{
            page(6);picker(26);choose(3);closed();
            assert.deepEqual([27,28,29,30].map(setting),[-8,40,10,2]);
            assert.equal(get('Menu color'),app('colors')[1]);
            reset();assert.equal(setting(5),4);
        });
        check('Demo preferences, mutually exclusive effects and the second demo entry work',()=>{
            page(5);picker(21);choose(3);closed();assert.equal(Number(get('Shape')),3);
            toggle(23);toggle(24);
            assert.deepEqual([setting(23),setting(24)],[0,1]);
            toggle(24);
            click(160,-124);view(2);
            until(()=>Math.abs(slot('w',1)-slot('h',1))<.1,'circle shape');
            button(4);view(0);
        });
        check('Reopening More → Background keeps Grid until Photo is selected',()=>{
            button(7);open(32);choose(1);open(33);
            assert.equal(app('options'),'Photo|Grid|Back');
            choose(2);closed();assert.equal(Number(get('Background')),2);
            button(7);open(32);choose(1);open(33);
            assert.equal(Number(app('selected')),2);
            assert.equal(Number(get('Background')),2,'Opening the submenu changed the selected background');
            choose(1);closed();assert.equal(Number(get('Background')),1);
        });
        check('Settings Back preserves the displayed configuration',()=>{
            button(1);view(1);
            click(Number(app('side'))-52,119);morph(1,false);view(0);
            assert.equal(setting(5),4);assert.equal(Number(get('Quality')),4);
            assert.deepEqual(errors,[]);
        });
        check('Each landing hands the live surface to the button under a stationary pointer',()=>{
            const samples=[];
            for(const id of [5,7,1]) {
                const {name,y}=controls[id];
                button(id);
                if(id===1) {
                    view(1);
                    click(Number(app('side'))-52,119);
                } else {
                    open(id===5?31:32);
                    click(90,98);
                }
                point(-204,y,false);
                let last=[...pose(id),slot('r',id)];
                let handoff;
                for(let frame=0;frame<80;frame++) {
                    step();
                    const current=[...pose(id),slot('r',id)];
                    if(get('UI kind')[id-1]==='Button') {
                        for(let j=0;j<5;j++) near(current[j],last[j],.8);
                        handoff={name,frame,before:last,after:current};
                        break;
                    }
                    last=current;
                }
                assert.ok(handoff,name+' did not return to the button under the pointer');
                step(20);
                near(slot('w',id),42,.1);
                near(slot('h',id),42,.1);
                near(slot('r',id),21,.1);
                samples.push({...handoff,hoverWidth:slot('w',id)});
                point(90,98,false);step(20);checkDock();
            }
            report.hoverLandings=samples;
        });
        check('Launchers settle without clipping at both limits of the Bounce setting',()=>{
            const timings=[];
            for(const bounce of [0,.7]) {
                button(1);view(1);page(4);
                click(bounce===0?93:199,37.5);step(2);near(setting(17),bounce,.00001);
                // Settings is already expanded. Follow it home before
                // opening the shorter menus with the same bounce setting.
                for(const id of [1,5,7]) {
                    if(id===1) click(Number(app('side'))-52,119);
                    else {
                        button(id);open(id===5?31:32);
                        click(90,98);
                    }
                    const widths=[];
                    for(let frame=0;frame<96;frame++) {
                        step();widths.push(slot('w',id));
                        if(get('UI kind')[id-1]==='Button')break;
                    }
                    const minimum=Math.min(...widths);
                    assert.equal(get('UI kind')[id-1],'Button');
                    near(widths.at(-1),40);
                    near(widths.at(-2),40,.5);
                    if(bounce===0) {
                        assert.ok(minimum>=39.999);
                        assert.ok(widths.every((w,i)=>i===0 || w<=widths[i-1]+.001));
                    } else {
                        assert.ok(minimum<39 && widths.at(-2)>minimum+1);
                    }
                    timings.push({name:controls[id].name,bounce,frames:widths.length,minimumWidth:minimum});
                }
            }
            button(1);view(1);page(4);reset();
            click(Number(app('side'))-52,119);view(0);
            report.bounceLimits=timings;
        });
        check('Keyboard routes leave no popup or held pointer on the home screen',()=>{
            button(5);open(31);point(90,98,false);key('n');
            assert.equal(Number(app('running')),0);
            assert.equal(Number(get('System demo')),1);
            assert.equal(get('UI kind')[0],'Tab Bar');
            key('h');view(0);
            assert.equal(Number(app('running')),1);
            assert.equal(Number(get('UI pressed id')),0);
            checkDock();
            key('c');assert.equal(Number(app('running')),0);
            assert.deepEqual(get('UI kind').slice(0,3),['Background','Button','Menu']);
            key('h');key('g');assert.equal(Number(get('UI view')),0);
            assert.equal(Number(app('running')),0);
            key('h');view(0);
            checkDock();
            assert.deepEqual(errors,[]);
        });
        check('Shortcuts, hidden rows and interrupted transitions preserve settings',()=>{
            button(1);view(1);page(1);picker(5);key('q');
            assert.equal(Number(app('selected')),setting(5));
            const quality=setting(5);
            click(-10,158);closed();
            click(-157,30);click(213,-124);step(18);
            assert.equal(Number(app('popup')),0,'Outgoing page captured a choice');
            assert.equal(Number(app('section')),2);
            key('h');view(0);assert.equal(setting(5),quality);
            assert.equal(Number(get('Quality')),quality);
            button(7);open(32);choose(1);
            click(-140,-144);open(33);
            assert.equal(Number(get('Background')),1,'Invisible child row accepted a press');
            choose(2);closed();assert.equal(Number(get('Background')),2);
            key('h');view(0);assert.equal(Number(get('Background')),2);
            assert.deepEqual(errors,[]);
        });
        delete report.current;
        report.passed=true;
    } catch(error) {
        report.state=snap();
        throw error;
    } finally { vm.stopAll(); }
}
run().catch(error=>{report.error=String(error.stack||error);report.passed=false;}).finally(()=>{
    fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report,null,2));
    process.exit(report.passed?0:1);
});
