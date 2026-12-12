"""Grow the eight-place source renderer with its UI in one audited pass.

These are the slot bounds in the original Pen stacks and in the generated
controls. The effects editor, option counts, geometry and the Settings
picker's reserved ID 8 are independent of the renderer's capacity.
"""
import json
from collections import Counter
from functools import lru_cache

SLOTS = 12
REPEATS = {
    'LG advance': 2, 'LG prepare': 2, 'LG render': 3, 'LG initialize': 1,
    'UI layers reset': 1, 'UI prepare panel ink': 1, 'UI layer frame key': 1,
    'UI begin': 3, 'UI reset': 5, 'UI input': 2, 'UI settle': 1,
    'UI foreground': 1, 'UI foreground signature': 1, 'UI track controls': 1,
}
REVERSE = {('LG advance','i'), ('UI input','UI scan'), ('LG material','matSlot')}
LIMITS = {'Glass', 'Menu', 'Button', 'Background', 'UI control surface', 'Scroll View'}
# Scratch cannot replace item 12 until the column is populated. Other slot
# arrays are created by the initialization loops themselves on every reset.
SCRATCH_COLUMNS = {
    'sampleD','joinFrac','groupOwner','componentBand','componentLightX','componentLightY',
    'groupDistance','groupBand','groupDistortion','groupEdge','groupHighlight',
    'groupLightX','groupLightY','groupTint','matToken','UI artwork circular launcher',
} | {prefix+prop for prefix in ('mat','groupMat')
     for prop in ('Blur','Alpha','Red','Green','Blue','Brightness')}


def expand_slots(target):
    b = target['blocks']

    @lru_cache(None)
    def owner(k):
        z = b[k]
        if z.get('parent'):
            return owner(z['parent'])
        if z['opcode'] == 'procedures_definition':
            return b[z['inputs']['custom_block'][1]]['mutation']['proccode'].split(' %s')[0]
        return ''

    fixed = set()
    loops = Counter()
    bounds = Counter()
    for key, z in b.items():
        if not isinstance(z,dict):
            continue
        op, ins = z['opcode'], z['inputs']
        if op == 'data_replaceitemoflist' and ins['INDEX'][1][:2] == [12,'UI reset slot']:
            fixed.add(z['fields']['LIST'][0])
        for field, value in ins.items():
            if value != [1,[4,'8']]:
                continue
            proc = owner(key)
            if op == 'control_repeat' and proc in REPEATS:
                loops[proc] += 1
            elif op == 'data_setvariableto' and (proc,z['fields']['VARIABLE'][0]) in REVERSE:
                bounds[proc,'set'] += 1
            elif (proc == 'LG material' and op == 'operator_gt' and field == 'OPERAND2'
                  and ins['OPERAND1'][1][:2] == [12,'matSlot']):
                bounds[proc,'test'] += 1
            elif op == 'procedures_call' and proc in LIMITS:
                name = 'UI smaller of %s and %s' if proc == 'Glass' else 'UI clip %s from %s to %s'
                if z['mutation']['proccode'] != name or field != json.loads(z['mutation']['argumentids'])[-1]:
                    continue
                bounds[proc,'clip'] += 1
            else:
                continue
            ins[field] = [1,[4,str(SLOTS)]]
    expected = {(p,'set') for p,_ in REVERSE} | {(p,'clip') for p in LIMITS} | {('LG material','test')}
    if loops != REPEATS or bounds != Counter(expected):
        raise ValueError(f'Recheck slot bounds in the source graph: {loops}, {bounds}')
    columns = {name: values for name,values in target['lists'].values()}
    for name in fixed | SCRATCH_COLUMNS:
        values = columns[name]
        if len(values) != 8 or (name in fixed and len(set(values)) != 1):
            raise ValueError(f'Unexpected initial slot contents in {name}')
        # Preserve the authored preview in Studio without copying a visible
        # preview object's material to an uninitialized slot.
        blank = values[0] if name in fixed else '' if name == 'matToken' else 0
        values.extend([blank] * (SLOTS-8))
    owner.cache_clear()
