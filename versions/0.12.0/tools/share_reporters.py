"""Calculate repeated, side-effect-free Scratch expressions once per use.

SB3 needs a separate subtree at every socket. A normal 'set' block and
variable reporters are smaller for repeated expressions. Keep the first
evaluation at its original statement and invalidate it on every possible
write, including writes made by other My Blocks. No reporter has two parents.
"""
from collections import defaultdict
from dataclasses import dataclass

from .menu_layers import insert_before
from .ui_components import UIProgram


ARGUMENT = 'argument_reporter_string_number'
PURE = {ARGUMENT, 'data_itemoflist', 'data_lengthoflist', 'operator_length',
        'operator_letter_of', 'operator_add', 'operator_subtract', 'operator_multiply',
        'operator_divide', 'operator_mod', 'operator_mathop', 'operator_round'}
LOOPS = {'control_repeat', 'control_forever', 'control_repeat_until'}


def effects(blocks):
    """Return every storage ID a stack may change, including nested calls."""
    bodies = {blocks[b['inputs']['custom_block'][1]]['mutation']['proccode']: b['next']
              for b in blocks.values() if isinstance(b, dict) and b['opcode'] == 'procedures_definition'}
    writes = {}
    active = set()

    def stack(first):
        changed = set()
        key = first
        while key:
            if key in active:
                raise ValueError('Reporter sharing requires non-recursive renderer procedures')
            b = blocks[key]
            if key not in writes:
                active.add(key)
                here = set()
                for field in ('VARIABLE', 'LIST'):
                    if field in b['fields']:
                        here.add(b['fields'][field][1])
                if b['opcode'] == 'procedures_call':
                    here.update(stack(bodies[b['mutation']['proccode']]))
                for name, socket in b['inputs'].items():
                    if name.startswith('SUBSTACK'):
                        here.update(stack(socket[1]))
                writes[key] = here
                active.remove(key)
            changed.update(writes[key])
            key = b['next']
        return changed

    for first in bodies.values():
        stack(first)
    return writes


@dataclass
class Uses:
    count: int
    reads: set
    keys: list


def find_repeats(blocks, first, writes):
    groups = []
    arguments = {}

    def expression(key, available):
        b = blocks[key]
        valid = b['opcode'] in PURE and not b.get('comment') and not b['shadow']
        reads = {field[1] for name, field in b['fields'].items() if name == 'LIST'}
        size = 1
        signature = [b['opcode'], tuple((name, tuple(value)) for name, value in b['fields'].items())]
        for name, socket in b['inputs'].items():
            value = socket[1]
            if isinstance(value, str):
                child = expression(value, available)
                if child is None:
                    valid = False
                    continue
                value, child_size, dependencies = child
                reads.update(dependencies)
                size += child_size
            else:
                if value[0] in (12, 13):
                    reads.add(value[2])
                if name == 'INDEX' and str(value[1]).lower() in ('any', 'random'):
                    valid = False
                value = tuple(value)
            signature.append((name, value))
        if not valid:
            return None
        signature = tuple(signature)
        bucket = arguments if b['opcode'] == ARGUMENT else available
        if signature not in bucket:
            bucket[signature] = Uses(size, reads, [])
            groups.append(bucket[signature])
        bucket[signature].keys.append(key)
        return signature, size, reads

    def visit(key, available):
        while key:
            b = blocks[key]
            # Conditions on a repeat-until are reevaluated on every iteration.
            # Never turn their contents into constants at loop entry.
            for name, socket in b['inputs'].items():
                if name.startswith('SUBSTACK') or not isinstance(socket[1], str):
                    continue
                if b['opcode'] not in ('control_repeat_until', 'control_wait_until'):
                    expression(socket[1], available)
            remaining = {sig: uses for sig, uses in available.items()
                         if uses.reads.isdisjoint(writes[key])}
            for name, socket in b['inputs'].items():
                if name.startswith('SUBSTACK'):
                    inherited = remaining if b['opcode'] in LOOPS else available
                    visit(socket[1], inherited.copy())
            available = remaining
            key = b['next']
    visit(first, {})
    # Share larger subtrees first. Their redundant children will be deleted
    # before deciding if a smaller expression is still worth capturing.
    return sorted((g for g in groups if len(g.keys) > 1), key=lambda g: -g.count)


def callee_order(blocks):
    """Yield callees before callers, with their originating Scratch scripts.

    Two sibling calls on the same stack can reuse a temporary. A parent
    may need its value after the nested call, and event hats can run while
    another script is suspended. Keep their scratch space independent.
    """
    by_name = {blocks[b['inputs']['custom_block'][1]]['mutation']['proccode']: key
               for key, b in blocks.items()
               if isinstance(b, dict) and b['opcode'] == 'procedures_definition'}
    calls = defaultdict(set)
    roots = defaultdict(set)
    for b in blocks.values():
        if not isinstance(b, dict) or b['opcode'] != 'procedures_call':
            continue
        top = b['parent']
        if top is None:
            continue
        while blocks[top]['parent']:
            top = blocks[top]['parent']
        calls[top].add(by_name[b['mutation']['proccode']])
    ordered = []
    seen = set()

    def visit(key):
        if key not in seen:
            seen.add(key)
            for child in sorted(calls[key]):
                visit(child)
            ordered.append(key)

    for key in by_name.values():
        visit(key)
    for root in set(calls) - seen:
        for child in calls[root]:
            roots[child].add(root)
    for key in reversed(ordered):
        for child in calls[key]:
            roots[child].update(roots[key])
    for key in ordered:
        yield key, calls[key], roots[key]


def validate_cache(blocks, names):
    """Prove every temporary is defined on all paths before a read.

    No computation survives a call which can overwrite its destination.
    Loops may be skipped, so their locals never escape into the parent.
    """
    def reads(b):
        for name, binding in b['inputs'].items():
            if name.startswith('SUBSTACK'):
                continue
            value = binding[1]
            if isinstance(value, str):
                yield from reads(blocks[value])
            elif value[0] == 12 and value[1] in names:
                yield value[1]

    def visit(key, available, used):
        while key:
            node = blocks[key]
            for name in reads(node):
                if name not in available:
                    raise ValueError(f'{name} used before assignment in {key}')
            for field, socket in node['inputs'].items():
                if field.startswith('SUBSTACK'):
                    visit(socket[1], available.copy(), used)
            if node['opcode'] == 'data_setvariableto':
                name = node['fields']['VARIABLE'][0]
                if name in names:
                    if name in used:
                        raise ValueError(f'Duplicate temporary {name} in {key}')
                    available.add(name)
                    used.add(name)
            key = node['next']

    assigned = defaultdict(set)
    for key, children, _ in callee_order(blocks):
        used = assigned[key]
        visit(blocks[key]['next'], set(), used)
        inherited = set().union(*(assigned[child] for child in children))
        if not used.isdisjoint(inherited):
            raise ValueError(f'Temporary overwritten by a nested call in {key}')
        used.update(inherited)


def share_reporters(target, studio):
    n = UIProgram(target, exporting=not studio)
    b = n.blocks
    writes = effects(b)
    occupied = defaultdict(set)
    pools = defaultdict(list)
    for definition, children, roots in callee_order(b):
        block = b[definition]
        for child in children:
            occupied[definition].update(occupied[child])
        proto = b[block['inputs']['custom_block'][1]]['mutation']
        if str(proto['warp']).lower() != 'true':
            continue
        scope = next(iter(roots)) if len(roots) == 1 else definition
        groups = find_repeats(b, block['next'], writes)
        # Remember the original statement before lifting any expression.
        # Its second socket might now be a set block *before* the first.
        # Place every smaller dependency ahead of the whole lifted group.
        statements = {}
        first = {}
        for group in groups:
            for key in group.keys:
                anchor = b[key]['parent']
                while anchor not in writes:
                    anchor = b[anchor]['parent']
                statements[key] = anchor
        for group in groups:
            keys = [key for key in group.keys if key in b]
            if len(keys) < 2 or (len(keys) - 1) * group.count < 2:
                continue
            root = keys[0]
            reporter = b[root]
            if reporter['opcode'] == ARGUMENT:
                # Only parameters are immutable across branches. Cache them
                # at the definition so every branch sees the same value.
                anchor = b[definition]['next']
                hint = reporter['fields']['VALUE'][0]
            else:
                anchor = first.get(statements[root], statements[root])
                hint = 'expr'
            pool = pools[scope, hint]
            name = next((s for s in pool if s not in occupied[definition]), None)
            if name is None:
                suffix = 1
                # Scratch repeats the variable name at every input. Give
                # private registers short mnemonic labels. Public keys,
                # argument names and component state remain descriptive.
                stem = {'expr': 't', 'slot': 'id', 'layer': 'z', 'owner': 'src'}.get(hint, hint)
                while f'·{stem}{suffix}' in n.var_ids:
                    suffix += 1
                name = f'·{stem}{suffix}'
                pool.append(name)
            occupied[definition].add(name)
            insert_before(n, anchor, [n.set(name, 0)])
            assign = b[anchor]['parent']
            if reporter['opcode'] != ARGUMENT:
                first[statements[root]] = assign
            for key in keys:
                parent = b[b[key]['parent']]
                socket, = (s for s in parent['inputs'].values() if s[1] == key)
                socket[1] = n.v(name)
                if key != root:
                    n.remove(key)
            b[assign]['inputs']['VALUE'] = [2, root]
            reporter['parent'] = assign
    validate_cache(b, {name for pool in pools.values() for name in pool})
