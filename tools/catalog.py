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
SEARCH, ENTRY, TREE = 'Search Field', 'Text Field', 'Hierarchical List'
WELL = 'Color Well'
DATE, TIME, CONTEXT = 'Date Picker', 'Time Picker', 'Context Menu'
EDIT = 'Edit Menu'
PANELS = (POPUP, PULL, ACTIONS, ALERT, SHEET, POPOVER, DATE, TIME, CONTEXT, WELL, EDIT)
PALETTE = ('#FFB5C2|#FFCC91|#FCE681|#8FE5BC|#88DBFC|#B9B5FF|'
           '#F94665|#FF9429|#FFCF00|#32C969|#157CFF|#9763FF|'
           '#AE213F|#C95518|#AC8417|#008E6C|#155CB4|#5831A1|'
           '#F4F6FF|#C5CED8|#8495A5|#506475|#26384F|#171923')
GAUGE, SCROLL, COLLECTION = 'Gauge', 'Scroll View', 'Collection View'
GROUP, SPLIT, READER = 'Disclosure Group', 'Split View', 'Text View'
VIEWS = (COLLECTION, GROUP, SPLIT, READER, SCROLL)
PASSIVE = (SPIN, RING, GAUGE)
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
    SEARCH: ('placeholder', 'value', 'focused width', 'limit'),
    ENTRY: ('placeholder', 'value', 'focused width', 'limit'),
    WELL: ('label', 'items', 'value', 'panel width'),
    TREE: ('items', 'value', 'expanded', 'filter', 'row height'),
    DATE: ('value', 'week start', 'panel width'),
    TIME: ('value', 'minute step', '24 hour', 'panel width'),
    CONTEXT: ('label', 'items', 'destructive', 'hold', 'panel width'),
    GAUGE: ('label', 'value', 'minimum', 'maximum', 'unit', 'color'),
    SCROLL: ('content width', 'content height'),
    COLLECTION: ('items', 'colors', 'columns', 'value', 'row height'),
    GROUP: ('label', 'items', 'value', 'expanded', 'row height'),
    SPLIT: ('items', 'details', 'value', 'sidebar width', 'row height'),
    READER: ('items', 'line height', 'text scale'),
    EDIT: ('label', 'items', 'hold', 'panel width'),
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
    SEARCH: (5, 0, 116, 288, 44, 'Search folders', '', 332, 36),
    ENTRY: (4, 0, 62, 304, 46, 'Event name', 'Design review', 348, 32),
    WELL: (5, 0, 0, 304, 48, 'Glass tint', PALETTE, '#26384F', 286),
    TREE: (6, 0, -24, 332, 218, 'Projects|>Sketches|>Posters|Notes|>Ideas', 2, '1', '', 34),
    DATE: (1, -117, 40, 194, 48, 20261211, 1, 310),
    TIME: (2, 117, 40, 194, 48, 570, 5, 0, 282),
    CONTEXT: (3, 0, -40, 228, 52, 'Design review', 'Open|Duplicate|Remove', 3, .4, 196),
    GAUGE: (2, -116, 28, 148, 148, 'Zoom', 125, 100, 150, '%', '#71E5FF'),
    SCROLL: (1, 0, 0, 480, 360, 600, 450),
    COLLECTION: (5, -92, 6, 216, 204, 'Lake|Moss|Iris|Rose|Clay|Sun',
                 '#1866AC|#127865|#684BB9|#AE365A|#B7553F|#BF7718', 2, 1, 64),
    GROUP: (6, 118, 84, 172, 48, 'Finish', 'Frosted|Clear|Smoked', 1, 0, 42),
    SPLIT: (2, 0, 46, 394, 126, 'Focus|Break|Sleep', '25 minutes|5 minutes|8 hours', 1, 146, 38),
    READER: (3, 0, -60, 394, 72, 'Notes|Drag to read more|One line per item', 24, .96),
    EDIT: (4, 0, 48, 292, 44, 'Design review', 'Cut|Copy|Paste', .38, 344),
}
NAMES = {k: (*RECT, *fields, *(('pull',) if k in PANELS else ()), *(('enabled',) if k not in PASSIVE else ()),
             *(MATERIAL[-2:] if k == SCROLL else MATERIAL))
         for k, fields in FIELDS.items()}
API = {k: signature(k, names) for k, names in NAMES.items()}
DEFAULTS = {k: (*values, *((1,) if k in PANELS else ()), *((1,) if k not in PASSIVE else ()),
                *(FINISH[-2:] if k == SCROLL else FINISH))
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
LIST_INPUT = 'UI options for %s required %s'
BIND = 'UI bind %s initial %s type %s'
PANEL_STYLE = 'UI menu size %s minimum %s pull %s'
SLOTS = ('widget', 'part', 'origin', 'repeat delay', 'wrap', 'panel span',
         'detail', 'danger', 'medium', 'large', 'section', 'window',
         'scroll x','scroll y','glide x','glide y','goal x','goal y','hold x','hold y',
         'view focus','focus speed','last part','fold','fold speed','pane item','pane old',
         'band','band speed')
HELPERS = {key: ('slot',) for key in (TRACK, PAINT_WIDGET, CONTACT, PAGE_TRACK, WHEEL_TRACK, INDICATORS,
                                       PARTS, PICKERS, PRESENT, DRAW_PANEL, PANEL_INPUT, GEOMETRY, TRANSFER)}
HELPERS[ADJUST] = ('slot', 'side')
HELPERS[HIGHLIGHT] = ('x', 'y', 'width', 'height', 'role')
HELPERS[LIST_INPUT] = ('items','required')
HELPERS[BIND] = ('kind','initial','type')
HELPERS[PANEL_STYLE] = ('width', 'minimum', 'pull')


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


def options(n):
    get, put = slot_ops(n, n.v('UI slot'))
    return [put('trailing',arg('items')),put('first choice', n.length('UI choice labels')), n.call(PARSE, arg('items')),
            put('choices', sub(n.length('UI choice labels'), get('first choice'))),
            iff(AND(eq(arg('required'),1),eq(get('choices'),0)),[put('enabled',0)]),
            put('minimum', 1), put('maximum', maximum(1, get('choices')))]


def bind(n):
    i=n.v('UI slot')
    return [n.set('UI supplied',arg('initial')),n.call(REGISTER,arg('kind'),i),
            n.replace('UI widget',i,arg('type'))]


def panel_style(n):
    i = n.v('UI slot')
    return [n.replace('UI panel span', i, bound(abs_(arg('width')), arg('minimum'), 452)),
            n.replace('pull', i, bound(arg('pull'), 0, 2))]


def wrapper(n, kind):
    from .catalog_views import view_wrapper
    if kind in VIEWS:
        return view_wrapper(n,kind)
    a = arg
    i = n.v('UI slot')
    get, put = slot_ops(n, i)
    fields = FIELDS[kind]
    minimum_w = {STEPPER: 106, WHEEL: 88, PAGES: 60, SPIN: 44, RING: 44, GAUGE:104, TOOLS: 52,
                 SEARCH: 138, ENTRY:138, WELL:130, TREE: 144, DATE: 126, TIME: 112}.get(kind, 88)
    label = a('label') if 'label' in fields else ''
    body = [surface_call(n, minimum_w, {WHEEL:112, TREE:80, GAUGE:104}.get(kind,44),
                         1 if kind in (WHEEL, TREE) else 2, 24, label,
                         a('enabled') if kind not in PASSIVE else 0)]
    if kind in PANELS:
        low = {SHEET:220, DATE:258, TIME:208, WELL:248, EDIT:240}.get(kind,138)
        body += [n.call(PANEL_STYLE, a('panel width'), low, a('pull'))]
    if 'items' in fields:
        body += [n.call(LIST_INPUT, a('items'),int(kind not in (TREE,ALERT,POPOVER)))]
        if kind == ALERT:
            body.append(iff(eq(get('choices'), 0), [
                n.add('UI choice labels', 'OK'), put('choices', 1)]))
        elif kind == WELL:
            body.append(put('choices',minimum(36,get('choices'))))
        if kind == ALERT:
            body += [put('choices', minimum(3, get('choices')))]
        for field, dest in [('title', 'leading'), ('message', 'detail'),
                            ('destructive', 'danger'), ('medium', 'medium'), ('large', 'large')]:
            if field in fields:
                body.append(put(dest, a(field)))
        if kind in (CONTEXT,EDIT):
            body.append(put('step', bound(a('hold'), .15, 2)))
        if kind == TREE:
            body += [put('choices', minimum(64, get('choices'))), put('leading', a('expanded')),
                     put('detail', a('filter')), put('step', bound(a('row height'), 24, 52)),
                     n.replace('tr', i, add(6, div(get('step'), 2)))]
    elif kind in (SEARCH,ENTRY):
        body += [put('label', a('placeholder')), put('maximum', bound(rnd(a('limit')), 1, 96)),
                 put('panel span', bound(abs_(a('focused width')), 182, 440))]
    elif kind in (DATE, TIME):
        body += [put('choices', 0), put('trailing', ''), put('step', rnd(a('week start' if kind==DATE else 'minute step')))]
        if kind == TIME:
            body.append(put('continuous', a('24 hour')))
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
    elif kind == GAUGE:
        body += [put('minimum', minimum(a('minimum'), a('maximum'))),
                 put('maximum', maximum(a('minimum'), a('maximum'))),
                 put('detail', a('unit')),put('accent',a('color'))]
    body += [n.call(BIND,kind,a('value') if 'value' in fields else 1,2 if kind in PANELS else 1)]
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
    visible = minimum(10, get('maximum'))
    step = minimum(18, div(sub(w, 12), visible))
    position = add(div(add(visible, 1), 2), div(sub(v('UI pointer x'), x), step))
    # Freeze the grab origin while the window follows the chosen page.
    return [put('section', visible),
            put('window', bound(sub(get('value'), 6), 0, sub(get('maximum'), visible))),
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
    from .catalog_views import MOVE, focus
    from .catalog_fields import FIND, OUTLINE
    from .catalog_schedule import FORMAT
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
    dial = OR(eq(k, RING),eq(k, GAUGE))
    return [put('part', 0),
            iff(OR(eq(k, SPIN), dial), [
                iff(eq(k, SPIN), [
                    iff(eq(get('continuous'), 1), [put('indicator', mod(floor(mul(v('UI motion now'), 12)), 12))],
                        [put('indicator', 0)])],
                    [put('value', bound(get('initial'), get('minimum'), get('maximum')))])],
                [iff(OR(eq(k, STEPPER), OR(eq(k, PAGES), OR(eq(k, WHEEL), OR(eq(k, POPUP), eq(k, SHEET))))),
                     [iff(lt(current, get('minimum')), [put('value', get('minimum'))]),
                      iff(gt(current, get('maximum')), [put('value', get('maximum'))]),
                      iff(NOT(eq(k, STEPPER)), [put('value', rnd(current))])]),
                 iff(eq(get('fresh'), 1), [put('indicator', current), put('origin', 0)]),
                 iff(OR(eq(k, SEARCH),eq(k,ENTRY)), [n.call(FIND, i)]),
                 iff(eq(k, TREE), [n.call(OUTLINE, i)]),
                 iff(eq(get('widget'), 3),[n.call(MOVE,i)]),
                 iff(OR(eq(k, DATE), eq(k, TIME)), [n.call(FORMAT, i)]),
                 iff(eq(k, PAGES), [n.call(PAGE_TRACK, i)]),
                 iff(eq(get('enabled'), 1), [
                     iff(eq(k, STEPPER), stepper),
                     iff(gt(get('choices'), 0), [iff(eq(k, TOOLS), tools),
                         iff(eq(k, WHEEL), [n.call(WHEEL_TRACK, i)])]),
                     iff(eq(get('widget'), 2), [n.call(PRESENT, i)])])]),
            iff(dial, [n.set('UI widget target', div(sub(current,get('minimum')),
                    maximum(.000001, sub(get('maximum'),get('minimum')))))],
                [n.set('UI widget target', current)]),
            iff(AND(dial, eq(get('fresh'), 1)), [put('indicator', v('UI widget target'))]),
            iff(OR(dial, OR(eq(k, PAGES), AND(eq(k, WHEEL), OR(NOT(down), release)))),
                spring(n, get, put, 'indicator', 'momentum', v('UI widget target'))),
            n.set('UI contact', 0),
            iff(AND(hover, eq(get('enabled'), 1)), [
                n.set('UI contact', .45), iff(down, [n.set('UI contact', 1)])]),
            *spring(n, get, put, 'lift', 'lift speed', v('UI contact')),
            *focus(n,get,put),
            put('preview', current),
            iff(eq(k, WHEEL), [put('preview', bound(rnd(get('indicator')), 1, get('maximum')))]),
            iff(AND(OR(eq(k, SHEET), OR(eq(k,TIME),eq(k,WELL))), eq(v('UI modal'), i)), [put('preview', v('UI draft'))]),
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
    from . import catalog_color
    from . import catalog_art as art, catalog_panels as panels, catalog_fields as fields, catalog_schedule as schedule
    from .presentation import TITLE, text
    from . import catalog_views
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
    fields.define(n)
    catalog_color.define(n)
    schedule.define(n)
    catalog_views.define(n)
    bodies = {**{code: wrapper(n, k) for k, code in API.items()},
              BIND:bind(n), LIST_INPUT: options(n), PANEL_STYLE: panel_style(n),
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
    insert_before(n, press, [iff(gt(v('UI keyboard'),0), [n.set('UI hover id',0),n.set('UI hover layer',0)]),
        iff(gt(modal, 0), [
        iff(valid, [n.set('UI hover id', 0), n.set('UI hover row', 0), n.set('UI hover layer', 0)],
            panels.reset(n))])])
    append('UI foreground signature', [
        iff(gt(modal, 0), [n.set('preparedScene', join(v('preparedScene'), join('/', v(key))))
                            for key in ('UI modal hit', 'UI modal press', 'UI draft', 'UI panel start',
                                        'UI opening', 'UI detent', 'UI tip x', 'UI presenting',
                                        'UI panel hover','UI prior hover','UI panel weight','UI prior weight')])])
    panels.install_compositor(n)
    art.install_edge_clip(n)
    from .catalog_demo import install
    install(n, studio)
    fields.keyboard(n)

