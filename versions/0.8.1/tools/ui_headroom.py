"""Losslessly store the photo as 4x4 tile bases and a dictionary of RGB deltas.

Each stage pixel remains directly addressable in native Scratch. No unpack step
is needed at startup or during rendering, so saving a running project retains
the space savings. A full Original RGB list still overrides the packed photo.
"""
from collections import Counter

from .grid_rows import mod
from .menu_layers import insert_before
from .stable_pen import arg, iff
from .ui_components import UIProgram, AND, NOT, add, div, eq, floor, lt, mul, repeat, sub

W, H, TILE = 480, 360, 4
COUNT = W * H
SOURCE = 'Original RGB'
BASES, DELTAS, CODES = 'LG photo bases', 'LG photo deltas', 'LG photo indices'
READ = 'LG photo pixel %s'
EXPAND = 'LG expand photo for editing'
PACK = 'LG pack photo edits'
RGB, CODE, SCAN, BUSY = 'LG photo RGB', 'LG photo code', 'LG photo scan', 'LG photo working'


def _tile(i):
    return i // (W * TILE) * (W // TILE) + (i % W) // TILE


def logical_photo(lists):
    """Read either an editor's full list or the lossless compact representation."""
    if len(lists[SOURCE]) == COUNT:
        return list(map(int, lists[SOURCE]))
    if len(lists[CODES]) != COUNT or len(lists[BASES]) != COUNT // (TILE * TILE):
        raise ValueError('Incomplete photo tables')
    bases, deltas = lists[BASES], lists[DELTAS]
    result = []
    for i, code in enumerate(map(int, lists[CODES])):
        if code == 0 or code > len(deltas):
            raise ValueError('Invalid photo index')
        result.append(-1 - code if code < 0 else int(bases[_tile(i)]) + int(deltas[code - 1]))
    return result


def _pack(lists):
    full = lists[SOURCE]
    if len(full) != COUNT:
        raise ValueError('Expected a full-size Original RGB photo')
    pixels = list(map(int, full))
    if any(not 0 <= p <= 0xffffff or p != float(raw) for p, raw in zip(pixels, full)):
        raise ValueError('Unexpected photo color')
    half = TILE // 2
    bases = [pixels[(y + half) * W + x + half]
             for y in range(0, H, TILE) for x in range(0, W, TILE)]
    delta = [pixel - bases[_tile(i)] for i, pixel in enumerate(pixels)]
    # Frequent deltas get the fewest decimal digits in uncompressed project.json.
    deltas = [value for value, _ in Counter(delta).most_common()]
    lookup = {value: i for i, value in enumerate(deltas, 1)}
    packed = {SOURCE: [], BASES: bases, DELTAS: deltas, CODES: [lookup[d] for d in delta]}
    if logical_photo(packed) != pixels:
        raise ValueError('Photo failed lossless round trip')
    return packed


def _decode(n, index):
    zero = sub(index, 1)
    tile = add(1, add(mul(floor(div(zero, W * TILE)), W // TILE),
                      floor(div(mod(zero, W), TILE))))
    # Negative entries are direct replacements stored by the Scratch editor.
    # Using -(RGB + 1) reserves a representation for pure black.
    return [n.set(CODE, n.item(CODES, index)),
            iff(lt(n.v(CODE), 0), [n.set(RGB, sub(-1, n.v(CODE)))],
                [n.set(RGB, add(n.item(BASES, tile), n.item(DELTAS, n.v(CODE))))])]


def compact_ui(target, document, studio):
    """Migrate either the Studio or the importable component before shortening IDs."""
    n = UIProgram(target, exporting=not studio)
    lists = {name: values for name, values in target['lists'].values()}
    if READ in n.procs:
        logical_photo(lists)
        return
    packed = _pack(lists)
    for name, values in packed.items():
        target['lists'][n.storage(name, True)[1]][1] = values

    # Redirect raw, filtered, refraction and blur-generator lookups without
    # changing their coordinate math or the destination of each assignment.
    reads = [(key, b) for key, b in n.blocks.items() if isinstance(b, dict)
             and b['opcode'] == 'data_itemoflist' and b['fields']['LIST'][0] == SOURCE]
    if len(reads) < 4:
        raise ValueError('Missing original photo sample sites')
    n.declare(READ, ('index',))
    for key, read in reads:
        parent = n.blocks[read['parent']]
        if parent['opcode'] != 'data_setvariableto' or parent['inputs']['VALUE'][1] != key:
            raise ValueError('Unexpected Original RGB input')
        binding = read['inputs'].pop('INDEX')
        insert_before(n, read['parent'], [n.call(READ, 1)])
        call_id = parent['parent']
        inputs = n.blocks[call_id]['inputs']
        inputs[next(iter(inputs))] = binding
        if isinstance(binding[1], str):
            n.blocks[binding[1]]['parent'] = call_id
        parent['inputs']['VALUE'] = [2, n.v(RGB)]
        n.remove(key)

    n.define(READ, [iff(eq(n.length(SOURCE), COUNT),
                        [n.set(RGB, n.item(SOURCE, arg('index')))],
                        _decode(n, arg('index')))], (130000, 8000))
    n.declare(EXPAND, ())
    n.declare(PACK, ())
    available = eq(n.v(BUSY), 0)
    i = n.v(SCAN)
    n.define(EXPAND, [iff(AND(available, lt(n.length(SOURCE), COUNT)), [
        n.set(BUSY, 1), n.clear(SOURCE), n.set(SCAN, 1),
        repeat(COUNT, [*_decode(n, i), n.add(SOURCE, n.v(RGB)), n.change(SCAN, 1)]),
        n.set(BUSY, 0)])], (130000, 10000))

    # Keep the override live until all edits have been committed. A reader
    # cannot see a partially rewritten image even when Scratch yields.
    edited = n.item(SOURCE, i)
    n.define(PACK, [iff(AND(available, eq(n.length(SOURCE), COUNT)), [
        n.set(BUSY, 1), n.set(SCAN, 1),
        repeat(COUNT, [*_decode(n, i),
                       iff(NOT(eq(edited, n.v(RGB))), [n.replace(CODES, i, sub(-1, edited))]),
                       n.change(SCAN, 1)]),
        n.clear(SOURCE), n.set(BUSY, 0)])], (130000, 12000))
    rebuild = n.definition('LG rebuild blur %s')
    n.attach(n.sequence(rebuild)[-1], [iff(eq(arg('background'), 1), [n.call(PACK)])], None)
    init = n.definition('LG initialize')
    n.attach(n.sequence(init)[-1], [n.set(BUSY, 0)], None)
