#!/usr/bin/env node
/** Probe both ends of the actual signed-distance contour through a grip reversal. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const H = require('./vm_harness.cjs');
const [file, output] = process.argv.slice(2);
if (!output) throw Error('Usage: node test_safe_geometry.cjs Studio.sb3 report.json');
const report = {runs: []};
const near = (x, y) => assert.ok(Math.abs(x-y) < 1e-6, `Expected ${y}, got ${x}`);

async function run(compiler) {
    const vm = await H.loadProject(file, {compiler});
    vm.setCompilerOptions({enabled:compiler});
    const target = vm.runtime.targets.find(t=>t.getName()==='Liquid Glass');
    const proto = Object.values(target.blocks._blocks).find(b=>b.opcode==='procedures_prototype' &&
        b.mutation.proccode.startsWith('Glass %s ')).mutation;
    const names = JSON.parse(proto.argumentnames);
    const call = (name,...args)=>H.invoke(vm,'Liquid Glass',name,args);
    const get = name=>H.getVariable(vm,'Liquid Glass',name).value;
    const at = name=>Number(get(name)[0]);
    const put = (name,value)=>{get(name)[0]=value;};
    const mouse = (x,y,isDown)=>vm.postIOData('mouse',{x:x+240,y:180-y,canvasWidth:480,canvasHeight:360,isDown});
    const glass = (width,shape) => {
        const values = {id:1,x:0,y:0,width,height:-34,shape,radius:7,spring:18,damping:.85,
                        transition:0,drag:1,pull:1,quality:4};
        call(proto.proccode,...names.map(name=>values[name]??0));
    };
    const snapshot = {compiler, poses:0, points:0};
    for (const shape of ['capsule','circle','rectangle']) {
        call('LG initialize');
        mouse(0,0,false); glass(-118,shape); call('LG advance');
        mouse(0,0,true); call('LG advance'); near(get('grab'),1);
        for (const width of [-118,-34,-8,-1,0,1,8,34,118,72,12,-12,-72,-118]) {
            mouse(width,width/3,true);
            glass(width,shape); call('LG advance');
            near(get('grab'),1);
            const w=at('w'), h=at('h'), r=at('r');
            near(w,Math.max(8,Math.abs(width)));
            near(h,shape==='circle'?w:34);
            near(r,Math.min(w/2,h/2,shape==='rectangle'?7:Infinity));
            assert.ok(r>0 && at('scaleX')>0 && at('scaleY')>0);
            // A point 45 degrees around each end must be on the contour in
            // the same deformed coordinates that the Pen rasterizer receives.
            const sx=at('amp')>.02?at('scaleX'):1, sy=at('amp')>.02?at('scaleY'):1;
            for (const sign of [-1,1]) {
                call('LG shape %s %s %s',1,at('x')+sign*sx*(w/2-r+r/Math.SQRT2),
                     at('y')+sy*(h/2-r+r/Math.SQRT2));
                near(get('sd'),0);
                assert.ok(sign*get('nx')>0 && get('ny')>0);
                snapshot.points++;
            }
            snapshot.poses++;
        }
        mouse(0,0,false); call('LG advance');
    }

    call('LG initialize');
    // Sample the first peak of the real maximally bouncy menu spring.
    call('UI advance spring position %s velocity %s target %s seconds %s bounce %s elapsed %s',
         0,0,1,1,.70,.5/Math.sqrt(1-.3**2));
    const peak = Number(get('UI spring p'));
    assert.ok(peak>1.35 && peak<1.38);
    put('UI growth progress',peak); put('UI travel progress',peak);
    put('UI row height',34); put('UI menu root rows',3); put('UI menu open fade',1);
    call('UI menu layout %s at x %s y %s launcher %s width %s height %s radius %s panel %s alignment %s expanded x %s expanded y %s',
         1,0,0,'capsule',-110,-40,2,-170,'bottom center',0,0);
    snapshot.springPeak=peak;
    snapshot.rootRadius=Number(get('UI blended radius'));
    assert.ok(get('UI width')>170 && get('UI height')>136,'Preserve size overshoot');
    put('w',170); put('h',136); put('scaleX',1); put('scaleY',1);
    call('UI panels %s options %s width %s radius %s',1,'A>B|A>C',-170,2);
    snapshot.layoutWidth=at('UI menu panel width');
    call('UI push %s path %s from %s row %s',1,'A',0,1);
    put('UI layer rows',2); put('UI layer p',peak); put('UI layer travel p',peak);
    call('UI grow sheet %s owner %s width %s radius %s',1,1,-170,2);
    snapshot.childRadius=at('UI layer r');
    assert.ok(at('UI layer w')>178 && at('UI layer h')>102,'Preserve sheet overshoot');
    report.runs.push(snapshot);
    near(snapshot.rootRadius,2); near(snapshot.childRadius,2); near(snapshot.layoutWidth,170);
    call('UI grow sheet %s owner %s width %s radius %s',1,1,170,0);
    near(at('UI layer r'),0); // explicitly square corners remain available
    vm.stopAll();
}
(async()=>{await run(true);await run(false);report.passed=true;})()
.catch(e=>{report.passed=false;report.error=e.stack;process.exitCode=1;})
.finally(()=>{fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n'); console.log(JSON.stringify(report));process.exit(process.exitCode||0);});
