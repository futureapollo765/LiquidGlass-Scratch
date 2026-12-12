"""Store the row indices of each glyph relative to a local origin.

A glyph normally introduces consecutive rows into the shared distance atlas.
Their indices differ from (origin + row) by zero or a small integer. Rows
shared with a different character can have any signed offset. The mask shader
still looks up the exact same row strings, even at a repeated or rotated edge.
"""
from .glass_material import set_list
from .ink_opacity import FIELD, NAMES, ROW_IDS, ROW_DATA
from .menu_layers import procs
from .ui_components import UIProgram, add

ORIGIN = 'UI atlas row origin'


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
    packed = {ROW_IDS:offsets, ORIGIN:bases}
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
        changed.add(ordinal)
    if changed != {0,1}:
        raise ValueError('Expected both glyph source rows')

