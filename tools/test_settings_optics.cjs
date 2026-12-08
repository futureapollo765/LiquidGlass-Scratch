#!/usr/bin/env node
/** Probe the native displaced-coordinate sampler in both TurboWarp engines. */
const H = require('./vm_harness.cjs');
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const [file,output] = process.argv.slice(2);
const report = {sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'), modes:[]};
async function probe(compiler) {
    const vm = await H.loadProject(file,{compiler});
    vm.setCompilerOptions({enabled:compiler});
    try {
        const target=vm.runtime.targets.find(t=>t.getName()==='Liquid Glass');
        const vars=new Map(Object.values(target.variables).map(v=>[v.name,v]));
        const get=k=>vars.get(k).value;
        const set=(k,value)=>vars.get(k).value=value;
        const call=(name,...args)=>H.invoke(vm,'Liquid Glass',name,args,{maxMilliseconds:45000});
        call('LG initialize');call('App defaults');
        set('App column',80);set('App section',1);set('App panel slot',8);set('App popup',5);
        get('UI indicator')[1]=.5;get('UI indicator')[2]=.64;get('UI enabled').fill(1);
        function sample(x,y) {
            call('Settings sample glass x %s y %s',x,y);
            return ['R','G','B'].map(get).map(Number);
        }
        const probes=[
            [125,-117,[57,57,61]], [80,114,[23,23,27]], [100,89,[66,181,255]],
            [146,89,[252,253,255]], [156,-117,[57,57,61]], [220,-96,[23,23,27]], [192,121,[53,54,58]]
        ];
        for(const background of [1,2]) {
            set('Background',background);set('shadeMatBlur',0);
            for(const [x,y,expected] of probes) assert.deepEqual(sample(x,y),expected);
        }
        const ink=[];
        for(const blur of [0,4,6,12]) {
            set('shadeMatBlur',blur);
            const line=Array.from({length:42},(_,i)=>sample(i+135,-65.5)[0]);
            ink.push(Math.max(...line));
            assert.ok(Math.max(...line)>66);
            assert.deepEqual(sample(156,-117),[57,57,61],'The moving word leaked into the underlay');
        }
        assert.ok(ink[0]>ink[2] && ink[2]>ink[3]);
        set('shadeMatBlur',0);set('App section',2);get('UI indicator')[1]=1;get('UI dye')[1]=1;
        assert.deepEqual(sample(188,89),[252,253,255]);assert.deepEqual(sample(163,89),[52,199,89]);
        report.modes.push({compiler,probes,peakInkAtBlur0_4_6_12:ink});
    } finally { vm.stopAll(); }
}
(async()=>{
    for(const compiler of [true,false]) await probe(compiler);
    report.passed=true;
    fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
})().then(()=>process.exit(0)).catch(e=>{console.error(e);process.exit(1)});
