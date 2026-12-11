"""Additional native iPhone and iPad controls for the eight-slot UI loop.

Every public block registers one surface. The input and ink passes share
its slot and geometry. The common control clock drives all the springs,
including the ones used by the overlay and by the wheel after release.
"""
from .grid_rows import mod
from .menu_layers import insert_before, mix, procs
from .menu_timing import SOLVE
from .stable_pen import arg, iff
from .system_controls import (FIRE, FINISH, INPUT, MATERIAL, PAINT, PARSE, RECT,
                              REGISTER, STEP, slot_ops, surface_call)
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, join,
                            lt, math, maximum, minimum, mul, repeat, rnd, signature, sub)


STEPPER = 'Stepper'
PAGES = 'Page Control'
TOOLS = 'Toolbar'
WHEEL = 'Wheel Picker'
SPIN = 'Activity Indicator'
RING = 'Circular Progress'
POPUP = 'Pop-Up Button'
PULL = 'Pull-Down Button'
ACTIONS = 'Action Sheet'
ALERT = 'Alert'
SHEET = 'Sheet'
POPOVER = 'Popover'
PANELS = (POPUP, PULL, ACTIONS, ALERT, SHEET, POPOVER)
PASSIVE = (SPIN, RING)
# Public defaults are also used by the example stacks and the API guide.
FIELDS = {
    STEPPER: ('label', 'value', 'minimum', 'maximum', 'step', 'repeat', 'wrap'),
    PAGES: ('pages', 'value', 'interaction'),
    TOOLS: ('items',),
    WHEEL: ('items', 'value'),
    SPIN: ('label', 'running', 'hide stopped'),
    RING: ('label', 'value', 'total', 'color'),
    POPUP: ('items', 'value', 'panel width'),
    PULL: ('label', 'items', 'panel width'),
    ACTIONS: ('label', 'title', 'items', 'destructive', 'panel width'),
    ALERT: ('label', 'title', 'message', 'items', 'destructive', 'panel width'),
    SHEET: ('label', 'title', 'items', 'value', 'panel width', 'medium', 'large'),
    POPOVER: ('label', 'title', 'message', 'items', 'panel width'),
}
DEFAULT = {
    STEPPER: (1, 0, 54, 242, 48, 'Copies', 2, 1, 10, 1, 1, 0),
    PAGES: (2, 0, -134, 130, 44, 5, 1, 'pointer'),
    TOOLS: (3, 0, 136, 268, 48, 'Back|Home|Next'),
    WHEEL: (4, 0, 0, 154, 160, 'A5|A4|A3|Letter|Legal', 2),
    SPIN: (5, 0, -68, 146, 46, 'Loading', 1, 1),
    RING: (6, 0, 0, 118, 118, 'Done', 60, 100, '#50D5FF'),
    POPUP: (1, 0, 48, 158, 46, 'Small|Medium|Large', 2, 194),
    PULL: (2, 0, -22, 158, 46, 'Edit', 'Cut|Copy|Paste', 194),
    ACTIONS: (3, 0, -90, 158, 46, 'Actions', 'Document', 'Duplicate|Rename|Delete', 3, 222),
    ALERT: (4, 0, 0, 158, 46, 'Reset', 'Reset changes?', 'This clears your changes.', 'Cancel|Reset', 2, 274),
    SHEET: (5, 0, -80, 158, 46, 'Options', 'Format', 'PDF|PNG|JPEG|TIFF', 1, 340, 180, 300),
    POPOVER: (6, 0, 80, 158, 46, 'Info', 'Selection', 'Choose a size to continue.', 'Done', 236),
}
NAMES = {k: (*RECT, *fields, *(('pull',) if k in PANELS else ()), *(('enabled',) if k not in PASSIVE else ()), *MATERIAL)
         for k, fields in FIELDS.items()}
API = {k: signature(k, names) for k, names in NAMES.items()}
DEFAULTS = {k: (*values, *((1,) if k in PANELS else ()), *((1,) if k not in PASSIVE else ()), *FINISH)
            for k, values in DEFAULT.items()}
TRACK = 'UI track widget %s'
PAINT_WIDGET = 'UI draw widget %s'
CONTACT = 'UI lift source button %s'
ADJUST = 'UI change stepper %s side %s'
PAGE_TRACK = 'UI track pages %s'
WHEEL_TRACK = 'UI track wheel %s'
INDICATORS = 'UI draw indicators %s'
PARTS = 'UI draw actions %s'
PICKERS = 'UI draw selectors %s'
PRESENT = 'UI present control %s'
DRAW_PANEL = 'UI draw presented control %s'
PANEL_INPUT = 'UI control panel input %s'
GEOMETRY = 'UI position control panel %s'
HIGHLIGHT = 'UI menu selection x %s y %s width %s height %s role %s'
TRANSFER = 'UI animate selection label %s'
SLOTS = ('widget', 'part', 'origin', 'repeat delay', 'wrap', 'panel span',
         'detail', 'danger', 'medium', 'large', 'section', 'window')
HELPERS = {key: ('slot',) for key in (TRACK, PAINT_WIDGET, CONTACT, PAGE_TRACK, WHEEL_TRACK, INDICATORS,
                                       PARTS, PICKERS, PRESENT, DRAW_PANEL, PANEL_INPUT, GEOMETRY, TRANSFER)}
HELPERS[ADJUST] = ('slot', 'side')
HELPERS[HIGHLIGHT] = ('x', 'y', 'width', 'height', 'role')


def bound(x, lo, hi):
    return minimum(hi, maximum(lo, x))


def choice(n, get, j):
    return n.item('UI choice labels', add(get('first choice'), j))


def space(n, i):
    """Geometry used identically by the hit and drawing passes."""
    return tuple(n.item(d, i) for d in ('x', 'y', 'w', 'h'))


def spring(n, get, put, name, speed, target):
    return [n.call(SOLVE, get(name), get(speed), target, get('response'), get('bounce'), n.v('UI motion dt')),
            put(name, n.v('UI spring p')), put(speed, n.v('UI spring v'))]


def wrapper(n, kind):
    a = arg
    i = n.v('UI slot')
    get, put = slot_ops(n, i)
    fields = FIELDS[kind]
    minimum_w = {STEPPER: 106, WHEEL: 88, PAGES: 60, SPIN: 44, RING: 44, TOOLS: 52}.get(kind, 88)
    label = a('label') if 'label' in fields else ''
    body = [surface_call(n, minimum_w, 112 if kind == WHEEL else 44,
                         1 if kind == WHEEL else 2, 24, label,
                         a('enabled') if kind not in PASSIVE else 0)]
    if 'items' in fields:
        body += [put('first choice', n.length('UI choice labels')), n.call(PARSE, a('items')),
                 put('choices', sub(n.length('UI choice labels'), get('first choice')))]
        if kind == ALERT:
            body.append(iff(eq(get('choices'), 0), [
                n.add('UI choice labels', 'OK'), put('choices', 1)]))
        elif kind in (TOOLS, WHEEL, POPUP, PULL, ACTIONS, SHEET):
            body.append(iff(eq(get('choices'), 0), [put('enabled', 0)]))
        if kind == ALERT:
            body += [put('choices', minimum(3, get('choices')))]
        if kind in PANELS:
            body += [put('panel span', bound(abs_(a('panel width')), 220 if kind == SHEET else 138, 452)),
                     n.replace('pull', i, bound(a('pull'), 0, 2))]
        for field, dest in [('items', 'trailing'), ('title', 'leading'), ('message', 'detail'),
                            ('destructive', 'danger'), ('medium', 'medium'), ('large', 'large')]:
            if field in fields:
                body.append(put(dest, a(field)))
        body += [put('minimum', 1), put('maximum', maximum(1, get('choices')))]
    elif kind == PAGES:
        body += [put('minimum', 1), put('maximum', maximum(1, rnd(a('pages')))),
                 put('axis', a('interaction'))]
    elif kind == STEPPER:
        body += [put('minimum', a('minimum')), put('maximum', a('maximum')),
                 iff(gt(a('minimum'), a('maximum')), [
                     put('minimum', a('maximum')), put('maximum', a('minimum'))]),
                 put('step', abs_(a('step'))), put('wrap', a('wrap')), put('continuous', a('repeat'))]
    elif kind == SPIN:
        body += [put('continuous', a('running')),
                 iff(AND(eq(a('running'), 0), eq(a('hide stopped'), 1)),
                     [n.replace('active', i, 0)])]
    elif kind == RING:
        body += [put('minimum', 0), put('maximum', maximum(.000001, a('total'))),
                 put('accent', a('color'))]
    body += [n.set('UI supplied', a('value') if 'value' in fields else 1),
             n.call(REGISTER, kind, i), put('widget', 2 if kind in PANELS else 1)]
    return body


def adjust(n):
    i = arg('slot')
    get, put = slot_ops(n, i)
    new = n.v('UI stepped')
    lo, hi = get('minimum'), get('maximum')
    return [n.set('UI stepped', add(get('value'), mul(arg('side'), get('step')))),
            # Keep 0.1 + 0.2 from turning into a long string in the label.
            n.set('UI stepped', div(rnd(mul(new, 1000000)), 1000000)),
            iff(gt(new, hi), [n.set('UI stepped', hi),
                              iff(eq(get('wrap'), 1), [n.set('UI stepped', lo)])]),
            iff(lt(new, lo), [n.set('UI stepped', lo),
                              iff(eq(get('wrap'), 1), [n.set('UI stepped', hi)])]),
            iff(NOT(eq(new, get('value'))), [put('value', new), n.call(FIRE, i, get('label'), new)])]


def discrete(n, get, put, i, candidate, action):
    return [n.set('UI pick', rnd(candidate)), *n.clip('UI pick', get('minimum'), get('maximum')),
            iff(NOT(eq(n.v('UI pick'), get('value'))), [
                put('value', n.v('UI pick')), n.call(FIRE, i, action, get('value'))])]


def page_track(n):
    i = arg('slot')
    v = n.v
    get, put = slot_ops(n, i)
    x, y, w, h = space(n, i)
    visible = minimum(9, get('maximum'))
    step = minimum(18, div(sub(w, 12), visible))
    position = add(div(add(visible, 1), 2), div(sub(v('UI pointer x'), x), step))
    # Freeze the grab origin while the window follows the chosen page.
    return [put('section', visible),
            put('window', bound(sub(get('value'), 5), 0, sub(get('maximum'), visible))),
            iff(eq(v('UI hover id'), i), [put('part', add(get('window'), bound(rnd(position), 1, visible)))]),
            iff(AND(eq(get('enabled'), 1), eq(v('UI pressed id'), i)), [
                iff(eq(v('UI edge'), 1), [put('origin', get('value'))]),
                iff(eq(v('UI moved'), 1), [
                    n.set('UI destination page', add(get('origin'), div(sub(v('UI pointer x'), v('UI down x')), step))),
                    iff(lt(position, .5), [n.set('UI destination page', 1)]),
                    iff(gt(position, add(visible, .5)), [n.set('UI destination page', get('maximum'))]),
                    *discrete(n, get, put, i, v('UI destination page'), PAGES)],
                    [iff(AND(eq(v('UI edge'), 0), gt(get('part'), 0)), [
                        n.set('UI destination page', get('part')),
                        iff(eq(get('axis'), 'touch'), [*n.clip('UI destination page', sub(get('value'), 1), add(get('value'), 1))]),
                        *discrete(n, get, put, i, v('UI destination page'), PAGES)])])])]


def wheel_track(n):
    i = arg('slot')
    v = n.v
    get, put = slot_ops(n, i)
    x, y, w, h = space(n, i)
    pitch = div(h, 5)
    cur, speed = get('indicator'), get('momentum')
    dt = maximum(.008, v('UI motion dt'))
    # The wheel follows the grab, resists both ends and projects speed on release.
    raw = add(get('origin'), div(sub(v('UI pointer y'), v('UI down y')), pitch))
    return [iff(eq(v('UI hover id'), i),
                [put('part', bound(rnd(add(cur, div(sub(y, v('UI pointer y')), pitch))), 1, get('maximum')))]),
            iff(eq(v('UI pressed id'), i), [
                iff(eq(v('UI edge'), 1), [put('origin', cur), put('momentum', 0)]),
                iff(eq(v('UI moved'), 1), [
                    n.set('UI wheel next', raw),
                    n.set('UI wheel edge', bound(v('UI wheel next'), 1, get('maximum'))),
                    n.set('UI wheel next', add(v('UI wheel edge'), mul(.0075,
                              math('atan', sub(v('UI wheel next'), v('UI wheel edge')))))),
                    put('momentum', bound(mix(speed, div(sub(v('UI wheel next'), cur), dt), .65), -24, 24)),
                    put('indicator', v('UI wheel next')),
                    iff(eq(v('UI edge'), 0), discrete(n, get, put, i, add(cur, mul(speed, .11)),
                                                    choice(n, get, get('value'))))],
                    [iff(AND(eq(v('UI edge'), 0), gt(get('part'), 0)),
                         discrete(n, get, put, i, get('part'), choice(n, get, get('value'))))])])]


def track(n):
    i = arg('slot')
    v = n.v
    get, put = slot_ops(n, i)
    k, part, current = get('kind'), get('part'), get('value')
    x, y, w, h = space(n, i)
    down = eq(v('UI pressed id'), i)
    hover = eq(v('UI hover id'), i)
    release = eq(v('UI edge'), 0)
    press = eq(v('UI edge'), 1)
    held_here = AND(down, AND(hover, eq(part, get('origin'))))
    zone = add(1, floor(mul(get('choices'), add(.5, div(sub(v('UI pointer x'), x), sub(w, 5))))))
    tools = [iff(hover, [put('part', bound(zone, 1, get('choices')))]),
             iff(AND(down, press), [put('origin', part)]),
             iff(AND(held_here, AND(release, gt(part, 0))), [
                 put('value', part), n.call(FIRE, i, choice(n, get, part), part)])]
    half = minimum(46, div(w, 2))
    split = sub(sub(add(x, div(w, 2)), half), 2.5)
    d = sub(v('UI pointer x'), split)
    stepper = [iff(AND(hover, lt(abs_(d), half)), [
        put('part', sub(mul(2, gt(d, 0)), 1)),
        iff(AND(eq(get('wrap'), 0), OR(AND(eq(part, -1), eq(current, get('minimum'))),
                                       AND(eq(part, 1), eq(current, get('maximum'))))), [put('part', 0)])]),
        iff(AND(down, press), [put('origin', part), put('lift time', 0), put('repeat delay', .42)]),
        iff(AND(held_here, NOT(eq(part, 0))), [
            put('lift time', add(get('lift time'), v('UI motion dt'))),
            iff(release, [iff(eq(get('repeat delay'), .42), [n.call(ADJUST, i, part)])],
                [iff(AND(eq(get('continuous'), 1), gt(get('lift time'), get('repeat delay'))),
                     [n.call(ADJUST, i, part),
                      put('repeat delay', add(get('lift time'), maximum(.055, sub(.20, mul(.075, get('lift time'))))))])])])]
    return [put('part', 0),
            iff(OR(eq(k, SPIN), eq(k, RING)), [
                iff(eq(k, SPIN), [
                    iff(eq(get('continuous'), 1), [put('indicator', mod(floor(mul(v('UI motion now'), 12)), 12))],
                        [put('indicator', 0)])],
                    [put('value', bound(get('initial'), 0, get('maximum')))])],
                [iff(OR(eq(k, STEPPER), OR(eq(k, PAGES), OR(eq(k, WHEEL), OR(eq(k, POPUP), eq(k, SHEET))))),
                     [iff(lt(current, get('minimum')), [put('value', get('minimum'))]),
                      iff(gt(current, get('maximum')), [put('value', get('maximum'))]),
                      iff(NOT(eq(k, STEPPER)), [put('value', rnd(current))])]),
                 iff(eq(get('fresh'), 1), [put('indicator', current), put('origin', 0)]),
                 iff(eq(k, PAGES), [n.call(PAGE_TRACK, i)]),
                 iff(eq(get('enabled'), 1), [
                     iff(eq(k, STEPPER), stepper),
                     iff(gt(get('choices'), 0), [iff(eq(k, TOOLS), tools),
                         iff(eq(k, WHEEL), [n.call(WHEEL_TRACK, i)])]),
                     iff(eq(get('widget'), 2), [n.call(PRESENT, i)])])]),
            iff(eq(k, RING), [n.set('UI widget target', div(current, get('maximum')))],
                [n.set('UI widget target', current)]),
            iff(AND(eq(k, RING), eq(get('fresh'), 1)), [put('indicator', v('UI widget target'))]),
            iff(OR(eq(k, RING), OR(eq(k, PAGES), AND(eq(k, WHEEL), OR(NOT(down), release)))),
                spring(n, get, put, 'indicator', 'momentum', v('UI widget target'))),
            n.set('UI contact', 0),
            iff(AND(hover, eq(get('enabled'), 1)), [
                n.set('UI contact', .45), iff(down, [n.set('UI contact', 1)])]),
            *spring(n, get, put, 'lift', 'lift speed', v('UI contact')),
            put('preview', current),
            iff(eq(k, WHEEL), [put('preview', bound(rnd(get('indicator')), 1, get('maximum')))]),
            iff(AND(eq(k, SHEET), eq(v('UI modal'), i)), [put('preview', v('UI draft'))]),
            *[n.set('UI control paint', join(v('UI control paint'), join('/', get(key))))
              for key in ('part', 'detail', 'window', 'continuous', 'wrap', 'danger',
                          'minimum', 'maximum', 'value')]]


def contact(n):
    """Apply the same two-axis pull and return as a standalone Button."""
    i, v = arg('slot'), n.v
    get, put = slot_ops(n, i)
    body = [iff(eq(get('fresh'), 1), [put('grip active', 0), put('contact path', ''),
            *[put(key + axis, 0) for axis in 'xy' for key in
              ('contact ', 'contact velocity ', 'grip reach ', 'reach velocity ')]]),
            n.set('UI saved response', v('UI surface response')),
            n.set('UI surface response', get('response')),
            put('grip seconds', v('UI motion dt')), put('grip bounce', get('bounce')),
            # When a hold becomes a menu sweep, transfer the drag to its rows.
            put('drag enabled', mul(get('enabled'), NOT(eq(v('UI modal'), i)))),
            n.call('UI elastic contact %s', i),
            n.call('UI elastic scale %s width %s height %s', i, n.item('w', i), n.item('h', i)),
            n.set('UI surface response', v('UI saved response'))]
    for axis in 'xy':
        body += [n.replace(axis, i, add(n.item('t' + axis, i), get('contact ' + axis))),
                 n.replace('scale' + axis.upper(), i, add(v('UI axis scale ' + axis), mul(.075, get('lift'))))]
    return [*body, n.replace('amp', i, maximum(*[
        mul(div(n.item(dim, i), 2), abs_(sub(n.item('scale' + axis, i), 1)))
        for dim, axis in [('w', 'X'), ('h', 'Y')]]))]


def install_catalog(target, studio):
    from . import catalog_art as art, catalog_panels as panels
    from .presentation import TITLE, text
    from .system_controls import SURFACE, SURFACE_NAMES, surface
    from .ui_components import UIProgram
    n = UIProgram(target, exporting=not studio)
    if TRACK in n.procs:
        return
    b, v = n.blocks, n.v
    if TITLE not in n.procs:
        n.declare(TITLE, ('text', 'x', 'y', 'width', 'scale', 'align'))
        n.define(TITLE, text(n), (269000, 6500))
    if SURFACE not in n.procs:
        n.declare(SURFACE, SURFACE_NAMES)
        n.define(SURFACE, surface(n), (310000, 500))
    for k, code in API.items():
        n.declare(code, NAMES[k], DEFAULTS[k])
    for code, names in HELPERS.items():
        n.declare(code, names)
    n.declare(art.ARC, ('x', 'y', 'radius', 'amount', 'color'))
    bodies = {**{code: wrapper(n, k) for k, code in API.items()},
              TRACK: track(n), CONTACT: contact(n), PAINT_WIDGET: art.paint(n), PAGE_TRACK: page_track(n),
              WHEEL_TRACK: wheel_track(n), ADJUST: adjust(n), INDICATORS: art.indicators(n),
              PARTS: art.parts(n), PICKERS: art.pickers(n), art.ARC: art.arc(n),
              PRESENT: panels.present(n), GEOMETRY: panels.geometry(n),
              PANEL_INPUT: panels.panel_input(n), DRAW_PANEL: panels.panel_paint(n),
              HIGHLIGHT: panels.highlight(n), TRANSFER: panels.transfer(n)}
    for j, (code, body) in enumerate(bodies.items()):
        n.define(code, body, (326000 + 9000 * (j // 5), 200 + (j % 5) * 11200))

    def append(name, nodes):
        n.attach(n.sequence(n.definition(name))[-1], nodes, None)

    append('UI reset', [*[n.clear('UI ' + k) for k in SLOTS],
                         repeat(8, [n.add('UI ' + k, 0) for k in SLOTS]), *panels.reset(n)])
    append('UI begin', [n.set('UI control id', 1),
                        repeat(8, [n.replace('UI widget', v('UI control id'), 0),
                                   n.change('UI control id', 1)])])

    def dispatch(parent, before, after, index):
        match, = (k for k in procs(n, n.definition(parent), 'procedures_call')
                  if b[k]['mutation']['proccode'] == before)
        insert_before(n, match, [iff(gt(n.item('UI widget', index), 0),
                                     [n.call(after, index)], [n.call(before, index)])])
        root = b[match]['parent']
        assert b[root]['opcode'] == 'control_if_else'
        tail = b[match]['next']
        b[root]['next'] = tail
        if tail:
            b[tail]['parent'] = root
        n.remove(match)

    dispatch(STEP, INPUT, TRACK, v('UI control id'))
    dispatch('UI foreground', PAINT, PAINT_WIDGET, v('UI art id'))
    advance = next(k for k in procs(n, n.definition('UI settle'), 'data_changevariableby')
                   if b[k]['fields']['VARIABLE'][0] == 'UI settle id')
    slot = v('UI settle id')
    insert_before(n, advance, [iff(eq(n.item('UI widget', slot), 2), [n.call(CONTACT, slot)])])
    # Consume the pointer after the legacy hit scan but before the down edge.
    # A component removed or disabled by the author cannot leave an invisible
    # window capturing input.
    modal = v('UI modal')
    get, _ = slot_ops(n, modal)
    valid = AND(eq(get('kind'), v('UI modal kind')),
                AND(eq(get('widget'), 2), eq(get('enabled'), 1)))
    press = n.sequence(n.definition('UI input'))[-4]
    assert b[press]['opcode'] == 'control_if' and b[b[press]['inputs']['SUBSTACK'][1]]['fields']['VARIABLE'][0] == 'UI scan'
    insert_before(n, press, [iff(gt(modal, 0), [
        iff(valid, [n.set('UI hover id', 0), n.set('UI hover row', 0), n.set('UI hover layer', 0)],
            panels.reset(n))])])
    append('UI foreground signature', [
        iff(gt(modal, 0), [n.set('preparedScene', join(v('preparedScene'), join('/', v(key))))
                            for key in ('UI modal hit', 'UI modal press', 'UI draft', 'UI panel start')])])
    panels.install_compositor(n)
    art.install_edge_clip(n)
    from .catalog_demo import install
    install(n, studio)

