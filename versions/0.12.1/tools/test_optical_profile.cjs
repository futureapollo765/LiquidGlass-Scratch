#!/usr/bin/env node
/** Independent angular calculation, without using a table from the project. */
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const H = require('./vm_harness.cjs');

function continuous(u) {
    const x = .94 * u;
    const slope = Math.pow(x, 1.4) / Math.pow(1 - Math.pow(x, 2.4), 1.4 / 2.4);
    const alpha = Math.atan2(slope, 1);
    const beta = Math.asin(slope / (1.46 * Math.hypot(slope, 1)));
    return (1.72 + Math.pow(1 - Math.pow(x, 2.4), 1 / 2.4)) * Math.tan(alpha - beta);
}

function expected(profile, band, distance, strength, interpolate = true) {
    if (band <= 0 || strength === 0) return 0;
    if (profile === 'EffOnly') return Math.max(0, band + distance) ** 2 * strength / 10;
    const width = band * 32 / Math.hypot(band, 32);
    const u = Math.max(0, Math.min(1, 1 + distance / width));
    if (!interpolate) return width * strength * continuous(u);
    const lo = Math.floor(u * 128);
    const f = u * 128 - lo;
    const endpoint = k => Number(continuous(Math.min(128, k) / 128).toFixed(7));
    return width * strength * ((1 - f) * endpoint(lo) + f * endpoint(lo + 1));
}
module.exports = {expected};

async function run(file, compiler) {
    const vm = await H.loadProject(file, {compiler});
    vm.setCompilerOptions({enabled: compiler});
    const call = (code, ...args) => H.invoke(vm, 'Liquid Glass', code, args, {maxMilliseconds:120000});
    const get = id => H.getVariable(vm, 'Liquid Glass', id).value;
    const set = (id, value) => { H.getVariable(vm, 'Liquid Glass', id).value = value; };
    const near = (actual, desired, eps=1e-6) => assert.ok(Math.abs(actual - desired) < eps, actual + ' != ' + desired);
    call('LG initialize');
    assert.equal(get('LG lens profile'), 'Liquid');
    const profiles = [], samples = [];
    for (const profile of ['Liquid', 'EffOnly']) {
        call('Lens profile %s',profile);
        assert.equal(get('LG lens profile'),profile);
        let count = 0, maxError = 0;
        for (const b of [0, 2, 9.5, 10, 23, 40, 71, 150]) {
            let previous = Infinity;
            for (const depth of [-.5, 0, .125, .5, 1, 2, 4, 6, 9, 12, 16, 24, 36, 160]) {
                for (const strength of [1, -1.5, 0, 3]) {
                    call('LG bend band %s distance %s strength %s',b,-depth,strength);
                    const offset = get('LG displacement');
                    near(offset,expected(profile,b,-depth,strength));
                    const error = Math.abs(offset - expected(profile,b,-depth,strength,false));
                    maxError = Math.max(error,maxError);
                    assert.ok(error < .08);
                    assert.ok(get('LG focus') > 0 && get('LG focus') <= 1);
                    const u = b ? Math.max(0, Math.min(1, 1-depth*Math.hypot(b,32)/(32*b))) : 0;
                    near(get('LG focus'),profile==='EffOnly' ? 1 : 1 - .9*u*u*(3-2*u)*Math.min(Math.abs(strength),1));
                    if (strength === 1) {
                        assert.ok(previous >= offset && offset >= 0);
                        previous = offset;
                        if (profile === 'Liquid') assert.ok(offset < 41);
                        if ([10,40,71].includes(b) && [0,2,6,12,24].includes(depth))
                            samples.push({profile,band:b,depth,offset,focus:get('LG focus')});
                    }
                    count++;
                }
            }
        }
        profiles.push({profile,count,maxError});
    }
    call('Lens profile %s','unknown');
    assert.equal(get('LG lens profile'),'Liquid');
    // An entirely stationary panel over moving content must invalidate the
    // previous frame and use the same inverse transform as the stage stamp.
    call('LG initialize');
    set('UI view',1); set('Background',2);
    const target = vm.runtime.targets.find(t=>t.getName()==='Liquid Glass');
    const block = Object.values(target.blocks._blocks).find(b=>b.opcode==='procedures_prototype'
        && b.mutation.proccode.startsWith('Background %s ')).mutation;
    const values = {id:1,x:0,y:0,width:60,height:48,radius:10,reflection:.5,distortion:1,edge:0,
        highlight:0,tint:0,brightness:0,transparency:100,blur:0,quality:2};
    const defaults = JSON.parse(block.argumentdefaults);
    let lines = 0, colors = [];
    vm.runtime.renderer={createPenSkin:()=>1,createDrawable:()=>2,updateDrawableSkinId(){},pick:()=>-1,draw(){},
        penClear(){},penPoint(){},penStamp(){},penLine(_,attr,x,y,u,v){
            if(y===v && attr.diameter>=1 && attr.color4f[3]>.99){
                lines++;
                colors.push(attr.color4f.slice(0,3).map(c=>Math.round(c*255)).join(','));
            }
        }};
    const images = [];
    for (const [x,y,z,profile] of [[0,0,100,'Liquid'],[0,0,150,'Liquid'],[25,-15,150,'Liquid'],
           [25,-15,150,'EffOnly'], [25,-15,150,'Liquid'], [999,-999,200,'Liquid'],[0,0,100,'Liquid']]) {
        call('UI begin');
        call('Backdrop x %s y %s zoom %s', x,y,z);
        call('Lens profile %s',profile);
        call(block.proccode,...JSON.parse(block.argumentnames).map((k,j)=>values[k]??defaults[j]));
        call('LG advance'); call('UI settle');
        lines=0;colors=[];
        call('LG render');
        assert.ok(lines > 50,'Missing stage repaint');
        const digest = crypto.createHash('sha256').update(colors.join('|')).digest('hex');
        const zoom=Math.min(1.5,z/100), px=Math.min(x,240*(zoom-1)), py=Math.max(y,-180*(zoom-1));
        near(get('LG view x'),px); near(get('LG view y'),py); near(get('LG view scale'),zoom);
        call('LG material sample x %s y %s blur %s background %s',20,-12,2,2);
        near(get('matTexX'),240+(20-px)/zoom);
        near(get('matTexY'),179-(-12-py)/zoom);
        images.push({px,py,zoom,profile,lines,digest});
    }
    assert.equal(images[0].digest,images.at(-1).digest);
    assert.equal(images[2].digest,images[4].digest);
    assert.equal(new Set(images.map(i=>i.digest)).size,5);
    vm.stopAll();
    return {compiler,profiles,samples,images};
}

if (require.main === module) {
    const [file,path] = process.argv.slice(2);
    const report = {sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'),runs:[]};
    (async()=>{for(const compiler of [true,false])report.runs.push(await run(file,compiler));
        report.passed=true;})().catch(e=>{console.error(e);report.error=String(e);report.passed=false;})
        .finally(()=>{fs.writeFileSync(path,JSON.stringify(report,null,2)+'\n');process.exit(report.passed?0:1);});
}
