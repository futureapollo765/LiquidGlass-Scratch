"""Tighten generated native Scratch stacks without changing the public API.

Keep the normal block graph, shadow inputs, monitors, examples and comments.
Only combine literal fills of distinct arrays and move a pure expression to
its sole consumer when no input can have changed in between.
"""
from collections import Counter, defaultdict

from .share_reporters import PURE, callee_order, effects
from .ui_components import UIProgram


def fills(n):
    """Clear several adjacent eight-slot arrays then populate them in one loop."""
    b = n.blocks

    def pair(k):
        a = b.get(k)
        if not a or a['opcode'] != 'data_deletealloflist' or a.get('comment'):
            return
        r = b.get(a['next'])
        if not r or r['opcode'] != 'control_repeat' or r.get('comment'):
            return
        if r['inputs']['TIMES'] != [1, [4, '8']]:
            return
        child = r['inputs']['SUBSTACK'][1]
        c = b[child]
        if (c['opcode'] == 'data_addtolist' and c['fields'] == a['fields'] and
                not c.get('comment') and not c['next'] and c['inputs']['ITEM'][0] == 1):
            return a['next'], child, a['fields']['LIST'][1]

    for proc in ('UI reset', 'UI layers reset', 'LG initialize'):
        start = b[n.definition(proc)]['next']
        while start:
            group, seen = [], set()
            k = start
            while k:
                triple = pair(k)
                if not triple or triple[2] in seen:
                    break
                loop, child, ident = triple
                seen.add(ident)
                group.append((k, loop, child))
                k = b[loop]['next']
            if len(group) > 1:
                clears, loops, adds = zip(*group)
                for chain in ((*clears, loops[0], k), (*adds, None)):
                    for head, tail in zip(chain, chain[1:]):
                        b[head]['next'] = tail
                        if tail:
                            b[tail]['parent'] = head
                for redundant in loops[1:]:
                    del b[redundant]
            start = k if group else b[start]['next']


def _unlink(b, key):
    a = b[key]
    before, after = a['parent'], a['next']
    p = b[before]
    if p['next'] == key:
        p['next'] = after
    else:
        edge, = [name for name, s in p['inputs'].items() if name.startswith('SUBSTACK') and s[1] == key]
        if after:
            p['inputs'][edge] = [2, after]
        else:
            del p['inputs'][edge]
    if after:
        b[after]['parent'] = before
    del b[key]


def reset_slots(n):
    """Store eight slots once, reset them in place on every green flag.

    Only fixed-capacity columns qualify. Reject a column if it can be
    resized outside its original one-time clear and literal fill. Retain
    the original flow for dynamically sized queues, choices and images.
    """
    from .menu_layers import insert_before
    b = n.blocks
    resize = defaultdict(set)
    for k, z in b.items():
        if isinstance(z, dict) and z['opcode'] in {
                'data_addtolist','data_deletealloflist','data_deleteoflist','data_insertatlist'}:
            resize[z['fields']['LIST'][1]].add(k)
    for proc in ('UI reset','UI layers reset','LG initialize'):
        for key in n.sequence(n.definition(proc)):
            z = b[key]
            if z['opcode'] != 'control_repeat' or z['inputs'].get('TIMES') != [1,[4,'8']]:
                continue
            clear = {}
            parent = z['parent']
            while b[parent]['opcode'] == 'data_deletealloflist' and not b[parent].get('comment'):
                clear[b[parent]['fields']['LIST'][1]] = parent
                parent = b[parent]['parent']
            fixed = []
            last = None
            child = z['inputs']['SUBSTACK'][1]
            while child:
                item = b[child]
                if item['opcode'] != 'data_addtolist' or item.get('comment') or item['inputs']['ITEM'][0]!=1:
                    fixed = []
                    break
                ident = item['fields']['LIST'][1]
                if ident in clear and resize[ident] == {child,clear[ident]}:
                    fixed.append((child,ident))
                last,child = child,item['next']
            if len(fixed) < 4:
                continue
            cursor = 'UI reset slot'
            insert_before(n,key,[n.set(cursor,1)])
            n.attach(last,[n.change(cursor,1)],None)
            for child,ident in fixed:
                item = b[child]
                # Hold an authored initial value until the first reset.
                name,values = n.target['lists'][ident]
                if not values:
                    kind, value = item['inputs']['ITEM'][1]
                    assert kind in (4,10)
                    values.extend([float(value) if kind==4 and '.' in value else
                                   int(value) if kind==4 else value]*8)
                if len(values)!=8:
                    raise ValueError('Unexpected slot count in '+name)
                _unlink(b,clear[ident])
                item.update(opcode='data_replaceitemoflist',
                            inputs={'INDEX':[2,n.v(cursor)],'ITEM':item['inputs']['ITEM']})


# Private intermediate results, never controls, bindings, monitors or applied
# settings. These slots may disappear only after proving single assignment and
# single consumption in the whole sprite, including its green-flag stacks.
INTERMEDIATE = {
    'UI carried arrow x','UI carried width','UI outside length','UI lens rim',
    'UI lens lobe','UI lens shine','UI ink RGB','UI depth index','UI raster left',
    'UI raster cols','UI cover distance','UI half thickness','UI rotated x',
    'UI segment src','UI prev local x','UI prev local y','UI axis sign x','UI axis sign y',
    'UI normal row count','UI through R','UI through G','UI through B',
    'UI mask columns','UI mask rows','UI mask face radius','UI mask outer radius',
    'UI mask shadow alpha','UI mask glyph alpha','UI mask outer','UI sample b',
    'UI switch nx','UI rail inset','UI projected RGB','UI nav origin','UI raw drag',
    'UI last center','UI motion speed','UI choice origin','UI swatch col',
    'UI calendar year','UI start dial','UI previous half','UI day prefix','UI wheel x',
    'UI reading','UI return focus','UI tip weight','Library previous view','LG arc',
    'LG correction','UI curve seconds','UI spring duration','UI elastic x','UI elastic y',
    'UI grip elasticity','UI sheet corner radius','UI response bounce','UI response time',
    'Effect fraction','App hover index',
}


def inline(n):
    """Undo one-use captures left by range and scene-key factoring.

    Work only on private generated scratch space. A callee has its own pool.
    A read in a different branch or across a loop is never moved.
    """
    b = n.blocks
    writes = effects(b)
    candidates = {ident for ident, (name, *_) in n.target['variables'].items() if name.startswith('·')}
    hits = Counter()
    for z in b.values():
        if isinstance(z, list):
            if z[0] == 12:
                hits[z[2]] += 3
            continue
        if 'VARIABLE' in z['fields']:
            hits[z['fields']['VARIABLE'][1]] += 1
        for s in z['inputs'].values():
            for x in s[1:]:
                if isinstance(x, list) and x[0] == 12:
                    hits[x[2]] += 1
    candidates.update(ident for ident,(name,*_) in n.target['variables'].items()
                      if name in INTERMEDIATE and hits[ident] == 2)

    def dependencies(x, into):
        if not isinstance(x, str):
            if x[0] in (12, 13):
                into.add(x[2])
            return True
        z = b[x]
        if z['opcode'] not in PURE or z.get('comment'):
            return False
        if 'LIST' in z['fields']:
            into.add(z['fields']['LIST'][1])
        for field, v in z['inputs'].items():
            arg = v[1]
            if field == 'INDEX' and isinstance(arg, list) and str(arg[1]).lower() in ('any', 'random'):
                return False
            if not dependencies(arg, into):
                return False
        return True

    for definition, _, _ in callee_order(b):
        read, written = defaultdict(list), defaultdict(list)

        def scan(key):
            while key:
                z = b[key]
                for inp in z['inputs'].values():
                    x = inp[1]
                    if isinstance(x, str):
                        scan(x)
                    elif x[0] == 12 and x[2] in candidates:
                        read[x[2]].append((key, inp))
                if 'VARIABLE' in z['fields']:
                    written[z['fields']['VARIABLE'][1]].append(key)
                key = z['next']

        scan(b[definition]['next'])
        # Depth-first child rewrites can change dependencies. Inspect the
        # actual, current expression each time before moving it.
        for ident, keys in written.items():
            if ident not in candidates or len(keys) != 1 or len(read[ident]) != 1:
                continue
            key, = keys
            a = b[key]
            if a['opcode'] != 'data_setvariableto' or a.get('comment'):
                continue
            parent, socket = read[ident][0]
            if parent not in b or socket[0] != 2 or socket not in b[parent]['inputs'].values():
                continue
            anchor = parent
            while anchor not in writes:
                anchor = b[anchor]['parent']
            if b[anchor]['opcode'] in ('control_repeat_until', 'control_wait_until'):
                continue
            changed = set()
            k = a['next']
            while k and k != anchor:
                changed.update(writes[k])
                k = b[k]['next']
            refs = set()
            arg = a['inputs']['VALUE']
            if k and dependencies(arg[1], refs) and changed.isdisjoint(refs):
                socket[:] = arg
                if isinstance(arg[1], str):
                    b[arg[1]]['parent'] = parent
                _unlink(b, key)

    used = Counter()
    for z in b.values():
        if not isinstance(z, dict):
            continue
        if 'VARIABLE' in z['fields']:
            used[z['fields']['VARIABLE'][1]] += 1
        for s in z['inputs'].values():
            for x in s[1:]:
                if isinstance(x, list) and x[0] == 12:
                    used[x[2]] += 1
    for ident in candidates - set(used):
        del n.target['variables'][ident]


def compact_stacks(target, studio):
    n = UIProgram(target, exporting=not studio)
    fills(n)
    reset_slots(n)
    inline(n)


# These are internal implementation details of the renderer. Never infer that
# a public My Block, a demo, or a user-provided helper is disposable just
# because the project includes a single sample call.
LOCAL = {
    'UI page title', 'UI ease page', 'UI rows', 'UI launcher face',
    'UI restore source wash', 'UI continuous pane normal', 'UI carry source capsule color',
    'UI paint panel', 'UI return ink to row', 'LG blend source texels',
    'UI continuous glass normal cell', 'UI layers begin', 'UI layer hit', 'UI choose',
    'UI spring button shape', 'UI option', 'UI covered wash x', 'UI draw menu root',
    'UI read menu spring pose', 'UI composite transformed ink', 'UI sample ink row',
    'UI sample glyph ink', 'UI read glyph distance', 'UI stamp close affine ink',
    'UI refract selection glyph', 'UI refract switch track', 'UI animate control',
    'UI paint navigation', 'UI draw glass switch', 'UI paint track', 'UI paint choices',
    'Settings page', 'Settings artwork', 'UI choose day', 'UI choose color',
    'UI scroll clock', 'UI draw item', 'UI search input', 'UI track pages',
    'UI track wheel', 'UI draw view', 'UI draw gauge', 'UI draw search',
    'UI draw outline', 'UI draw selectors', 'UI draw indicators', 'UI edit picker',
    'UI control panel input', 'UI draw calendar', 'UI draw clock', 'UI draw colors',
    'UI animate selection label', 'UI lift source button', 'UI library captions',
    'UI track widget', 'UI paint floating menus', 'App paint choices',
    'UI read submenu curve', 'UI step menu springs', 'UI pull floating panel',
    'LG preserve edited tones', 'LG store new tones', 'LG commit backdrop',
}


def _nodes(b, key):
    while key:
        yield key
        for s in b[key]['inputs'].values():
            if isinstance(s[1], str):
                yield from _nodes(b, s[1])
        key = b[key]['next']


def local_helpers(n):
    """Move small single-call private routines to their only call site.

    Inline only synchronous calls with literal or immutable arguments. Move
    before common-expression analysis so the new stack has a single local
    temporary scope. Retain stack boundaries for the longest scripts.
    """
    import json
    b = n.blocks
    writes = effects(b)
    calls = defaultdict(list)
    for key, z in b.items():
        if isinstance(z, dict) and z['opcode'] == 'procedures_call':
            calls[z['mutation']['proccode']].append(key)

    def prototype(k):
        return b[b[k]['inputs']['custom_block'][1]]['mutation']

    for root, _, _ in list(callee_order(b)):
        proto = prototype(root)
        code = proto['proccode']
        if (proto['warp'] != 'true' or code.split(' %s')[0] not in LOCAL or
                len(calls[code]) != 1 or not b[root]['next']):
            continue
        call, = calls[code]
        anchor = call
        while b[anchor]['parent']:
            anchor = b[anchor]['parent']
        if (b[anchor]['opcode'] != 'procedures_definition' or prototype(anchor)['warp'] != 'true'
                or not prototype(anchor)['proccode'].startswith(('UI ', 'LG ', 'App ', 'Settings ', 'Menu %s x '))):
            continue
        members = list(_nodes(b, b[root]['next']))
        # Count reporters as well as statements. The input trees still
        # include duplicate argument reads and bounds expressions that
        # the following sharing passes replace in the combined scope.
        if len(members) + sum(1 for _ in _nodes(b, b[anchor]['next'])) > 1000:
            continue
        if any(b[k].get('comment') or b[k]['opcode'] == 'control_stop'
               for k in (root, call, *members, *list(_nodes(b, b[root]['inputs']['custom_block'][1])))):
            continue
        args = {name: b[call]['inputs'][ident] for name, ident in
                zip(json.loads(proto['argumentnames']), json.loads(proto['argumentids']))}
        def fixed(x):
            if isinstance(x, str):
                return b[x]['opcode'] == 'argument_reporter_string_number' and not b[x].get('comment')
            return x[0] in (4, 10) or (x[0] == 12 and x[2] not in writes[call])
        if not all(fixed(s[1]) for s in args.values()):
            continue
        for k in members:
            if b[k]['opcode'] != 'argument_reporter_string_number':
                continue
            socket = args[b[k]['fields']['VALUE'][0]]
            value = socket[1]
            if isinstance(value, str):
                b[k]['fields'] = {'VALUE': b[value]['fields']['VALUE'].copy()}
            else:
                edge, = [s for s in b[b[k]['parent']]['inputs'].values() if s[1] == k]
                edge[:] = [socket[0], value.copy()]
                n.remove(k)
        first, last = b[root]['next'], n.sequence(root)[-1]
        prev, after = b[call]['parent'], b[call]['next']
        if b[prev]['next'] == call:
            b[prev]['next'] = first
        else:
            edge, = [s for name, s in b[prev]['inputs'].items() if name.startswith('SUBSTACK') and s[1] == call]
            edge[1] = first
        b[first]['parent'] = prev
        b[last]['next'] = after
        if after:
            b[after]['parent'] = last
        n.remove(call)
        n.remove(root)


def cases(n):
    """Scratch lists compactly represent repeated constant membership tests."""
    from .compact_helpers import same
    b = n.blocks
    groups = {}

    def terms(k):
        a = b[k]
        if a.get('comment'):
            return []
        if a['opcode'] == 'operator_equals':
            value = a['inputs']['OPERAND2'][1]
            if isinstance(value, list) and value[0] in (4, 10) and value[1].strip():
                return [(k, a['inputs']['OPERAND1'][1], value[1])]
        if a['opcode'] == 'operator_or':
            left, right = [terms(s[1]) for s in a['inputs'].values()]
            if left and right and same(b, left[0][1], right[0][1]):
                return left + right
        return []

    for k in list(b):
        node = b.get(k)
        if not isinstance(node, dict) or node['opcode'] != 'operator_or':
            continue
        group = terms(k)
        if not group:
            continue
        literals = tuple(g[2] for g in group)
        if literals not in groups:
            name = 'UI cases ' + str(len(groups) + 1)
            if name in n.list_ids:
                raise ValueError('Case table name collision')
            pair = n.storage(name, True)
            n.target['lists'][pair[1]][1] = list(literals)
            groups[literals] = pair
        target = b[group[0][0]]['inputs'].pop('OPERAND1')
        if isinstance(target[1], str):
            b[target[1]]['parent'] = k
        for s in node['inputs'].values():
            n.remove(s[1])
        node.update(opcode='data_listcontainsitem', fields={'LIST': groups[literals]}, inputs={'ITEM': target})


def identities(n):
    """Simplify zero/one operations only when numeric coercion is preserved."""
    b = n.blocks
    numeric = ('operator_add', 'operator_subtract', 'operator_multiply', 'operator_divide',
               'operator_mod', 'operator_round', 'operator_mathop')
    for k in list(b):
        z = b.get(k)
        if not isinstance(z, dict) or z['opcode'] not in numeric[:4] or z.get('comment'):
            continue
        op = z['opcode']
        x, y = z['inputs']['NUM1'], z['inputs']['NUM2']
        unit = [4, '0' if op in numeric[:2] else '1']
        if y[1] == unit:
            side = 'NUM1'
        elif x[1] == unit and op in ('operator_add', 'operator_multiply'):
            side = 'NUM2'
        else:
            continue
        src = z['inputs'][side]
        p = b[z['parent']]
        if (p['opcode'] not in numeric and
                not (isinstance(src[1], str) and b[src[1]]['opcode'] in numeric)):
            continue
        dest, = [s for s in p['inputs'].values() if s[1] == k]
        dest[:] = z['inputs'].pop(side)
        if isinstance(src[1], str):
            b[src[1]]['parent'] = z['parent']
        n.remove(k)


def simplify_stacks(target, studio):
    n = UIProgram(target, exporting=not studio)
    local_helpers(n)
    cases(n)
    identities(n)
