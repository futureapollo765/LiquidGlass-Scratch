"""Glass control artwork. Positions and masks refer to the same stage coordinates as input."""
from .catalog import (INDICATORS, PARTS, PICKERS, PAGES, POPUP, PULL, SEARCH, TREE, ENTRY, WELL, DATE, TIME, CONTEXT,
                      RING, SHEET, SPIN, STEPPER, TOOLS, WHEEL, bound, choice, space)
from .menu_layers import COVER, clamp1, count, insert_before, mix, sprite_alpha
from .presentation import TITLE
from .stable_pen import Node, arg, go, iff, transparency
from .system_controls import LINE, TEXT, slot_ops
from .ui_labels import costume, costume_info
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, gt, join, length, lt,
                            math, maximum, minimum, mul, repeat, rnd, sub)

ARC = 'UI arc x %s y %s radius %s amount %s color %s'
WHITE = 0xF6FAFF


def install_edge_clip(n):
    """Scratch fences a sprite's position even when the sprite is hidden.

    Use the existing clipped ink sampler for letters straddling a stage edge.
    Elsewhere keep the normal stamp or path. For Pen strokes, use the large
    backdrop costume so the pen center can cross the visible boundary.
    """
    from .body_ink import DRAW
    from .ink_opacity import MASK
    b, v = n.blocks, n.v
    x, y = abs_(v('UI letter world x')), abs_(v('UI letter world y'))
    near = OR(gt(x, 223), gt(y, 163))
    visible = AND(lt(x, 273), lt(y, 213))
    d = n.definition(DRAW)
    old = b[d]['next']
    branch = n.emit(iff(AND(near, gt(n.item('UI widget', v('UI art id')), 0)), [
        iff(visible, [n.set('UI path index', costume_info('number')), n.call(MASK)])], []), d)
    b[d]['next'] = branch
    b[branch]['inputs']['SUBSTACK2'] = [2, old]
    b[old]['parent'] = branch
    first = b[n.definition(LINE)]['next']
    insert_before(n, first, [iff(OR(gt(add(abs_(arg('x')), div(arg('width'), 2)), 232),
                                     gt(add(abs_(arg('y')), div(arg('height'), 2)), 172)),
                                 [costume('Reference photo')])])


def label(n, string, x, y, width, scale=1, align='center'):
    return n.call(TITLE, string, x, y, width, scale, align)


def arc(n):
    x, y, r, amount, c = map(arg, ('x', 'y', 'radius', 'amount', 'color'))
    a = n.v('UI dial angle')
    dx, dy = add(x, mul(r, math('sin', a))), add(y, mul(r, math('cos', a)))
    # A new sheet can cross just part of a dial. Mask short arc segments
    # individually. The normal path needs no per-segment cover calculation.
    def mask():
        return iff(gt(count(n), 0), [n.call(COVER, dx, dy, add(1, mul(.08, r))),
                                      transparency(mul(100, n.v('UI front cover')))])
    return [iff(gt(amount, 0), [
        Node('pen_penUp'), costume('Reference photo'), Node('pen_setPenColorToColor', {'COLOR': c}),
        Node('pen_setPenSizeTo', {'SIZE': maximum(2, mul(.102, r))}), transparency(0),
        go(x, add(y, r)), n.set('UI dial angle', 0), mask(), Node('pen_penDown'),
        n.set('UI dial steps', math('ceiling', mul(84, amount))),
        repeat(n.v('UI dial steps'), [
            n.change('UI dial angle', div(mul(amount, 360), n.v('UI dial steps'))),
            mask(), go(dx, dy)]),
        Node('pen_penUp'), transparency(0)])]


def indicators(n):
    v = n.v
    i = arg('slot')
    get, _ = slot_ops(n, i)
    x, y, w, h = space(n, i)
    small = minimum(h, w)
    cx, a = v('UI dial x'), v('UI dial angle')
    p, radius = v('UI arc amount'), v('UI dial radius')
    separate = AND(gt(length(get('label')), 0), gt(w, 90))
    def point(dist):
        return go(add(cx, mul(dist, math('sin', a))), add(y, mul(dist, math('cos', a))))
    spinner = [n.set('UI dial x', x), iff(separate, [
        n.change('UI dial x', sub(24, div(w, 2))),
        label(n, get('label'), add(x, 13), y, sub(w, 54), .94)]),
        Node('pen_penUp'), costume('Reference photo'), Node('pen_setPenColorToColor', {'COLOR': WHITE}),
        Node('pen_setPenSizeTo', {'SIZE': 2.6}), n.set('UI dial angle', mul(30, get('indicator'))),
        n.set('UI spoke alpha', 0), repeat(12, [
            point(5.8), transparency(100), Node('pen_penDown'),
            iff(gt(count(n), 0), [
                n.call(COVER, add(cx, mul(7.65, math('sin', a))), add(y, mul(7.65, math('cos', a))), 3),
                transparency(mix(v('UI spoke alpha'), 100, v('UI front cover')))],
                [transparency(v('UI spoke alpha'))]),
            point(9.5), Node('pen_penUp'), n.change('UI dial angle', -30),
            n.change('UI spoke alpha', 7.35)]), transparency(0)]
    ring = [n.set('UI dial radius', mul(.385, small)),
            n.set('UI arc amount', clamp1(get('indicator'))),
            n.call(ARC, x, y, radius, 1, 0x536780),
            n.call(ARC, x, y, radius, p, get('accent')),
            n.set('UI dial y', y), iff(AND(gt(length(get('label')), 0), gt(small, 83)), [
                n.change('UI dial y', 8), label(n, get('label'), x, sub(y, 11), mul(1.48, radius), .73)]),
            label(n, join(rnd(mul(100, p)), '%'), x, v('UI dial y'), mul(1.65, radius),
                  minimum(1.22, div(small, 73)))]
    return [iff(eq(get('kind'), SPIN), spinner, ring)]


def parts(n):
    v = n.v
    i = arg('slot')
    get, _ = slot_ops(n, i)
    x, y, w, h = space(n, i)
    lift = v('UI focus lift')
    j, pos, span = v('UI option number'), v('UI option x'), v('UI partition')
    hot = v('UI raised part')
    half = minimum(46, div(w, 2))
    split = sub(sub(add(x, div(w, 2)), half), 2.5)
    left = sub(x, div(w, 2))
    def focus(test):
        return [n.set('UI raised part', 0), iff(test, [
            n.set('UI raised part', lift),
            n.call(LINE, pos, y, sub(span, 5), sub(h, 10), WHITE, sub(100, mul(22, hot)))])]
    disabled = AND(eq(get('wrap'), 0), OR(AND(eq(j, -1), eq(get('value'), get('minimum'))),
                                           AND(eq(j, 1), eq(get('value'), get('maximum')))))
    stepper = [
        n.set('UI partition', half),
        iff(gt(w, 144), [
            label(n, join(get('label'), join('  ', get('value'))), add(left, 16), y, sub(w, 120), .96, 'left')]),
        n.call(LINE, split, y, 1.1, minimum(21, sub(h, 20)), WHITE, 66), n.set('UI option number', -1),
        repeat(2, [n.set('UI option x', add(split, mul(j, div(half, 2)))),
                   *focus(eq(j, get('part'))),
                   n.set('UI tool alpha', 0), iff(disabled, [n.set('UI tool alpha', 68)]),
                   n.set('UI arm', add(13, mul(hot, 3))),
                   n.call(LINE, pos, y, v('UI arm'), 2, WHITE, v('UI tool alpha')),
                   iff(eq(j, 1), [n.call(LINE, pos, y, 2, v('UI arm'), WHITE, v('UI tool alpha'))]),
                   n.change('UI option number', 2)])]
    tools = [n.set('UI partition', div(sub(w, 5), maximum(1, get('choices')))),
             n.set('UI option number', 1), repeat(get('choices'), [
                 n.set('UI option x', add(add(left, 2.5), mul(span, sub(j, .5)))),
                 *focus(eq(j, get('part'))),
                 label(n, choice(n, get, j), pos, y, sub(span, 10), add(.92, mul(.085, hot))),
                 n.change('UI option number', 1)])]
    sharing = AND(eq(v('UI modal'), i), AND(gt(v('UI modal layer'), 0), eq(v('UI shared title'), 1)))
    source = [n.set('UI face title', get('label')), n.set('UI face offset', 0),
              n.set('UI ink scale x', n.item('scaleX', i)), n.set('UI ink scale y', n.item('scaleY', i)),
              iff(OR(eq(get('kind'), POPUP), eq(get('kind'), PULL)), [
                  n.set('UI face offset', 10),
                  iff(eq(get('kind'), POPUP), [
                      n.set('UI face title', choice(n, get, get('value'))),
                      n.call('UI symbol %s x %s y %s', 'up', sub(add(x, div(w, 2)), 20), add(y, 4)),
                      n.set('UI arrow y', sub(y, 4))], [n.set('UI arrow y', y)]),
                  n.call('UI symbol %s x %s y %s', 'down', sub(add(x, div(w, 2)), 20), v('UI arrow y'))]),
              # A detached sheet can leave its source visible. Restore that
              # dimmed caption only after the title has reached the sheet.
              iff(sharing, [
                  n.set('UI return label', 0),
                  iff(eq(get('kind'), SHEET), [
                      n.set('UI return label', clamp1(mul(4, sub(v('UI opening'), .75))))]),
                  *sprite_alpha(n, mul(v('UI ink strength'), v('UI return label')))]),
              iff(gt(v('UI ink opacity'), .002), [
                  n.call(TEXT, v('UI face title'), sub(x, v('UI face offset')), y,
                         sub(sub(w, 24), mul(2, v('UI face offset'))), 'center')]),
              n.set('UI ink scale x', 1), n.set('UI ink scale y', 1)]
    return [iff(eq(get('kind'), STEPPER), stepper, [iff(eq(get('kind'), TOOLS), tools, source)])]


def pickers(n):
    i = arg('slot')
    v = n.v
    get, _ = slot_ops(n, i)
    x, y, w, h = space(n, i)
    j, pitch, d = v('UI option number'), v('UI partition'), v('UI row distance')
    live = v('UI ink strength')
    index = add(get('window'), j)
    size = v('UI dot size')
    def dot_x(t):
        return add(x, mul(pitch, sub(t, div(add(get('section'), 1), 2))))
    dots = [n.set('UI partition', minimum(18, div(sub(w, 12), maximum(1, get('section'))))),
            n.set('UI option number', 1), repeat(get('section'), [
                n.set('UI dot size', minimum(6.8, mul(.6, pitch))),
                iff(OR(AND(gt(get('window'), 0), lt(j, 3)),
                       AND(lt(add(get('window'), get('section')), get('maximum')), gt(j, 7))),
                    [n.set('UI dot size', mul(size, .67)),
                     iff(OR(eq(j, 1), eq(j, 9)), [n.set('UI dot size', mul(.6, size))])]),
                iff(eq(index, get('part')), [n.change('UI dot size', mul(3, v('UI focus lift')))]),
                n.call(LINE, dot_x(j), y, size, size, WHITE, 65), n.change('UI option number', 1)]),
            n.set('UI dot size', minimum(8.4, mul(.8, pitch))),
            n.call(LINE, dot_x(bound(sub(get('indicator'), get('window')), 1, get('section'))),
                   y, size, size, WHITE, 0)]
    # A fixed center band and a curved projection of five rows. Fade near
    # the rim so a row enters/exits without a clipped first or last glyph.
    wheel = [n.set('UI partition', div(h, 5)),
             n.call(LINE, x, y, sub(w, 12), pitch, WHITE, sub(83, mul(6, v('UI focus lift')))),
             n.set('UI option number', sub(rnd(get('indicator')), 2)),
             repeat(5, [
                 n.set('UI row distance', sub(j, get('indicator'))),
                 iff(AND(AND(gt(j, 0), NOT(gt(j, get('choices')))), lt(abs_(d), 2.42)), [
                     n.set('UI row scale', sub(1.03, mul(.145, abs_(d)))),
                     iff(eq(j, get('part')), [n.change('UI row scale', mul(.06, v('UI focus lift')))]),
                     *sprite_alpha(n, mul(live, clamp1(sub(1.1, mul(.46, abs_(d)))))),
                     label(n, choice(n, get, j), x, sub(y, mul(mul(pitch, 2), math('sin', mul(30, d)))),
                           sub(w, 20), v('UI row scale'))]),
                 n.change('UI option number', 1)])]
    return [iff(eq(get('kind'), PAGES), dots, wheel)]


def paint(n):
    from .catalog_fields import FIELD, ROWS
    from .catalog_color import FACE
    i = arg('slot')
    get, _ = slot_ops(n, i)
    k = get('kind')
    v=n.v
    # Fade the label as one unit before a larger panel cuts it in two.
    # The time field transfers its title to the panel and the context menu
    # keeps its source visible as a preview.
    cover=AND(lt(abs_(sub(v('UI panel x'),n.item('x',i))),add(div(v('UI panel w'),2),mul(.24,n.item('w',i)))),
              lt(abs_(sub(v('UI panel y'),n.item('y',i))),div(add(v('UI panel h'),n.item('h',i)),2)))
    overlay=OR(eq(v('UI modal kind'),DATE),OR(eq(v('UI modal kind'),TIME),eq(v('UI modal kind'),WELL)))
    return [n.set('UI draw layer', 0), n.call('UI artwork face %s', 'background'),
            n.set('UI focus lift', clamp1(get('lift'))), n.set('UI ink strength', 1),
            iff(AND(eq(get('enabled'), 0), NOT(OR(eq(k, RING), eq(k, SPIN)))), [n.set('UI ink strength', .44)]),
            iff(gt(n.v('UI modal layer'), 0), [
                n.set('UI ink strength', mul(n.v('UI ink strength'), sub(1, mul(.34, n.v('UI opening'))))),
                iff(AND(overlay,AND(cover,NOT(OR(eq(k,PAGES),eq(k,TOOLS))))),[n.set('UI ink strength',mul(v('UI ink strength'),
                                                                  clamp1(sub(1,mul(v('UI opening'),3))))) ]),
                iff(AND(eq(k,CONTEXT),eq(v('UI modal'),i)),[n.set('UI ink strength',1)])]),
            *sprite_alpha(n, n.v('UI ink strength')),
            iff(gt(n.v('UI ink strength'), .002), [
                iff(OR(eq(k, SEARCH),eq(k,ENTRY)), [n.call(FIELD,i)], [
                    iff(eq(k, TREE), [n.call(ROWS,i)], [
                        iff(OR(eq(k, PAGES), eq(k, WHEEL)), [n.call(PICKERS, i)],
                            [iff(OR(eq(k, SPIN), eq(k, RING)), [n.call(INDICATORS, i)],
                                 [iff(eq(k,WELL),[n.call(FACE,i)],[n.call(PARTS,i)])])])])])]),
            *sprite_alpha(n, 1)]
