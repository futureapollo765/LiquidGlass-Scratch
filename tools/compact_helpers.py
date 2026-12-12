"""Factor repeated expressions into ordinary no-refresh Scratch blocks.

The bounds pass deliberately leaves the pixel, glyph and mask loops inline.
A control has only a few geometry limits per frame. A texel can execute the
same instruction many thousands of times.
"""
from .menu_layers import insert_before, procs
from .share_reporters import PURE
from .stable_pen import arg
from .ui_components import UIProgram, join, length, maximum, minimum

LOW, HIGH = 'UI smaller of %s and %s', 'UI larger of %s and %s'
APPEND = 'UI add scene key %s'
CONTROL = 'UI add paint key %s'
RESULT = 'UI limit result'
HOT = ('LG sample ', 'LG shade ', 'LG shape ', 'LG material ', 'LG generate blur ',
       'UI continuous ', 'UI layer rounded shade ', 'UI foreground cover ', 'UI covered wash ',
       'UI stamp ', 'UI sample ', 'UI transmit ', 'UI refract ', 'UI read glyph ',
       'UI private sample ', 'UI pass lower ', 'UI prepare panel ', 'UI under tap ')


def signature(n, code, field):
    b = n.blocks
    # A signature field is currently encoded as length:value. Preserve
    # this exact encoding, including the order and the original string.
    for k in procs(n, n.definition(code), 'data_setvariableto'):
        if k not in b or b[k]['fields']['VARIABLE'][0] != field:
            continue
        nxt = b[k]['next']
        if not nxt or b[nxt]['fields'].get('VARIABLE', [''])[0] != 'preparedScene':
            continue
        value = b[nxt]['inputs']['VALUE'][1]
        if not isinstance(value, str) or b[value]['opcode'] != 'operator_join':
            continue
        template = n.emit(join(n.v('preparedScene'), join(length(n.v(field)), join(':', n.v(field)))), None)
        matches = same(b, value, template)
        n.remove(template)
        if matches and not b[k].get('comment') and not b[nxt].get('comment'):
            # Pass the value directly into this synchronous call. Only the
            # immediately following signature builder reads this temporary.
            insert_before(n,k,[n.call(APPEND,0)])
            call = b[k]['parent']
            move_value(b,call,b[k]['inputs'].pop('VALUE'))
            b[call]['next']=b[nxt]['next']
            if b[call]['next']:
                b[b[call]['next']]['parent']=call
            n.remove(k)
            n.remove(nxt)


def move_value(blocks,call,binding):
    (slot,)=blocks[call]['inputs']
    blocks[call]['inputs'][slot]=binding
    if isinstance(binding[1],str):
        blocks[binding[1]]['parent']=call


def paint_keys(n):
    """Collapse repeated slash-delimited control keys without reordering."""
    b=n.blocks
    for key,item in list(b.items()):
        if not isinstance(item,dict) or item['opcode']!='data_setvariableto' or item.get('comment'):
            continue
        if item['fields']['VARIABLE'][0]!='UI control paint':
            continue
        root=binary(b,key,'VALUE',('operator_join',))
        if not root or b[root]['inputs']['STRING1'][1]!=n.v('UI control paint'):
            continue
        inner=binary(b,root,'STRING2',('operator_join',))
        if not inner or b[inner]['inputs']['STRING1'][1]!=[10,'/']:
            continue
        insert_before(n,key,[n.call(CONTROL,0)])
        call=item['parent']
        move_value(b,call,b[inner]['inputs'].pop('STRING2'))
        b[call]['next']=item['next']
        if item['next']:
            b[item['next']]['parent']=call
        n.remove(key)


def same(blocks, a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return a == b
    left, right = blocks[a], blocks[b]
    if left['opcode'] not in PURE | {'operator_join'} or left['opcode'] != right['opcode']:
        return False
    if left['fields'] != right['fields'] or left.get('comment') or right.get('comment'):
        return False
    if left['inputs'].keys() != right['inputs'].keys():
        return False
    for key, socket in left['inputs'].items():
        if key == 'INDEX' and isinstance(socket[1], list) and str(socket[1][1]).lower() in ('random', 'any'):
            return False
        if not same(blocks, socket[1], right['inputs'][key][1]):
            return False
    return True


def binary(b, parent, name, ops):
    child = b[parent]['inputs'][name][1]
    return child if isinstance(child, str) and b[child]['opcode'] in ops and not b[child].get('comment') else None


def bounds(n):
    """Recognize only (a + b ± abs(a - b)) / 2 with identical operands.

    Place a single result immediately before its consuming statement.
    This requires no stack, custom extensions or nonstandard reporters.
    """
    b = n.blocks
    taken = set()
    for key in list(b):
        node = b.get(key)
        if not isinstance(node, dict) or node['opcode'] != 'operator_divide' or node.get('comment'):
            continue
        if node['inputs']['NUM2'][1] != [4, '2']:
            continue
        mid = binary(b, key, 'NUM1', ('operator_add', 'operator_subtract'))
        if not mid:
            continue
        left = binary(b, mid, 'NUM1', ('operator_add',))
        right = binary(b, mid, 'NUM2', ('operator_mathop',))
        if not left or not right or b[right]['fields']['OPERATOR'][0] != 'abs':
            continue
        delta = binary(b, right, 'NUM', ('operator_subtract',))
        if not delta or not all(same(b, b[left]['inputs'][f][1], b[delta]['inputs'][f][1])
                                for f in ('NUM1', 'NUM2')):
            continue
        statement = node['parent']
        while b[statement]['opcode'].startswith(('operator_', 'data_itemoflist', 'data_lengthoflist')):
            statement = b[statement]['parent']
        if statement in taken or b[statement]['opcode'] in ('control_repeat_until', 'control_wait_until'):
            continue
        top = statement
        while b[top]['parent']:
            top = b[top]['parent']
        if b[top]['opcode'] != 'procedures_definition':
            continue
        proc = b[b[top]['inputs']['custom_block'][1]]['mutation']
        if proc['proccode'].startswith(HOT) or proc['warp'] != 'true':
            continue
        taken.add(statement)
        code = LOW if b[mid]['opcode'] == 'operator_subtract' else HIGH
        insert_before(n, statement, [n.call(code, 0, 0)])
        call = b[statement]['parent']
        for field, socket in zip(b[call]['inputs'], ('NUM1', 'NUM2')):
            item = b[left]['inputs'].pop(socket)
            b[call]['inputs'][field] = item
            if isinstance(item[1], str):
                b[item[1]]['parent'] = call
        dest, = (s for s in b[node['parent']]['inputs'].values() if s[1] == key)
        dest[1] = n.v(RESULT)
        n.remove(key)


def factor_helpers(target, studio):
    n = UIProgram(target, exporting=not studio)
    if APPEND in n.procs:
        return
    for code in (LOW, HIGH):
        n.declare(code, ('a', 'b'))
    n.declare(APPEND, ('value',))
    n.declare(CONTROL, ('value',))
    for code, field in (('LG render', 'sceneValue'), ('UI foreground signature', 'UI signature value')):
        signature(n, code, field)
    paint_keys(n)
    bounds(n)
    for j, (code, op) in enumerate(((LOW, minimum), (HIGH, maximum))):
        n.define(code, [n.set(RESULT, op(arg('a'), arg('b')))], (312000, 2000 + j * 1200))
    val = arg('value')
    n.define(APPEND, [n.set('preparedScene', join(n.v('preparedScene'),
                                                  join(length(val), join(':', val))))], (312000, 4700))
    n.define(CONTROL,[n.set('UI control paint',join(n.v('UI control paint'),join('/',val)))],(312000,5400))
