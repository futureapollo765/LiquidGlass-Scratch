/** Independent interpretation of the saved 480 × 360 calibration-grid source. */
const assert = require('node:assert/strict');
const width = 480, height = 360;

function gridPixel(stored, rows, logicalIndex, compact) {
    assert.ok(Number.isInteger(logicalIndex) && logicalIndex >= 1 && logicalIndex <= width * height);
    if (stored.length === width * height) return stored[logicalIndex - 1];
    if (compact) stored = compact();
    assert.equal(stored.length % width, 0, 'Compressed RGB rows must be complete');
    const map = rows();
    assert.equal(map.length, height, 'Grid row map must cover the logical stage');
    const row = Number(map[Math.floor((logicalIndex - 1) / width)]);
    assert.ok(Number.isInteger(row) && row >= 1 && row <= stored.length / width, 'Invalid compact row ordinal');
    return stored[(row - 1) * width + ((logicalIndex - 1) % width)];
}

function logicalGrid(stored, rows, compact) {
    if (stored.length === width * height) return stored;
    if (compact) stored = compact();
    const map = rows();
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
    assert.equal(bases.length, width * height / 16);
    assert.equal(codes.length, width * height);
    return index => {
        const i = index - 1, code = Number(codes[i]);
        if (code < 0) return -1 - code;
        const x = i % width, y = Math.floor(i / width);
        const tile = Math.floor(y / 4) * (width / 4) + Math.floor(x / 4);
        return Number(bases[tile]) + Number(deltas[code - 1]);
    };
}

function logicalPhoto(get) {
    const read = photoReader(get);
    return Array.from({length:width * height}, (_, i) => read(i + 1));
}
module.exports = {gridPixel, logicalGrid, photoReader, logicalPhoto};
