#!/usr/bin/env node
/** Probe the native sampler coordinates on both caps and the flat edge. */
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const H = require('./vm_harness.cjs');
const {expected} = require('./test_optical_profile.cjs');
const [file, path] = process.argv.slice(2);
const report = {sha256: crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'), runs: []};
const near = (observed, expected) => assert.ok(Math.abs(observed - expected) < 1e-5,
    'Sample coordinate ' + observed + ' differs from ' + expected);
async function run(compiler,profile) {
    const vm = await H.loadProject(file, {compiler});
    const call = (name, ...args) => H.invoke(vm, 'Liquid Glass', name, args);
    const v = name => H.getVariable(vm, 'Liquid Glass', name);
    const set = (name, value) => {v(name).value = value;};
    vm.setCompilerOptions({enabled: compiler});
    call('LG initialize');
    call('Lens profile %s',profile);
    for (const [name, value] of Object.entries({'UI thumb x':0,'UI switch y':0,'UI thumb width':58,
        'UI thumb height':38,'UI optical band':9.5,'UI optical step':2,'UI optical blur':4,'UI ink opacity':1})) {
        set(name,value);
    }
    const samples=[];
    for (const strength of [0,1,-1,2]) {
        set('UI optical strength',strength);
        for (const [x,y] of [[26,0],[-26,0],[19.6,12.8],[-19.6,-12.8],[3,16],[0,-16],[0,0]]) {
            set('UI chord y',y);
            call('UI transmit glass from %s to %s',x-.5,x+.5);
            const dx=x-Math.min(10,Math.max(-10,x)), radius=Math.hypot(dx,y);
            const offset=expected(profile,9.5,radius-19,strength);
            const u=v('matTexX').value-240, w=179-v('matTexY').value;
            near(v('UI switch offset').value,offset);
            near(u,x-dx*offset/(radius||1));
            near(w,y-y*offset/(radius||1));
            samples.push({x,y,strength,offset,u,w});
        }
    }
    const sliderSamples=[];
    set('UI optical strength',1);
    set('UI thumb width',57);
    set('UI rail origin',-45);
    set('UI track span',90);
    set('UI filled',45);
    for (const mode of [1,2]) {
        set('UI lens mode',mode);
        for (const [x,y] of [[0,0],[2,2],[2.5,2],[26,0],[-26,0],[-25,3.6],[0,-16],[0,16]]) {
            set('UI chord y',y);
            call('UI transmit glass from %s to %s',x-.5,x+.5);
            const dx=x-Math.min(9.5,Math.max(-9.5,x)), radius=Math.hypot(dx,y);
            const offset=expected(profile,9.5,radius-19,1);
            const u=x-dx*offset/(radius||1), w=y-y*offset/(radius||1);
            near(v('matTexX').value-240,mode===1?u:w);
            near(179-v('matTexY').value,mode===1?w:u);
            const blue=v('UI glass RGB').value===0x42B5FF;
            assert.equal(blue,Math.hypot(Math.max(0,u),w)<3,'Projected slider fill lost its round end');
            sliderSamples.push({mode,x,y,u,w,blue});
        }
    }
    report.runs.push({compiler,profile,samples,sliderSamples});
    vm.stopAll();
}
(async()=>{for(const profile of ['Liquid','EffOnly']){await run(true,profile);await run(false,profile);}report.passed=true;})()
    .catch(e=>{report.passed=false; report.error=String(e);})
    .finally(()=>{fs.writeFileSync(path,JSON.stringify(report,null,2)+'\n');process.exit(report.passed?0:1);});
