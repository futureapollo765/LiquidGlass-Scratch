"""Shrink repeated range checks using ordinary, synchronous Scratch calls.

Work only inside the generated no-refresh procedures. In particular, neither
a saved public example nor a time-varying input is hoisted out of a loop.
"""
from .compact_helpers import HOT, binary, same
from .menu_layers import insert_before
from .stable_pen import arg
from .ui_components import UIProgram, maximum, minimum

LIMIT = 'UI limit %s from %s to %s'
CHECK = 'UI clip %s from %s to %s'
OUT = 'UI bounded'
RANGE = 'UI normalized %s'


def _owner(blocks, key):
    while blocks[key]['parent']:
        key = blocks[key]['parent']
    p = blocks[key]
    if p['opcode'] != 'procedures_definition':
        return False
    proto = blocks[p['inputs']['custom_block'][1]]['mutation']
    return str(proto['warp']).lower() == 'true' and not proto['proccode'].startswith(HOT)


def _move(n, target, index, binding):
    b = n.blocks
    inputs = b[target]['inputs']
    inputs[list(inputs)[index]] = binding
    if isinstance(binding[1], str):
        b[binding[1]]['parent'] = target


def _clips(n):
    """Two successive ifs can coalesce when the second limit is independent."""
    b = n.blocks

    def match(key, comparison):
        z = b.get(key)
        if not z or z['opcode'] != 'control_if' or z.get('comment'):
            return
        condition = b[z['inputs']['CONDITION'][1]]
        action = b.get(z['inputs'].get('SUBSTACK', (2, None))[1])
        if condition['opcode'] != comparison or not action or action['next'] or action.get('comment'):
            return
        if action['opcode'] != 'data_setvariableto' or condition.get('comment'):
            return
        name, ident = action['fields']['VARIABLE']
        if condition['inputs']['OPERAND1'][1] != [12, name, ident]:
            return
        rhs = action['inputs']['VALUE'][1]
        if not same(b, rhs, condition['inputs']['OPERAND2'][1]):
            return
        def depends(value):
            if not isinstance(value, str):
                return value == [12, name, ident]
            return any(depends(s[1]) for s in b[value]['inputs'].values())
        if not depends(rhs):
            return name, action

    for key in list(b):
        if key not in b or not isinstance(b[key], dict):
            continue
        start = match(key, 'operator_lt')
        if not start:
            continue
        second = b[key]['next']
        stop = match(second, 'operator_gt')
        if not stop or start[0] != stop[0] or not _owner(b, key):
            continue
        name = start[0]
        before = b[key]['parent']
        prior = b[before]
        combine = (prior['opcode'] == 'data_setvariableto' and prior['fields']['VARIABLE'][0] == name
                   and not prior.get('comment'))
        first = before if combine else key
        insert_before(n, first, [n.call(CHECK, n.v(name), 0, 0), n.set(name, n.v(OUT))])
        assign = b[first]['parent']
        call = b[assign]['parent']
        if combine:
            _move(n, call, 0, prior['inputs'].pop('VALUE'))
            n.remove(before)
        _move(n, call, 1, start[1]['inputs'].pop('VALUE'))
        _move(n, call, 2, stop[1]['inputs'].pop('VALUE'))
        tail = b[second]['next']
        b[assign]['next'] = tail
        if tail:
            b[tail]['parent'] = assign
        n.remove(key)
        n.remove(second)


def _pair(b, key, operation):
    """Recognize (a+b +/- abs(a-b))/2 with exactly matching operands."""
    if not isinstance(key, str):
        return
    p = b[key]
    if p['opcode'] != 'operator_divide' or p['inputs']['NUM2'][1] != [4, '2'] or p.get('comment'):
        return
    mid = binary(b, key, 'NUM1', (operation,))
    if not mid:
        return
    left = binary(b, mid, 'NUM1', ('operator_add',))
    right = binary(b, mid, 'NUM2', ('operator_mathop',))
    if not left or not right or b[right]['fields']['OPERATOR'][0] != 'abs':
        return
    other = binary(b, right, 'NUM', ('operator_subtract',))
    if other and all(same(b, b[left]['inputs'][s][1], b[other]['inputs'][s][1])
                     for s in ('NUM1', 'NUM2')):
        return b[left]['inputs']


def _expression(n):
    b = n.blocks
    used = set()
    for key in list(b):
        if key not in b or not isinstance(b[key], dict):
            continue
        outer = _pair(b, key, 'operator_subtract')
        if not outer:
            continue
        inner = _pair(b, outer['NUM2'][1], 'operator_add')
        if not inner:
            continue
        statement = b[key]['parent']
        while b[statement]['opcode'].startswith(('operator_', 'data_itemoflist', 'data_lengthoflist')):
            statement = b[statement]['parent']
        if statement in used or b[statement]['opcode'] in ('control_repeat_until', 'control_wait_until'):
            continue
        if not _owner(b, statement):
            continue
        used.add(statement)
        simple = inner['NUM1'][1] == [4,'0'] and outer['NUM1'][1] == [4,'1']
        insert_before(n, statement, [n.call(RANGE, 0) if simple else n.call(LIMIT, 0, 0, 0)])
        call = b[statement]['parent']
        _move(n, call, 0, inner.pop('NUM2'))
        if not simple:
            _move(n, call, 1, inner.pop('NUM1'))
            _move(n, call, 2, outer.pop('NUM1'))
        socket, = (s for s in b[b[key]['parent']]['inputs'].values() if s[1] == key)
        socket[1] = n.v(OUT)
        n.remove(key)


def compact_ranges(target, studio):
    n = UIProgram(target, exporting=not studio)
    if LIMIT in n.procs:
        return
    for code in (LIMIT, CHECK):
        n.declare(code, ('value', 'low', 'high'))
    n.declare(RANGE, ('value',))
    _clips(n)
    _expression(n)
    # The arithmetic min and max preserve the originals' numeric conversion
    # and rounding. The two-if variant leaves unmodified strings unchanged.
    x, lo, hi = map(arg, ('value', 'low', 'high'))
    n.define(LIMIT, [n.set(OUT, maximum(lo, x)), n.set(OUT, minimum(hi, n.v(OUT)))], (316000, 1800))
    n.define(CHECK, [n.set(OUT, x), *n.clip(OUT, lo, hi)], (316000, 2600))
    n.define(RANGE, [n.call(LIMIT, x, 0, 1)], (316000, 3400))
