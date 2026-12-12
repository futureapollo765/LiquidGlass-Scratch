"""Random access to exact RGB triples using the existing first blur level.

The middle sample predicts its two horizontal neighbors. One low-frequency
texel predicts the middle of each of the three strips in its 3x3 cell.
Every prediction has an exact signed correction, including at the edges.
The renderer never allocates an uncompressed cache during playback.
"""
from collections import Counter

from .glass_material import REBUILD, set_list
from .grid_rows import mod
from .menu_layers import insert_before, procs, replace_body
from .stable_pen import arg, iff
from .ui_components import UIProgram, AND, NOT, add, div, eq, floor, lt, mul, repeat, square, sub
from .ui_headroom import (BASES, BUSY, CODE, CODES, COUNT, DELTAS, EXPAND, FIRST, PACK,
                          READ, RGB, SCAN, SECOND, SOURCE, UNPAIR, _pair, _unpair)

STRIPS = COUNT // 3
CENTER = 'LG read strip %s'
TRIO = 'LG read neighbors %s'
WRITE = 'LG save middle %s'
PIN = 'LG preserve edited tones'
ENCODE = 'LG pair indices'
MIDDLE = 'LG middle'
LEFT, RIGHT = 'LG left sample', 'LG right sample'
FLAT = 'LG pair number'


def texel(strip):
    return (strip // 480) * 160 + strip % 160


def decode(lists):
    base = lists['matBlurPhoto B' if int(lists['matActiveBank'][0]) else 'matBlurPhoto']
    offsets = list(map(int, lists[DELTAS]))
    def color(c, parent):
        return parent + offsets[c] if c < len(offsets) else c - len(offsets)
    centers = (c for entry in lists[BASES] for c in _unpair(entry))
    result = []
    for k, code in enumerate(centers):
        mid = color(code, int(base[texel(k)]))
        a, b = _unpair(lists[CODES][k])
        result.extend((color(a, mid), mid, color(b, mid)))
    if len(result) != COUNT:
        raise ValueError('Incomplete photo strips')
    return result


def pack(pixels, blur):
    central, sides = [], []
    for k, i in enumerate(range(0, COUNT, 3)):
        mid = pixels[i + 1]
        central.append(mid - int(blur[texel(k)]))
        sides.extend((pixels[i] - mid, pixels[i + 2] - mid))
    # A singleton costs more as a dictionary entry plus an index than it
    # does as a literal RGB value in the same format used by the edit path.
    delta = [x for x, count in Counter(central + sides).most_common() if count>1]
    lookup = {d: k for k, d in enumerate(delta)}
    def pairs(values, colors):
        codes = (lookup.get(d,len(delta)+color) for d,color in zip(values,colors))
        return [_pair(a, b) for a, b in zip(codes, codes)]
    neighbors = (color for i,color in enumerate(pixels) if i%3!=1)
    return {BASES: pairs(central,pixels[1::3]), CODES: pairs(sides,neighbors), DELTAS: delta}


def first(n, i):
    v = n.v
    tile = add(add(mul(floor(div(sub(i, 1), 480)), 160), mod(sub(i, 1), 160)), 1)
    return [n.call(UNPAIR, n.item(BASES, floor(div(add(i, 1), 2)))),
            iff(eq(mod(i, 2), 1), [n.set(CODE, v(FIRST))], [n.set(CODE, v(SECOND))]),
            iff(lt(v(CODE), n.length(DELTAS)), [
                iff(eq(n.item('matActiveBank', 1), 0), [n.set(MIDDLE, n.item('matBlurPhoto', tile))],
                    [n.set(MIDDLE, n.item('matBlurPhoto B', tile))]),
                n.change(MIDDLE, n.item(DELTAS, add(1, v(CODE))))],
                [n.set(MIDDLE, sub(v(CODE), n.length(DELTAS)))])]


def sides(n, i):
    v = n.v
    body = [n.call(UNPAIR, n.item(CODES, i))]
    for name, lane in [(LEFT, v(FIRST)), (RIGHT, v(SECOND))]:
        body.append(iff(lt(lane, n.length(DELTAS)), [
            n.set(name, add(v(MIDDLE), n.item(DELTAS, add(1, lane))))],
            [n.set(name, sub(lane, n.length(DELTAS)))]))
    return body


def install(n):
    v = n.v
    k = arg('strip')
    first_code, second_code = v(FIRST), v(SECOND)
    # Even two literal 24-bit replacements fit comfortably below 2**53.
    encode = [iff(lt(first_code, second_code),
                  [n.set(FLAT, add(square(second_code), first_code))],
                  [n.set(FLAT, add(square(first_code), add(first_code, second_code)))])]
    pair = floor(div(add(k, 1), 2))
    literal = add(n.length(DELTAS), v(MIDDLE))
    save = [n.call(UNPAIR, n.item(BASES, pair)),
            iff(eq(mod(k, 2), 1), [n.set(FIRST, literal)], [n.set(SECOND, literal)]),
            n.call(ENCODE), n.replace(BASES, pair, v(FLAT))]
    # Retain all centers affected by a change *before* swapping blur banks.
    # A partial rebuild can be interrupted safely. A pinned color is identical
    # under either bank. Only cells whose first texel changed need any work.
    tile = v('LG tone')
    strip = v('LG row triplet')
    pin = [n.set('LG tone', 1), repeat(19200, [
        iff(NOT(eq(n.item('matBlurPhoto', tile), n.item('matBlurPhoto B', tile))), [
            n.set('LG row triplet', add(tile, mul(320, floor(div(sub(tile, 1), 160))))),
            repeat(3, [n.call(CENTER, strip), n.call(WRITE, strip), n.change('LG row triplet', 160)])]),
        n.change('LG tone', 1)])]
    for name, code, y in [(CENTER, first(n,k), 8000), (TRIO, sides(n,k), 9800), (WRITE, save, 11800),
                          (PIN, pin, 13200), (ENCODE, encode, 15700)]:
        n.define(name, code, (137000, y))
    swaps = [j for j in procs(n, n.definition(REBUILD), 'data_replaceitemoflist')
             if n.blocks[j]['fields']['LIST'][0] == 'matActiveBank']
    if len(swaps) != 1:
        raise ValueError('Expected one atomic material bank swap')
    insert_before(n, swaps[0], [iff(eq(v('matBuildBG'), 1), [n.call(PIN)])])

    i = arg('index')
    idx = v('LG strip index')
    lane = mod(i, 3)
    replace_body(n, READ, [iff(eq(n.length(SOURCE), COUNT), [n.set(RGB, n.item(SOURCE, i))], [
        n.set('LG strip index', floor(div(add(i, 2), 3))), n.call(CENTER, idx),
        iff(eq(lane, 2), [n.set(RGB, v(MIDDLE))], [
            n.call(TRIO, idx), iff(eq(lane, 1), [n.set(RGB, v(LEFT))], [n.set(RGB, v(RIGHT))])])])])
    j, scan = v('LG edit strip'), v(SCAN)
    def sweep(commands):
        return [n.set(BUSY, 1), n.set('LG edit strip', 1), n.set(SCAN, 1),
                repeat(STRIPS, [n.call(CENTER, j), n.call(TRIO, j), *commands,
                                n.change('LG edit strip', 1), n.change(SCAN, 3)]), n.set(BUSY, 0)]
    expand = sweep([n.add(SOURCE, v(name)) for name in (LEFT, MIDDLE, RIGHT)])
    replace_body(n, EXPAND, [iff(AND(eq(v(BUSY), 0), lt(n.length(SOURCE), COUNT)),
                                 [n.clear(SOURCE), *expand])])
    a, b, c = (n.item(SOURCE, add(scan, p)) for p in range(3))
    changed = NOT(AND(eq(a, v(LEFT)), AND(eq(b, v(MIDDLE)), eq(c, v(RIGHT)))))
    # Replace the entire strip on edits. Updating just the center would also
    # recolor its neighbors. The full edit buffer remains live until commit.
    edits = sweep([iff(changed, [
        n.set(MIDDLE, b), n.call(WRITE, j),
        n.set(FIRST, add(n.length(DELTAS), a)), n.set(SECOND, add(n.length(DELTAS), c)),
        n.call(ENCODE), n.replace(CODES, j, v(FLAT))])])
    replace_body(n, PACK, [iff(AND(eq(v(BUSY), 0), eq(n.length(SOURCE), COUNT)), [*edits, n.clear(SOURCE)])])


def compact_strips(target, studio):
    from .ui_headroom import logical_photo
    n = UIProgram(target, exporting=not studio)
    lists = dict(target['lists'].values())
    if CENTER in n.procs or lists[SOURCE] or lists['matLevelStep'][0] != 3:
        return
    pixels = logical_photo(lists)
    blur = lists['matBlurPhoto B' if int(lists['matActiveBank'][0]) else 'matBlurPhoto']
    compressed = pack(pixels, blur)
    if decode({**lists, **compressed}) != pixels:
        raise ValueError('Photo strips failed the lossless comparison.')
    for name, values in compressed.items():
        set_list(n, name, values)
    for code in (CENTER, TRIO, WRITE, PIN, ENCODE):
        n.declare(code, () if code in (PIN, ENCODE) else ('strip',))
    install(n)
