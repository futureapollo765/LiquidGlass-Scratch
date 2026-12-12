/** Independent interpretation of the saved 480 × 360 calibration-grid source. */
const assert = require('node:assert/strict');
const width = 480, height = 360;

function gridPixel(stored, rows, logicalIndex, compact) {
    assert.ok(Number.isInteger(logicalIndex) && logicalIndex >= 1 && logicalIndex <= width * height);
    if (stored.length === width * height) return stored[logicalIndex - 1];
    if (compact) stored = compact();
    assert.equal(stored.length % width, 0, 'Compressed RGB rows must be complete');
    const map = rows();
    if (map.length === height * 2) {
        const y = Math.floor((logicalIndex - 1) / width), x = (logicalIndex - 1) % width;
        const row = Number(map[y]), col = Number(stored[x]);
        if (row < 0) {
            assert.ok(-row >= width && -row + width <= stored.length);
            return stored[x - row];
        }
        return Math.max(col, row) > 10000000 ? Math.max(col, row) : col + row;
    }
    assert.equal(map.length, height, 'Grid row map must cover the logical stage');
    const row = Number(map[Math.floor((logicalIndex - 1) / width)]);
    assert.ok(Number.isInteger(row) && row >= 1 && row <= stored.length / width, 'Invalid compact row ordinal');
    return stored[(row - 1) * width + ((logicalIndex - 1) % width)];
}

function logicalGrid(stored, rows, compact) {
    if (stored.length === width * height) return stored;
    if (compact) stored = compact();
    const map = rows();
    if (map.length === height * 2) {
        return Array.from({length: width * height}, (_, i) => gridPixel(stored, () => map, i + 1));
    }
    assert.equal(map.length,height);
    const full = [];
    for (let y=0; y<height; y++) {
        gridPixel(stored, () => map, y * width + 1);
        const offset = (Number(map[y]) - 1) * width;
        full.push(...stored.slice(offset, offset + width));
    }
    return full;
}
// The photo can be an expanded editor list, or a tile base plus a signed
// dictionary delta. Negative indices encode individual pixel edits.
function photoReader(get) {
    const full = get('Original RGB');
    if (full.length === width * height) return index => full[index - 1];
    const bases = get('LG photo bases'), deltas = get('LG photo deltas'), codes = get('LG photo indices');
    if (codes.length === width * height / 3) {
        const row = get(Number(get('matActiveBank')[0]) ? 'matBlurPhoto B' : 'matBlurPhoto');
        let packed = false;
        try { packed = get('LG tone column')?.length === 160; } catch { /* earlier releases */ }
        const lane = (p, right) => {
            const r = Math.floor(Math.sqrt(p)), s = p-r*r;
            return s < r ? (right ? r : s) : (right ? s-r : r);
        };
        const color = (c, ref) => c < deltas.length ? ref+Number(deltas[c]) : c-deltas.length;
        assert.equal(bases.length, width * height / 6);
        return index => {
            const k = Math.floor((index-1)/3);
            const tile = 160*Math.floor(k/480) + k%160;
            let tone = Number(row[tile]);
            if (packed) {
                const parent = 19200 + 60*Math.floor(Math.floor(tile/160)*3/8) + Math.floor((tile%160)*3/8);
                tone = color(tone,Number(row[parent]));
            }
            const center = color(lane(bases[Math.floor(k/2)], k%2), tone);
            return index%3===2 ? center : color(lane(codes[k], index%3===0), center);
        };
    }
    assert.equal(bases.length, width * height / 16);
    const paired = codes.length === width * height / 2;
    if (!paired) assert.equal(codes.length, width * height);
    return index => {
        const i = index - 1;
        let code;
        if (paired) {
            const pair = Number(codes[Math.floor(i/2)]);
            const side = Math.floor(Math.sqrt(pair)), remainder = pair - side*side;
            const first = i % 2 === 0;
            code = remainder < side ? (first ? remainder : side) : (first ? side : remainder-side);
            if (code >= deltas.length) return code-deltas.length;
        } else {
            code = Number(codes[i])-1;
            if (code < 0) return -2-code;
        }
        const x = i % width, y = Math.floor(i / width);
        const tile = Math.floor(y / 4) * (width / 4) + Math.floor(x / 4);
        return Number(bases[tile]) + Number(deltas[code]);
    };
}

function logicalPhoto(get) {
    const read = photoReader(get);
    return Array.from({length:width * height}, (_, i) => read(i + 1));
}
module.exports = {gridPixel, logicalGrid, photoReader, logicalPhoto};

// Exercise native Scratch editing on a disposable VM, including a major
// line, a minor line and the last row. Restoring all pixels must also free
// every changed scanline and return to the original compact representation.
if (require.main === module) {
    const H = require('./vm_harness.cjs');
    const fs = require('node:fs');
    const crypto = require('node:crypto');
    const [file, output] = process.argv.slice(2);
    if (!output) throw Error('Usage: node tools/test_grid_pixels.cjs Studio.sb3 report.json');
    const report = {sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'), runs:[]};
    (async () => {
        const vm = await H.loadProject(file, {compiler:true});
        const get = name => H.getVariable(vm, 'Liquid Glass', name).value;
        const call = (name,...args) => H.invoke(vm, 'Liquid Glass', name, args, {maxMilliseconds:90000});
        const full = () => logicalGrid(get('Grid RGB'), () => get('LG grid rows'), () => get('LG grid pixels')).map(Number);
        const grid = full();
        const edits = [[0,0],[1,0xffffff],[479,0xa0d3e5],[480,0x00ff00],[962,0xffffff],[24*480+2,0],[172799,0]];
        const read = (state, expected) => {
            assert.equal(get('Grid RGB').length,0);
            assert.deepEqual(full(),expected);
            for (const compiler of [true,false]) {
                vm.setCompilerOptions({enabled:compiler});
                for (const i of [0,1,2,478,479,480,959,960,961,962,998,1919,1920,24*480+2,172798,172799]) {
                    call('LG grid pixel %s',i+1);
                    assert.equal(Number(get('color')),expected[i], 'Grid index '+i);
                }
            }
            vm.setCompilerOptions({enabled:true});
            const bytes=Buffer.byteLength(vm.toJSON());
            assert.ok(bytes<5e6, 'Native grid save exceeds 5 MB');
            report.runs.push({state, pixels:expected.length, bytes, storedSamples:get('LG grid pixels').length});
        };
        read('original',grid);
        const changed=grid.slice();
        for (const [i,val] of edits) changed[i]=val;
        for (const [state, before, after] of [['edited',grid,changed],['restored',changed,grid]]) {
            call('LG expand grid for editing');
            assert.deepEqual(get('Grid RGB').map(Number),before);
            for (const [i] of edits) get('Grid RGB')[i]=after[i];
            call('LG pack grid rows');
            read(state,after);
        }
        assert.equal(report.runs[0].storedSamples,report.runs[2].storedSamples);
        vm.stopAll();
        report.passed=true;
    })().catch(e=>{report.passed=false; report.error=String(e);}).finally(()=>{
        fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
        console.log(JSON.stringify(report));
        process.exit(report.passed ? 0 : 1);
    });
}
