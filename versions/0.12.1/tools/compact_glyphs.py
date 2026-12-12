"""Store the row indices of each glyph relative to a local origin.

A glyph normally introduces consecutive rows into the shared distance atlas.
Their indices differ from (origin + row) by zero or a small integer. Rows
shared with a different character can have any signed offset. Cache reads
restore trimmed padding. Sampling is bounded by the glyph's column count,
so repeated and rotated edges use the original distance values.
"""
from .glass_material import set_list
from .ink_opacity import ALPHABET, FIELD, NAMES, ROW_IDS, ROW_DATA
from .menu_layers import procs
from .ui_components import UIProgram, add, join

ORIGIN = 'UI atlas row origin'
PAD = ALPHABET[-1]


def row_ids(lists):
    raw = lists[ROW_IDS]
    if ORIGIN not in lists:
        return raw
    result = []
    for start, height, base in zip(lists[NAMES['start']], lists[NAMES['rows']], lists[ORIGIN]):
        if height:
            if start != len(result)+1:
                raise ValueError('Non-contiguous glyph range')
            result.extend(base+y+int(raw[start+y-1]) for y in range(height))
    if len(result) != len(raw):
        raise ValueError('Missing glyph rows')
    return result


def glyph_rows(lists):
    """Recreate the exact row bank from the column count of each glyph."""
    ids = row_ids(lists)
    raw = lists[ROW_DATA]
    full = [None] * len(raw)
    for start, height, width in zip(*(lists[NAMES[k]] for k in ('start','rows','cols'))):
        for index in ids[start - 1:start - 1 + height]:
            row = raw[index - 1].ljust(width, PAD)
            if len(row) != width or full[index - 1] not in (None, row):
                raise ValueError('Inconsistent atlas width')
            full[index - 1] = row
    if None in full:
        raise ValueError('Unreferenced glyph row')
    return full


def compact_glyphs(target, studio):
    lists = dict(target['lists'].values())
    if ROW_IDS not in lists or ORIGIN in lists:
        return
    n = UIProgram(target, exporting=not studio)
    indices = lists[ROW_IDS]
    bases, offsets = [], []
    for start, height in zip(lists[NAMES['start']], lists[NAMES['rows']]):
        if height == 0:
            bases.append(0)
            continue
        local = [int(indices[start+y-1])-y for y in range(height)]
        base = min(sorted(set(local)), key=lambda b: sum(len(str(v-b)) for v in local))
        bases.append(base)
        offsets.extend(v-base for v in local)
    # The right margin often contains runs of the maximum distance value.
    # A glyph's bounds already limit every lookup to its true column count.
    # Supply the omitted tail once per cached row, never per pen sample.
    rows = lists[ROW_DATA]
    shortened = [s.rstrip(PAD) for s in rows]
    pad = PAD * max(len(a) - len(b) for a,b in zip(rows, shortened))
    packed = {ROW_IDS:offsets, ORIGIN:bases, ROW_DATA:shortened}
    if glyph_rows({**lists, **packed}) != rows:
        raise ValueError('Glyph distance row reconstruction differs from original')
    if row_ids({**lists, **packed}) != indices:
        raise ValueError('Glyph row reconstruction differs from original')
    for name,values in packed.items():
        set_list(n,name,values)
    # Change only the two reads of the atlas row map. Interpolation and
    # coverage are untouched. This runs once per new row, outside the x loop.
    b = n.blocks
    changed = set()
    for key in procs(n,n.definition(FIELD),'data_itemoflist'):
        if b[key]['fields']['LIST'][0] != ROW_IDS:
            continue
        parent = b[key]['parent']
        if b[parent]['fields']['LIST'][0] != ROW_DATA:
            raise ValueError('Unexpected glyph consumer')
        which = b[b[parent]['parent']]['fields']['VARIABLE'][0]
        ordinal = {'UI mask upper row':0, 'UI mask lower row':1}[which]
        y = n.v('UI grid row')
        offset = add(n.item(ORIGIN,n.v('UI path index')), add(y,1) if ordinal else y)
        new = n.emit(add(offset,0),parent)
        b[new]['inputs']['NUM2'] = b[parent]['inputs']['INDEX']
        b[key]['parent'] = new
        b[parent]['inputs']['INDEX'] = [2,new]
        assign = b[parent]['parent']
        tail = n.emit(join('',pad),assign)
        b[tail]['inputs']['STRING1'] = b[assign]['inputs']['VALUE']
        b[parent]['parent'] = tail
        b[assign]['inputs']['VALUE'] = [3,tail,[10,'']]
        changed.add(ordinal)
    if changed != {0,1}:
        raise ValueError('Expected both glyph source rows')

