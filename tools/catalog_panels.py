"""Topmost presentation, source-anchored motion and sheet detents.

The modal owns the pointer until it has returned to its source. Add a
temporary last entry to the existing private glass stack only during the
render pass. The other menus retain their own rows, state and event paths.
"""
from .catalog import (ACTIONS, ALERT, DRAW_PANEL, GEOMETRY, HIGHLIGHT, PANEL_INPUT, CONTEXT, DATE, TIME, WELL, PARTS, EDIT,
                      POPOVER, POPUP, PULL, SHEET, TRANSFER, bound, choice, space)
from .catalog_art import WHITE, label
from .menu_layers import (COVER, PRIVATE, SHADE, TOP, clamp1, count, insert_before, mix, procs,
                          sprite_alpha)
from .menu_timing import SOLVE
from .stable_pen import arg, iff
from .system_controls import FIRE, LINE, TEXT, slot_ops
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, lt, math,
                            maximum, minimum, mul, repeat, sub)


def item_focus(n, item):
    """Keep both sides of an interrupted hover, including pointer exit."""
    v = n.v
    return add(mul(eq(item,v('UI panel hover')),v('UI panel weight')),
               mul(eq(item,v('UI prior hover')),v('UI prior weight')))


def focus_panel(n, get):
    v = n.v
    hit, active = v('UI modal hit'), v('UI panel hover')
    # Release over another item should not extinguish the old row in one
    # frame. Input always follows the pointer while the feedback settles.
    interactive=AND(eq(v('UI presenting'),1),NOT(OR(eq(active,0),eq(active,-4))))
    target = mul(interactive,add(.56,mul(.44,eq(active,v('UI modal press')))))
    return [iff(NOT(eq(hit,active)), [
                n.set('UI return focus',mul(eq(hit,v('UI prior hover')),v('UI prior weight'))),
                n.set('UI prior hover',active),n.set('UI prior weight',v('UI panel weight')),
                n.set('UI prior weight speed',0),
                n.set('UI panel hover',hit), n.set('UI panel weight',v('UI return focus')),
                n.set('UI panel weight speed',0)]),
            *advance(n,get,'panel weight',target,.72),
            *advance(n,get,'prior weight',0,.72)]


def reset(n):
    return [n.set('UI modal', 0), n.set('UI presenting', 0), n.set('UI modal layer', 0),
            n.set('UI opening', 0), n.set('UI modal hit', 0), n.set('UI modal press', 0),
            n.set('UI tip direction', 0), n.set('UI tracking menu', 0), n.set('UI morph id', 0)]


def present(n):
    """Tap to present. A sheet edits a draft until Done commits it."""
    from .catalog_schedule import START, INPUT
    i, v = arg('slot'), n.v
    get, put = slot_ops(n, i)
    k = get('kind')
    bindings = [n.set('UI draft', get('value')), n.set('UI panel start', 0), n.set('UI modal items', get('trailing')),
                iff(AND(OR(eq(k, POPUP), eq(k, SHEET)), gt(get('choices'), 7)),
                    [n.set('UI panel start', mul(6, floor(div(sub(get('value'), 1), 6))))]),
                # Keep the row that determined placement independent of the
                # selection. A different choice must not recenter a closing menu.
                n.set('UI anchor option', sub(get('value'), v('UI panel start')))]
    launch = [n.set('UI modal', i), n.set('UI modal kind', k), n.set('UI presenting', 1), *bindings,
              n.set('UI selected text', get('label')),
              n.set('UI modal press', 0), n.set('UI modal hit', 0),
              *[n.set('UI '+which+' '+field,0) for which in ('panel','prior') for field in ('hover','weight','weight speed')],
              *[n.set('UI ' + key, 0) for key in ('zoom', 'zoom speed', 'flight', 'flight speed',
                                                  'detent', 'detent speed', 'large stop')]]
    tap = AND(eq(v('UI edge'), 0), AND(eq(v('UI pressed id'), i),
              AND(eq(v('UI hover id'), i), eq(v('UI moved'), 0))))
    # A press-and-hold can flow into a menu row in a single gesture.
    held = AND(eq(v('UI pressed id'), i), AND(eq(v('UI down'), 1), eq(v('UI moved'), 0)))
    context = eq(k, CONTEXT)
    pick = OR(eq(k,DATE),eq(k,TIME))
    picker_input = OR(pick,eq(k,WELL))
    selection = OR(context,eq(k,EDIT))
    supports_slide = OR(selection, OR(eq(k, POPUP), OR(eq(k, PULL), eq(k, ACTIONS))))
    threshold = mix(.30, get('step'), mul(1,selection))
    # Both the option list and the pickers use the rendered corner radius.
    # The transparent corners belong to the outside-dismiss region.
    def overhang(axis, size):
        delta = sub(v('UI pointer '+axis),v('UI panel '+axis))
        return maximum(0,sub(abs_(delta),sub(div(v('UI panel '+size),2),v('UI panel radius'))))
    def square(key):
        return mul(v(key),v(key))
    inside = [n.set('UI corner x',overhang('x','w')),n.set('UI corner y',overhang('y','h')),
              n.set('UI modal hit',-4),
              iff(NOT(gt(add(square('UI corner x'),square('UI corner y')),square('UI panel radius'))),
                  [n.set('UI modal hit',0)])]
    body = [iff(eq(v('UI modal'), 0), [
                iff(AND(held, supports_slide), [
                    iff(eq(v('UI edge'), 1), [put('lift time', 0)],
                        [put('lift time', add(get('lift time'), v('UI motion dt')))])]),
                iff(AND(tap,context), [n.call(FIRE,i,get('label'),0)]),
                iff(OR(AND(tap,NOT(context)), AND(AND(held, supports_slide), gt(get('lift time'), threshold))), [
                    *launch, n.set('UI tracking menu', v('UI down')),iff(pick,[n.call(START,i)])])]),
            iff(eq(v('UI modal'), i), [
                # Live bindings can replace the choices while this menu is
                # open. Never commit a missing draft or read a sibling slot.
                iff(NOT(eq(v('UI modal items'), get('trailing'))), [
                    *bindings, n.set('UI modal press', 0), n.set('UI tracking menu', 0), n.call(GEOMETRY, i)]),
                # A tap on a returning button keeps the current pose and speed.
                iff(AND(AND(eq(v('UI presenting'), 0),NOT(context)), AND(eq(v('UI edge'), 1),
                    AND(lt(abs_(sub(v('UI pointer x'), n.item('x', i))), div(n.item('w', i), 2)),
                        lt(abs_(sub(v('UI pointer y'), n.item('y', i))), div(n.item('h', i), 2))))),
                    [n.set('UI presenting', 1), n.set('UI modal press', 0), n.set('UI modal hit', 0),
                     iff(pick,[n.set('UI draft',get('value')),n.call(START,i)])],
                    [iff(AND(gt(v('UI opening'), .05), eq(v('UI presenting'), 1)), [
                        *inside,iff(picker_input,[n.call(INPUT,i)],[n.call(PANEL_INPUT, i)])])]),
                iff(eq(v('UI edge'), 0), [n.set('UI tracking menu', 0)]),
                *advance(n, get, 'flight', v('UI presenting'), .84),
                *advance(n, get, 'zoom', v('UI presenting')),
                *focus_panel(n,get),
                iff(AND(eq(k, SHEET), NOT(AND(eq(v('UI modal press'), -1), eq(v('UI down'), 1)))),
                    advance(n, get, 'detent', v('UI large stop'))),
                n.set('UI opening', clamp1(v('UI zoom'))),
                iff(AND(eq(v('UI presenting'), 0), AND(eq(v('UI zoom'), 0), eq(v('UI flight'), 0))),
                    reset(n))])]
    return body


def advance(n, get, key, goal, factor=1):
    v = n.v
    name = 'UI ' + key
    return [n.call(SOLVE, v(name), v(name + ' speed'), goal, mul(factor, get('response')),
                   get('bounce'), v('UI motion dt')),
            n.set(name, v('UI spring p')), n.set(name + ' speed', v('UI spring v'))]


def geometry(n):
    from .catalog_color import STEP, size
    i, v = arg('slot'), n.v
    get, _ = slot_ops(n, i)
    k = get('kind')
    x, y, w, h = space(n, i)
    width, height = v('UI destination width'), v('UI destination height')
    cx, cy = v('UI destination x'), v('UI destination y')
    rows, header, pitch = v('UI visible rows'), v('UI head depth'), v('UI modal pitch')
    scale = v('UI zoom fit')
    # Fit the final destination first. Interpolate between complete poses,
    # retaining a small rebound at both ends without inverting the corners.
    result = [n.set('UI destination width', get('panel span')),
              n.set('UI visible rows', minimum(7, get('choices'))),
              iff(gt(get('choices'), 7), [n.set('UI visible rows', add(1,
                  minimum(6, sub(get('choices'), v('UI panel start')))))]),
              n.set('UI head depth', 6), n.set('UI modal pitch', 36),
              iff(eq(k, ACTIONS), [n.set('UI head depth', 40)]),
              iff(OR(eq(k, ALERT), eq(k, POPOVER)), [n.set('UI head depth', 69)]),
              n.set('UI destination height', add(add(header, mul(rows, pitch)), 6)),
              iff(eq(k,WELL),size(n,get)),
              n.set('UI destination x', x),
              # Inline actions open toward the side with room.
              n.set('UI destination y', sub(y, div(sub(height, h), 2))),
              iff(lt(sub(cy, div(height, 2)), -172),
                  [n.set('UI destination y', add(y, div(sub(height, h), 2)))]),
              iff(eq(k, CONTEXT), [
                  n.set('UI preview gap',add(9,div(add(h,height),2))),
                  n.set('UI destination y',sub(y,v('UI preview gap'))),
                  iff(lt(sub(cy,div(height,2)),-172),[n.set('UI destination y',add(y,v('UI preview gap')))])]),
              iff(OR(eq(k,DATE),eq(k,TIME)), [
                  n.set('UI destination height',add(228,mul(56,eq(k,DATE)))),
                  n.set('UI destination y',sub(y,div(sub(height,h),2))),
                  iff(lt(y,0),[n.set('UI destination y',add(y,div(sub(height,h),2)))])]),
              iff(eq(k, POPUP), [
                  n.set('UI destination y', add(y, mul(pitch, sub(minimum(rows, v('UI anchor option')),
                                                                div(add(rows, 1), 2))))) ]),
              iff(eq(k, POPOVER), [
                  n.set('UI destination y', add(y, add(div(add(h, height), 2), 12))),
                  iff(gt(add(cy, div(height, 2)), 172), [
                      n.set('UI destination y', sub(y, add(div(add(h, height), 2), 12)))])]),
              iff(eq(k, ALERT), [n.set('UI destination x', 0), n.set('UI destination y', 0)]),
              # Grow one horizontal strip above the selection. The source
              # stays in the same body and remains readable during a sweep.
              iff(eq(k,EDIT), [
                  n.set('UI visible rows',minimum(4,get('choices'))),
                  iff(gt(get('choices'),4),[n.set('UI visible rows',add(1,
                      minimum(3,sub(get('choices'),v('UI panel start')))))]),
                  n.set('UI destination height',88),n.set('UI destination y',add(y,22))]),
              iff(eq(k, SHEET), [
                  n.set('UI destination x', 0), n.set('UI head depth', 54),
                  n.set('UI compact height', bound(abs_(get('medium')),
                      maximum(128, add(62, mul(24, rows))), 285)),
                  n.set('UI height range', sub(bound(abs_(get('large')),
                      add(v('UI compact height'), 30), 332), v('UI compact height'))),
                  n.set('UI destination height', add(v('UI compact height'),
                      mul(v('UI height range'), v('UI detent')))),
                  *n.clip('UI destination height', 98, 342),
                  n.set('UI modal pitch', minimum(49, div(sub(height, 60), maximum(1, rows)))),
                  n.set('UI destination y', add(-169, div(height, 2)))]),
              n.set('UI zoom fit', bound(v('UI zoom'), -.025, 1.055)),
              n.set('UI panel w', bound(mix(mul(w, n.item('scaleX', i)), width, scale), 44, 462)),
              n.set('UI panel h', bound(mix(mul(h, n.item('scaleY', i)), height, scale), 32, 344))]
    for axis, dest, size, source, limit in [('x', cx, width, x, 234), ('y', cy, height, y, 174)]:
        name = 'UI panel ' + axis
        edge = div(v('UI panel ' + ('w' if axis == 'x' else 'h')), 2)
        result += [*n.clip('UI destination ' + axis, sub(div(size, 2), limit), sub(limit, div(size, 2))),
                   n.set(name, mix(source, dest, bound(v('UI flight'), -.025, 1.05)))]
        if axis == 'y':
            # An explanatory popover grows away from its button. Pin the near
            # edge to the fitted destination, even when reversing a close.
            result += [iff(eq(k, POPOVER), [
                n.set(name, add(cy, mul(sub(edge, div(height, 2)), sub(mul(2,gt(cy,y)),1))))])]
        result += n.clip(name, sub(edge, limit), sub(limit, edge))
    # Keep every inner row six points inside its container. The header,
    # row centers and hit zones all share this fitted vertical transform.
    result += [n.set('UI panel radius', minimum(mix(mul(n.item('r', i), n.item('scaleY',i)),
                                                    add(6, div(pitch, 2)), v('UI opening')),
                                                   div(minimum(v('UI panel h'), v('UI panel w')), 2))),
               n.set('UI panel top', add(v('UI panel y'), div(v('UI panel h'), 2))),
               n.set('UI panel scale', div(v('UI panel h'), height)),
               iff(eq(k,WELL),[n.set(STEP,div(sub(v('UI panel w'),18),6))]),
               n.set('UI row origin', sub(v('UI panel top'), mul(header, v('UI panel scale')))),
               n.set('UI row pitch', mul(pitch, v('UI panel scale'))),
               n.set('UI shared title', mul(1,OR(eq(k,TIME),eq(k,EDIT)))),
               iff(eq(k,EDIT),[n.set('UI command step',div(sub(v('UI panel w'),12),maximum(1,rows)))]),
               iff(OR(AND(eq(k, SHEET), eq(get('label'), get('leading'))),
                      AND(eq(k, POPUP), OR(lt(get('choices'), 8),
                          eq(floor(div(sub(v('UI draft'), 1), 6)), div(v('UI panel start'), 6))))),
                   [n.set('UI shared title', 1)]),
               n.set('UI tip direction', 0),
               iff(AND(eq(k, POPOVER), gt(v('UI opening'), .6)), [
                   n.set('UI tip direction', 1),
                   iff(gt(v('UI panel y'), y), [n.set('UI tip direction', -1)]),
                   n.set('UI tip length', mul(9, clamp1(mul(2.5, sub(v('UI opening'), .6))))),
                   n.set('UI tip x', x),
                   *n.clip('UI tip x', add(sub(v('UI panel x'), div(v('UI panel w'), 2)), 41),
                           sub(add(v('UI panel x'), div(v('UI panel w'), 2)), 41))])]
    return result


def drag_sheet(n):
    """Tap to cycle, drag with resistance, project the release velocity."""
    v = n.v
    d = v('UI detent')
    velocity = v('UI detent speed')
    delta = div(sub(v('UI pointer y'), v('UI down y')), v('UI height range'))
    raw = v('UI proposed stop')
    target = v('UI predicted stop')
    return [iff(eq(v('UI moved'), 1), [
        n.set('UI proposed stop', add(v('UI initial stop'), delta)),
        iff(lt(raw, 0), [n.set('UI proposed stop', mul(.72, raw))]),
        iff(gt(raw, 1), [n.set('UI proposed stop', add(1, mul(.004, math('atan', sub(raw, 1))))) ]),
        *n.clip('UI proposed stop', -.65, 1.24),
        n.set('UI detent speed', bound(mix(velocity,
            div(sub(raw, d), maximum(.008, v('UI motion dt'))), .6), -6, 6)),
        n.set('UI detent', raw),
        iff(eq(v('UI edge'), 0), [
            n.set('UI predicted stop', add(d, mul(.13, velocity))),
            iff(lt(target, -.30), [n.set('UI presenting', 0)],
                [n.set('UI large stop', mul(1, gt(target, .5)))])])],
        [iff(eq(v('UI edge'), 0), [n.set('UI large stop', sub(1, v('UI large stop')))])])]


def panel_input(n):
    i, v = arg('slot'), n.v
    get, put = slot_ops(n, i)
    k = get('kind')
    x, w = v('UI panel x'), v('UI panel w')
    row, down = v('UI modal hit'), v('UI modal press')
    dx, dy = sub(v('UI pointer x'), x), sub(v('UI panel top'), v('UI pointer y'))
    rows, pitch = v('UI visible rows'), v('UI row pitch')
    offset = v('UI panel start')
    index = add(offset, row)
    count = sub(7,mul(3,eq(k,EDIT)))
    page = AND(gt(get('choices'), count), eq(row, rows))
    commit = [put('value', v('UI draft')), n.call(FIRE, i, choice(n, get, get('value')), get('value')),
              n.set('UI presenting', 0)]
    choose = [iff(page, [
                n.change('UI panel start',sub(count,1)),
                iff(NOT(lt(offset, get('choices'))), [n.set('UI panel start', 0)])],
                [n.set('UI draft', index), iff(NOT(eq(k, SHEET)), commit)])]
    return [iff(eq(row,0), [
                n.set('UI modal hit', add(1, floor(div(sub(v('UI row origin'), v('UI pointer y')), pitch)))),
                iff(eq(k,EDIT), [
                    n.set('UI modal hit',0),
                    iff(lt(dy,mul(44,v('UI panel scale'))), [
                        n.set('UI modal hit',add(1,floor(div(sub(add(dx,div(w,2)),6),v('UI command step')))))])]),
                iff(OR(lt(row, 1), gt(row, rows)), [n.set('UI modal hit', 0)]),
                iff(AND(eq(k, SHEET), lt(dy, mul(54, v('UI panel scale')))), [
                    n.set('UI modal hit', -1),
                    iff(AND(gt(dy, 16), gt(abs_(dx), sub(div(w, 2), 63))), [
                        n.set('UI modal hit', -2), iff(gt(dx, 0), [n.set('UI modal hit', -3)])])])]),
            iff(eq(v('UI edge'), 1), [n.set('UI modal press', row),
                 iff(eq(row, -1), [n.set('UI initial stop', v('UI detent'))]),
                 iff(AND(eq(row, -4), NOT(eq(k, ALERT))), [n.set('UI presenting', 0)])]),
            iff(eq(down, -1), [
                iff(gt(abs_(sub(v('UI pointer y'), v('UI down y'))), 3), [n.set('UI moved', 1)]),
                *drag_sheet(n)]),
            iff(AND(eq(v('UI tracking menu'), 1), eq(v('UI moved'), 1)), [
                n.set('UI modal press', row),
                iff(AND(eq(row, -4), eq(v('UI edge'), 0)), [n.set('UI presenting', 0)])]),
            iff(eq(v('UI edge'), 0), [
                iff(eq(row, down), [
                    iff(eq(row, -3), commit),
                    iff(eq(row, -2), [n.set('UI presenting', 0)]),
                    iff(AND(gt(row, 0), OR(page, NOT(gt(index, get('choices'))))), choose)]),
                n.set('UI modal press', 0)]),
            # Only vertical option rows use the sliding list highlight.
            # Header commands and the horizontal Edit strip retain their
            # individual targets. Date, time and color use separate inputs.
            iff(AND(gt(row,0),NOT(eq(k,EDIT))), [
                put('part',row),n.set('UI list aim',mul(sub(row,.5),pitch))])]


def transfer(n):
    """Keep one copy of the selected word or a matching sheet title.

    Interpolate the anchor, alignment and scale in local text space. The
    text routine measures the visible characters even when truncated.
    """
    from .catalog_schedule import NAME, NUM
    v, i = n.v, arg('slot')
    get, _ = slot_ops(n, i)
    popup = eq(get('kind'), POPUP)
    x, y, w, _ = space(n, i)
    px, pw = v('UI panel x'), v('UI panel w')
    sx, sy = n.item('scaleX', i), n.item('scaleY', i)
    t = v('UI word phase')
    row = sub(v('UI draft'), v('UI panel start'))
    return [n.set('UI word phase', v('UI opening')),
            n.set('UI word size', 1),
            n.set('UI word text', get('leading')),
            n.set('UI word align', 'center'),
            n.set('UI word width', mix(sub(w, 24), sub(pw, 138), t)),
            n.set('UI word x', px),
            n.set('UI word y', mix(v('UI panel y'), sub(v('UI panel top'), mul(34, v('UI panel scale'))), t)),
            iff(eq(get('kind'),EDIT), [
                n.set('UI word y',sub(v('UI panel y'),mul(22,t))),
                n.set('UI word width',sub(pw,24)),
                n.set('UI word text',get('label')),
                iff(NOT(eq(get('label'),v('UI selected text'))),[
                    *sprite_alpha(n,abs_(sub(1,mul(2,t)))),
                    iff(gt(t,.5),[n.set('UI word text',v('UI selected text'))])])]),
            iff(eq(get('kind'),TIME),[
                n.set('UI word size',.93),
                n.set('UI word text',get('label')),
                iff(eq(v('UI presenting'),1),[n.call(NAME,v('UI draft'),get('continuous')),
                                               n.set('UI word text',v(NUM))]),
                n.set('UI word width',mix(sub(w,24),sub(pw,124),t)),
                n.set('UI word y',mix(v('UI panel y'),sub(v('UI panel top'),mul(25,v('UI panel scale'))),t))]),
            iff(popup, [
                n.set('UI word size', .97),
                n.set('UI word text', choice(n, get, v('UI draft'))),
                n.set('UI word align', 'moving'),
                n.set('UI word width', mix(sub(w, 44), div(sub(pw, 50), .97), t)),
                n.set('UI word x', mix(sub(px, mul(10, sx)), add(sub(px, div(pw, 2)), 19), t)),
                n.set('UI word y', mix(v('UI panel y'), sub(v('UI row origin'), mul(sub(row, .5), v('UI row pitch'))), t))]),
            n.set('UI cx', v('UI word x')), n.set('UI cy', v('UI word y')),
            n.set('UI ink scale x', mix(sx, v('UI word size'), t)),
            n.set('UI ink scale y', mix(sy, v('UI word size'), t)),
            n.call(TEXT, v('UI word text'), v('UI cx'), v('UI cy'), v('UI word width'), v('UI word align')),
            n.set('UI ink scale x', 1), n.set('UI ink scale y', 1), *sprite_alpha(n,1)]


def panel_paint(n):
    from .catalog_fields import row_band
    from .catalog_color import FACE
    from .catalog_schedule import CALENDAR, DIALS
    from .catalog_color import GRID
    v, i = n.v, arg('slot')
    get, _ = slot_ops(n, i)
    k, j, pos = get('kind'), v('UI painted row'), v('UI row center')
    hit, press = v('UI modal hit'), v('UI modal press')
    x, y, w = v('UI panel x'), v('UI panel y'), v('UI panel w')
    pitch, top, scale = v('UI row pitch'), v('UI panel top'), v('UI panel scale')
    left = sub(x, div(w, 2))
    font = v('UI panel font')
    idx = add(j, v('UI panel start'))
    def header(value, distance, size=1):
        return label(n, value, x, sub(top, mul(distance, scale)), sub(w, 26), mul(size, font))
    def command(title, side, key):
        return label(n, title, add(x, mul(side, sub(div(w, 2), 40))),
                     sub(top, mul(34, scale)), 56, mul(font, add(.83, mul(.12, item_focus(n,key)))))
    head = [iff(eq(k, ACTIONS), [header(get('leading'), 22, .88)]),
            iff(OR(eq(k, ALERT), eq(k, POPOVER)), [
                header(get('leading'), 24, 1.02), header(get('detail'), 47, .80)]),
            iff(eq(k, SHEET), [
                n.call(LINE, x, sub(top, mul(10, scale)), mul(36, font), mul(4.3, font), WHITE,
                       sub(57, mul(36, item_focus(n,-1)))),
                command('Cancel', -1, -2), command('Done', 1, -3),
                iff(eq(v('UI shared title'), 0), [
                    label(n, get('leading'), x, sub(top, mul(34, scale)), sub(w, 138), font)])])]
    selectable = OR(eq(k, POPUP), eq(k, SHEET))
    more = AND(gt(get('choices'), sub(7,mul(3,eq(k,EDIT)))), eq(j, v('UI visible rows')))
    role = v('UI row role name')
    row = [n.set('UI row center', sub(v('UI row origin'), mul(sub(j, .5), pitch))),
           n.set('UI row content', choice(n, get, idx)), n.set('UI row role name', ''),
           iff(AND(OR(eq(k,CONTEXT),OR(eq(k, ACTIONS), eq(k, ALERT))), eq(idx, get('danger'))),
               [n.set('UI row role name', 'danger')]),
           iff(AND(selectable, eq(idx, v('UI draft'))), [n.set('UI row role name', 'checked')]),
           iff(more, [n.set('UI row role name', ''), n.set('UI row content', 'More…'),
                      iff(gt(idx, get('choices')), [n.set('UI row content', 'First…')])]),
           iff(eq(k,EDIT), [
               n.set('UI command x',add(add(left,6),mul(v('UI command step'),sub(j,.5)))),
               n.set('UI row center',sub(top,mul(23,scale))),
               n.call(HIGHLIGHT,v('UI command x'),pos,sub(v('UI command step'),3),mul(32,scale),role),
               label(n,v('UI row content'),v('UI command x'),pos,sub(v('UI command step'),9),mul(.94,font))
           ],[n.call(HIGHLIGHT, x, pos, sub(w, 15), sub(pitch, 3), role),
           iff(OR(eq(k, ALERT), eq(k, POPOVER)), [
               label(n, v('UI row content'), x, pos, sub(w, 28), mul(.93, font))],
               [iff(NOT(AND(eq(k, POPUP), eq(role, 'checked'))), [
                   label(n, v('UI row content'), add(left, 19), pos, sub(w, 50), mul(.97, font), 'left')])]),
           iff(eq(role, 'checked'), [n.call('UI symbol %s x %s y %s', 'check', add(left, sub(w, 23)), pos)])]),
           n.change('UI painted row', 1)]
    phase = v('UI opening')
    # The original title rides the lens up toward its heading. Where the
    # string changes, fade the outgoing run before the rows reach full size.
    # A matching title is drawn only by TRANSFER, with no second glyph run.
    return [n.set('UI draw layer', v('UI modal layer')), n.set('UI art id', i),
            n.set('UI cx', x), n.set('UI cy', y),
            n.set('UI panel font', bound(scale, .45, 1.04)),
            iff(AND(eq(i, v('UI morph id')), lt(phase, .56)), [
                *sprite_alpha(n, clamp1(sub(1.26,mul(2.32,phase)))),
                n.set('UI cy', mix(y, sub(top, mul(25, scale)), clamp1(mul(2,phase)))),
                iff(eq(k,WELL), [n.call(FACE,i)], [n.call(PARTS,i)]),
                n.set('UI cx',x), n.set('UI cy',y)]),
            *sprite_alpha(n, clamp1(mul(1.55, sub(phase, .30)))),
            iff(gt(v('UI ink opacity'), .002), [
                iff(eq(k,DATE), [n.call(CALENDAR,i)], [
                    iff(eq(k,TIME), [n.call(DIALS,i)], [
                        iff(eq(k,WELL),[n.call(GRID,i)],[
                            *head,
                            n.set('UI item lift',clamp1(get('view focus'))),
                            *row_band(n,get,x,v('UI row origin'),sub(w,12),mul(pitch,v('UI visible rows')),pitch),
                            n.set('UI painted row', 1), repeat(v('UI visible rows'), row)])])])]),
            *sprite_alpha(n, 1),
            iff(eq(v('UI shared title'), 1), [n.call(TRANSFER, i)]),
            n.set('UI draw layer', 0)]


def highlight(n):
    v = n.v
    x, y, w, h, role = [arg(s) for s in ('x', 'y', 'width', 'height', 'role')]
    j = v('UI painted row')
    return [n.set('UI fill color', WHITE), n.set('UI fill alpha', 100),
            iff(eq(role, 'danger'), [n.set('UI fill color', 0xFF4D53), n.set('UI fill alpha', 40)],
                [iff(OR(eq(role, 'checked'), eq(v('UI modal kind'), ALERT)), [n.set('UI fill alpha', 84)])]),
            iff(eq(v('UI modal kind'),EDIT),[n.change('UI fill alpha',mul(-25,item_focus(n,j)))]),
            iff(lt(v('UI fill alpha'), 100), [
                n.call(LINE, x, y, w, h, v('UI fill color'), v('UI fill alpha'))])]


def install_compositor(n):
    """Append after normal hit testing and remove before the next UI pass."""
    v, b = n.v, n.blocks
    owner, layer = v('UI modal'), v('UI modal layer')
    cursor = next(k for k in procs(n, n.definition(TEXT), 'data_setvariableto')
                  if b[k]['fields']['VARIABLE'][0] == 'UI cursor x')
    n.attach(cursor, [iff(eq(arg('align'), 'moving'), [
        n.change('UI cursor x', mul(div(v('UI measured'), -2), sub(1, v('UI word phase'))))])],
        b[cursor]['next'])
    # Empty columns also receive a cell. Otherwise an overlapping standard
    # submenu would read a field belonging to another panel on a later frame.
    columns = [name for name in n.list_ids if name.startswith('UI layer ')]
    values = {'owner': owner, 'goal': 1, 'p': v('UI surface coverage'), 'fade': 1,
              'r': v('UI panel radius'), 'rows': v('UI visible rows'), 'pitch': v('UI row pitch'),
              **{d: v('UI panel ' + d) for d in 'xywh'}}
    start = n.sequence(n.definition('UI begin'))[0]
    insert_before(n, start, [iff(gt(layer, 0), [
        *[n.list_op('data_deleteoflist', s, INDEX=layer) for s in columns], n.set('UI modal layer', 0)])])
    # The prior pose owns the hit. The current pose owns this frame's
    # texture, label, outline and coverage, including undershoot on return.
    end = n.sequence(n.definition('UI settle'))[-1]
    n.attach(end, [n.set('UI morph id',0), iff(gt(owner, 0), [
        n.call(GEOMETRY,owner),
        n.set('UI surface coverage',v('UI opening')),
        # Mask the old ink before the explanation starts fading in.
        iff(eq(v('UI modal kind'),POPOVER), [
            n.set('UI surface coverage',minimum(1,mul(3.4,v('UI opening'))))]),
        iff(NOT(OR(eq(v('UI modal kind'),CONTEXT), eq(v('UI modal kind'),POPOVER))), [
            n.set('UI morph id',owner), n.set('UI surface coverage',1)]),
        *[n.add(s, values.get(s[len('UI layer '):], 0)) for s in columns],
        n.set('UI modal layer', count(n))])], None)
    # Retain quality, material, normal and light setup for the source. Exclude
    # it only from the base distance field, so it cannot refract itself.
    for key in procs(n,n.definition('LG prepare'),'data_addtolist'):
        name = b[key]['fields']['LIST'][0]
        if name not in ('activeIDs','groupIDs'):
            continue
        binding = b[key]['inputs']['ITEM'][1]
        if isinstance(binding, str):
            assert b[binding]['opcode'] == 'data_variable'
            binding = [12, *b[binding]['fields']['VARIABLE']]
        assert binding == v('j')
        insert_before(n,key,[iff(NOT(eq(v('j'),v('UI morph id'))), [n.add(name,v('j'))])])
        before,after=b[key]['parent'],b[key]['next']
        b[before]['next']=after
        if after:
            b[after]['parent']=before
        n.remove(key)
    # A large sheet becomes more opaque without changing the source material.
    first = n.sequence(n.definition(PRIVATE))[0]
    tall = AND(gt(layer, 0), eq(v('UI modal kind'), SHEET))
    insert_before(n, first, [iff(tall, [
        n.set('UI source density', n.item('matAlpha', owner)),
        n.replace('matAlpha', owner, mix(v('UI source density'), .94,
                  mul(v('UI opening'), clamp1(v('UI detent')))))])])
    n.attach(n.sequence(n.definition(PRIVATE))[-1], [iff(tall, [
        n.replace('matAlpha', owner, v('UI source density'))])], None)
    # Reuse the existing composited glass, swapping only its foreground.
    draw = next(k for k in procs(n, n.definition(TOP), 'procedures_call')
                if b[k]['mutation']['proccode'] == 'UI paint panel %s')
    branch = b[draw]['parent']
    new = n.emit(iff(eq(v('UI replay panel'), layer), [n.call(DRAW_PANEL, owner)], []), branch)
    b[new]['inputs']['SUBSTACK2'] = [2, draw]
    b[draw]['parent'] = new
    b[branch]['inputs']['SUBSTACK'][1] = new
    # The text compositor already masks stamps under floating glass. Apply
    # that same coverage to the dots, tracks and pressed backgrounds in Pen.
    alpha = next(k for k in procs(n, n.definition(LINE), 'data_setvariableto')
                 if b[k]['fields']['VARIABLE'][0] == 'UI cap alpha')
    n.attach(alpha, [iff(gt(layer, v('UI draw layer')), [
        n.call(COVER, arg('x'), arg('y'), div(v('UI cap diameter'), 2)),
        n.set('UI cap alpha', mix(v('UI cap alpha'), 100, v('UI front cover')))])], b[alpha]['next'])
    install_pointer(n)


def install_pointer(n):
    """Join the popover pointer to its edge *before* refraction.

    A compact cubic bump has zero slope at the tip and at both joins.
    Its analytic gradient turns the rim and the refracted image with it.
    The rectangular part of the panel retains its regular optical normals.
    """
    b, v = n.blocks, n.v
    x, y, i = arg('x'), arg('y'), arg('layer')
    direction = v('UI tip direction')
    a = v('UI normalized tip x')
    q = v('UI private q')
    t, d = v('UI tip base'), v('UI distance')
    inside = AND(NOT(eq(direction, 0)), eq(i, v('UI modal layer')))
    near = AND(lt(abs_(sub(x, v('UI tip x'))), 15),
               gt(mul(direction, sub(y, v('UI panel y'))), sub(div(v('UI panel h'), 2), 18)))
    # Extend the offscreen raster by a few rows on the pointing side.
    first = next(k for k in procs(n, n.definition(PRIVATE), 'data_setvariableto')
                 if b[k]['fields']['VARIABLE'][0] == 'UI first stroke')
    insert_before(n, first, [iff(AND(NOT(eq(direction, 0)), eq(v('UI raster pane'), v('UI modal layer'))), [
        n.set('UI tip rows', math('ceiling', div(11, q))),
        n.change('UI raster rows', v('UI tip rows')),
        iff(gt(direction, 0), [n.change('UI raster y', mul(v('UI tip rows'), q))])])])
    normal = next(k for k in procs(n, n.definition(SHADE), 'procedures_call')
                  if b[k]['mutation']['proccode'].startswith('UI continuous pane normal '))
    insert_before(n, b[normal]['parent'], [iff(inside, [
        n.set('UI tip gradient', 0), iff(near, [
            n.set('UI normalized tip x', div(sub(x, v('UI tip x')), 15)),
            n.set('UI tip base', sub(1, mul(a, a))),
            n.set('UI tip weight', clamp1(add(1, div(d, 18)))),
            n.set('UI tip height', mul(v('UI tip length'), mul(v('UI tip weight'), mul(t, t)))),
            n.set('UI tip gradient', mul(.4, mul(v('UI tip height'), a))),
            n.set('UI distance', sub(d, mul(v('UI tip height'), t)))])])])
    g = v('UI tip gradient')
    n.attach(normal, [iff(AND(inside, near), [
        n.set('UI tip length normal', math('sqrt', add(1, mul(g, g)))),
        n.set('UI normal x', div(g, v('UI tip length normal'))),
        n.set('UI normal y', div(direction, v('UI tip length normal')))])], b[normal]['next'])
    bands = next(k for k in procs(n, n.definition('LG render'), 'control_repeat')
                 if b[k]['inputs'].get('TIMES') == [1, [4, '45']])
    insert_before(n, bands, [iff(NOT(eq(direction, 0)), [
        n.change('strokeTop', 12), n.change('strokeBottom', -12)])])
