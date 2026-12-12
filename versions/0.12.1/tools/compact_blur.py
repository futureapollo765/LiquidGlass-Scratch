"""Share identical color channels in the four prefiltered grid levels.

The red and blue samples repeat across rows, and green repeats across
columns. Keep the exact tuples produced by the original Gaussian filters,
including their rounded edge samples. Custom grids rebuilt in Scratch can
still use either full-size material bank.
"""
from .glass_material import LEVEL, grid_sample, rgb, set_list
from .grid_rows import mod
from .menu_layers import replace_body
from .stable_pen import arg, iff
from .ui_components import UIProgram, add, div, eq, floor, gt, mul, sub


TAP = 'LG mix blur tap %s weight %s'
RB, GREEN = 'LG grid red blue', 'LG grid green'
ROWS, COLS = 'LG grid blur rows', 'LG grid blur columns'
START_ROW, START_COL = 'LG grid blur first row', 'LG grid blur first column'


def pack_levels(lists):
    data = lists['matBlurGrid']
    bank = {name: [] for name in (RB, GREEN, ROWS, COLS, START_ROW, START_COL)}

    def store(plane, lines, vectors):
        offsets = {}
        for vector in vectors:
            if vector not in offsets:
                offsets[vector] = len(bank[plane]) + 1
                bank[plane].extend(vector)
            bank[lines].append(offsets[vector])

    for start, width, height in zip(lists['matLevelStart'], lists['matLevelCols'], lists['matLevelRows']):
        bank[START_ROW].append(len(bank[ROWS]) + 1)
        bank[START_COL].append(len(bank[COLS]) + 1)
        rows = [data[i:i + width] for i in range(start - 1, start - 1 + width * height, width)]
        store(RB, ROWS, (tuple(int(c) & 0xff00ff for c in row) for row in rows))
        store(GREEN, COLS, (tuple(int(c) & 0xff00 for c in col) for col in zip(*rows)))
    return bank


def grid_blur(lists):
    """Return the active texels from a compact, legacy, or edited project."""
    if int(lists['matActiveBank'][1]) == 1:
        return lists['matBlurGrid B']
    if lists['matBlurGrid']:
        return lists['matBlurGrid']
    result = []
    for start_y, start_x, width, height in zip(lists[START_ROW], lists[START_COL],
                                                lists['matLevelCols'], lists['matLevelRows']):
        rows = lists[ROWS][start_y - 1:start_y - 1 + height]
        cols = lists[COLS][start_x - 1:start_x - 1 + width]
        for y, row in enumerate(rows):
            result.extend(lists[RB][row - 1 + x] + lists[GREEN][col - 1 + y]
                          for x, col in enumerate(cols))
    return result


def mix_tap(n, packed=False):
    v = n.v
    k = arg('index')
    level = v('matTapLevel')
    row, col = v('matTapRow'), v('matTapColumn')
    cached = [
        n.set('matTapOffset', sub(k, n.item('matLevelStart', level))),
        n.set('matTapRow', floor(div(v('matTapOffset'), v('matCols')))),
        n.set('matTapColumn', mod(v('matTapOffset'), v('matCols'))),
        n.set('matTap', add(
            n.item(RB, add(n.item(ROWS, add(n.item(START_ROW, level), row)), col)),
            n.item(GREEN, add(n.item(COLS, add(n.item(START_COL, level), col)), row))))]
    read_grid = iff(eq(n.item('matActiveBank', 2), 1),
                    [n.set('matTap', n.item('matBlurGrid B', k))],
                    [iff(gt(n.length('matBlurGrid'), 0),
                         [n.set('matTap', n.item('matBlurGrid', k))], cached)])
    read_photo = iff(eq(n.item('matActiveBank', 1), 1),
                     [n.set('matTap', n.item('matBlurPhoto B', k))],
                     [n.set('matTap', n.item('matBlurPhoto', k))])
    from .photo_strips import LIGHT, TONE
    photo = [n.call(LIGHT, k), n.set('matTap', v(TONE))] if packed else [read_photo]
    return [iff(eq(v('matReadBG'), 2), [read_grid], photo),
            *[n.change('matGrid' + ch, mul(rgb(v('matTap'), ch), arg('weight'))) for ch in 'RGB']]


def compact_blur(target, studio):
    n = UIProgram(target, exporting=not studio)
    lists = dict(target['lists'].values())
    if TAP in n.procs or not lists['matBlurGrid'] or int(lists['matActiveBank'][1]) != 0:
        return
    compressed = pack_levels(lists)
    # A custom image may have no repeated channels. Keep its original bank.
    if sum(map(len, compressed.values())) >= len(lists['matBlurGrid']):
        return
    compressed['matBlurGrid'] = []
    if grid_blur({**lists, **compressed}) != lists['matBlurGrid']:
        raise ValueError('Grid blur failed exact color reconstruction')
    for name, data in compressed.items():
        set_list(n, name, data)
    n.declare(TAP, ('index', 'weight'))
    n.define(TAP, mix_tap(n), (133000, 14000))
    replace_body(n, LEVEL, [n.set('matTapLevel', arg('level')), *grid_sample(n, tap=TAP)])
