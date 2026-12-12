"""Six working pages of ordinary My Blocks in the green-flag loop."""
from .catalog import (ACTIONS, ALERT, API, CONTEXT, DATE, TIME, TREE, SEARCH, ENTRY, WELL, PALETTE,
                      PAGES, PANELS, POPOVER, POPUP, PULL, RING, SHEET,
                      SPIN, STEPPER, TOOLS, WHEEL)
from .catalog_art import label
from .menu_layers import clamp1, insert_before, procs, sprite_alpha
from .menu_timing import SOLVE
from .presentation import START, SYNC, reset_navigation
from .shared_motion import RESPONSE
from .stable_pen import Node, iff
from .ui_components import AND, NOT, abs_, add, eq, gt, join, lt, mul, rnd, sub

SHOW = 'UI component library'
EVENTS = 'UI library actions'
CAPTION = 'UI library captions'
STARTUP = 'UI open library'
HOME = 'UI leave library'


def defaults(n):
    return [n.set('Library level', 6), n.set('Library scale', 2), n.set('Library format', 1),
            n.set('Library paper', 2), n.set('Library format name', 'PNG'), n.set('Library paper name', 'A4'),
            n.set('Library folder',5), n.set('Library filter',''), *appointment(n)]


def appointment(n):
    return [n.set('Library day',20261211), n.set('Library time',570), n.set('Library done',0),
            n.set('Library name','Design review'),n.set('Library tint','#26384F')]


def startup(n, studio):
    return [n.set('UI view', 1), n.set('System demo', 0),
            *([n.set('App running', 0), n.set('App flat', 0)] if studio else []),
            n.call('LG initialize'), n.set('Library open', 1),
            n.set('Library page', 1), n.set('Library slide', 1), n.set('Library velocity', 0),
            n.set('Library clock', Node('sensing_timer')), *defaults(n)]


def home(n, studio):
    return [n.set('UI view', 1), n.set('System demo', 0), n.call('LG initialize'),
            *([n.set('App running', 1), n.set('App flat', 0),
               iff(gt(n.length('App values'), 0), [*reset_navigation(n), n.call(SYNC)],
                   [n.call(START)])] if studio else [])]


def layout(n):
    v = n.v
    phase, dest = v('Library slide'), v('Library page')
    shift = v('Library offset')
    level = v('Library level')
    mat = (1, '#26384F', 49, 0, 7, 2, .23, RESPONSE)

    def control(k, number, x, y, w, h, *args, tint=None):
        if k in PANELS:
            args = (*args[:-1], 1, args[-1])
        material = (1,tint,40,*mat[3:]) if tint is not None else mat
        return n.call(API[k], number, add(x, shift), y, w, h, *args, *material)

    return [n.set('Library now', Node('sensing_timer')),
            n.call(SOLVE, phase, v('Library velocity'), dest, .44, .23, sub(v('Library now'), v('Library clock'))),
            n.set('Library clock', v('Library now')), n.set('Library slide', v('UI spring p')),
            n.set('Library velocity', v('UI spring v')),
            n.set('Library offset', mul(480, sub(1, phase))),
            iff(gt(shift, -460), [
                control(RING, 1, -116, 20, 140, 140, 'Complete', level, 10, '#63DFFF'),
                control(STEPPER, 2, 78, 53, 214, 52, 'Level', level, 0, 10, 1, 1, 0, 1),
                n.set('Library working', 1), n.set('Library task', 'In progress'),
                iff(eq(level, 10), [n.set('Library working', 0), n.set('Library task', 'Finished')]),
                control(SPIN, 3, 78, -14, 214, 52, v('Library task'), v('Library working'), 0)]),
            n.change('Library offset', 480),
            iff(lt(abs_(shift), 460), [
                iff(gt(shift, -234), [
                    control(WHEEL, 4, -105, 18, 162, 158, '1x|2x|3x|4x|5x', v('Library scale'), 1)]),
                control(POPUP, 5, 94, 52, 180, 50, 'PNG|JPEG|TIFF', v('Library format'), 204, 1),
                control(PULL, 6, 94, -16, 180, 50, 'Presets', 'For screen|For print|Original size', 204, 1)]),
            n.change('Library offset', 480),
            iff(lt(abs_(shift), 460), [
                control(ACTIONS, 1, -96, 53, 176, 52, 'Canvas', 'Background', 'Photo|Grid', 0, 206, 1),
                control(SHEET, 2, 96, 53, 176, 52, 'Paper size', 'Paper size',
                        'A5|A4|Letter|Legal', v('Library paper'), 402, 190, 316, 1),
                control(ALERT, 3, -96, -16, 176, 52, 'Reset', 'Reset settings?',
                        'This resets the examples.', 'Cancel|Reset', 2, 258, 1),
                iff(NOT(gt(shift, 246)), [
                    control(POPOVER, 4, 96, -16, 176, 52, 'Help', 'Paper size',
                            'Drag the handle to resize.', 'Got it', 234, 1)])]),
            n.change('Library offset',480),
            iff(lt(abs_(shift),428),[
                control(SEARCH,5,0,85,304,44,'Search folders',v('Library filter'),348,40,1),
                control(TREE,6,0,-22,348,148,
                        'Studio|>Artwork|>>Posters|>>Sketches|>Layouts|Archive|>Drafts|>Notes',
                        v('Library folder'),'1',v('Library filter'),34,1)]),
            n.change('Library offset',480),
            iff(lt(abs_(shift),460),[
                control(DATE,1,-94,57,174,48,v('Library day'),1,310,1),
                control(TIME,2,94,57,174,48,v('Library time'),5,0,282,1),
                n.set('Library event',v('Library name')),
                iff(eq(v('Library event'),''),[n.set('Library event','Untitled')]),
                n.set('Library tasks','Mark complete|Set to noon|Reset event'),
                iff(eq(v('Library done'),1),[n.set('Library event',join(v('Library event'),'  ✓')),
                                             n.set('Library tasks','Mark incomplete|Set to noon|Reset event')]),
                control(CONTEXT,3,0,-10,270,52,v('Library event'),v('Library tasks'),3,.40,208,1,
                        tint=v('Library tint'))]),
            n.change('Library offset',480),
            iff(lt(shift,446),[
                control(ENTRY,4,0,67,304,46,'Event name',v('Library name'),348,26,1),
                control(WELL,5,0,5,304,48,'Glass tint',PALETTE,v('Library tint'),286,1),
                control(TOOLS,6,0,-60,208,46,'‹   View in Schedule',1,tint=v('Library tint'))]),
            n.call(API[TOOLS], 7, -65, -136, 242, 48, '‹  Back|Home|Next  ›', 1, *mat),
            n.call(API[PAGES], 8, 127, -136, 120, 48, 6, dest, 'pointer', 1, *mat)]


def events(n, studio):
    v = n.v
    i, value, action = v('UI source'), v('UI path'), v('UI action')
    k = n.item('UI kind', i)
    page = v('Library page')
    return [iff(eq(v('UI fired'), 1), [
        iff(eq(k, PAGES), [n.set('Library page', value)]),
        iff(eq(k, TOOLS), [
            iff(eq(value, 2), [n.set('Library request', -1)], [
                n.change('Library page', sub(value, 2)), iff(gt(page, 6), [n.set('Library page', 1)]),
                iff(lt(page, 1), [n.set('Library page', 6)])])]),
        iff(eq(k,ENTRY),[n.set('Library name',value)]),
        iff(eq(k,WELL),[n.set('Library tint',value)]),
        iff(eq(k, SEARCH), [n.set('Library filter',value)]),
        iff(eq(k, TREE), [n.set('Library folder',value)]),
        iff(eq(k, DATE), [n.set('Library day',value)]),
        iff(eq(k, TIME), [n.set('Library time',value)]),
        iff(eq(k, CONTEXT), [
            iff(lt(value,2),[n.set('Library done',sub(1,v('Library done')))]),
            iff(eq(value,2),[n.set('Library time',720)]),iff(eq(value,3),appointment(n))]),
        iff(eq(k, STEPPER), [n.set('Library level', value)]),
        iff(eq(k, WHEEL), [n.set('Library scale', value)]),
        iff(eq(k, POPUP), [n.set('Library format', value), n.set('Library format name', action)]),
        iff(eq(k, PULL), [
            n.set('Library scale', 1),
            iff(eq(value, 1), [n.set('Library format', 2), n.set('Library format name', 'JPEG')]),
            iff(eq(value, 2), [n.set('Library scale', 3), n.set('Library format', 3),
                               n.set('Library format name', 'TIFF')])]),
        iff(eq(k, SHEET), [n.set('Library paper', value), n.set('Library paper name', action)]),
        iff(eq(k, ACTIONS), [n.set('Background', value),
                             *([n.replace('App values', 4, value)] if studio else [])]),
        iff(AND(eq(k, ALERT), eq(value, 2)), defaults(n))])]


def captions(n):
    v = n.v
    p = v('Library slide')
    return [n.set('Library title', 'Progress'), n.set('Library message', 'Hold + or − to change the level'),
            iff(gt(p, 1.5), [
                n.set('Library title', 'Selection'),
                n.set('Library message', join('Export at ', join(v('Library scale'),
                    join('x   •   ', v('Library format name')))))]),
            iff(gt(p, 2.5), [n.set('Library title', 'Presentation'),
                              n.set('Library message', join('Paper size   •   ', v('Library paper name')))]),
            iff(gt(p, 3.5), [n.set('Library title','Browse'),n.set('Library message','')]),
            iff(gt(p, 4.5), [n.set('Library title','Schedule'),
                              n.set('Library message','Tap to check off   •   Hold for actions')]),
            iff(gt(p,5.5), [n.set('Library title','Customize'),n.set('Library message','')]),
            n.set('UI draw layer', 0),
            n.set('Library caption alpha', clamp1(sub(1, mul(2, abs_(sub(p, rnd(p))))))),
            n.set('Library heading alpha', v('Library caption alpha')),
            iff(gt(v('UI modal layer'), 0), [
                iff(gt(p,4.5),[n.set('Library caption alpha',mul(v('Library caption alpha'),
                                    clamp1(sub(1,mul(3,v('UI opening'))))))]),
                n.set('Library heading alpha', mul(v('Library heading alpha'),
                       clamp1(mul(.047, sub(122, v('UI panel top'))))))]),
            *sprite_alpha(n, v('Library heading alpha')),
            label(n, v('Library title'), 0, 135, 398, 1.58),
            *sprite_alpha(n, v('Library caption alpha')),
            label(n, v('Library message'), 0, -82, 396, .87),
            *sprite_alpha(n, 1)]


def install(n, studio):
    v, b = n.v, n.blocks
    on = eq(v('Library open'), 1)
    for proc in (SHOW, EVENTS, CAPTION, STARTUP, HOME):
        n.declare(proc, ())
    for j, (proc, body) in enumerate([(SHOW, layout(n)), (EVENTS, events(n, studio)), (CAPTION, captions(n)),
                                      (STARTUP, startup(n, studio)), (HOME, home(n, studio))]):
        n.define(proc, body, (9000, 49000 + j * 7200))

    def append(name, nodes):
        n.attach(n.sequence(n.definition(name))[-1], nodes, None)

    append('UI reset', [n.set('Library request', 0), n.set('Library open', 0)])
    main = next(k for k, z in b.items() if isinstance(z, dict) and z['opcode'] == 'procedures_call'
                and z['mutation']['proccode'] == 'UI begin')
    inp = b[b[main]['next']]['next']
    assert b[inp]['mutation']['proccode'] == 'UI input'
    # The flag owns rendering. The U hat simply resets the same eight slots.
    def wrap(parent, code):
        old = b[parent]['next']
        tail = b[old]['next']
        new = n.emit(iff(on, [n.call(code)], []), parent)
        b[parent]['next'] = new
        b[new]['next'] = tail
        b[tail]['parent'] = new
        b[new]['inputs']['SUBSTACK2'] = [2, old]
        b[old]['parent'] = new
        b[old]['next'] = None
    wrap(main, SHOW)
    wrap(inp, EVENTS)
    insert_before(n, main, [iff(eq(v('Library request'), -1), [n.call(HOME)]),
                            *([iff(AND(eq(v('Library request'), 1), eq(v('App popup'), 0)),
                                   [n.call(STARTUP)])] if studio else [])])
    front = next(k for k in procs(n, n.definition('UI foreground'), 'procedures_call')
                 if b[k]['mutation']['proccode'] == 'UI paint floating menus')
    insert_before(n, front, [iff(on, [n.call(CAPTION)])])
    # The page heading is outside the bounds of the glass slots. Include
    # those bands in the existing background repair, even while switching.
    bands = next(k for k in procs(n, n.definition('LG render'), 'control_repeat')
                 if b[k]['inputs'].get('TIMES') == [1, [4, '45']])
    insert_before(n, bands, [iff(on, [n.set('strokeTop', 180), n.set('strokeBottom', -180)])])
    append('UI foreground signature', [iff(on, [
        n.set('preparedScene', join(v('preparedScene'), join('/', v(key))))
        for key in ('Library slide', 'Library scale', 'Library format name', 'Library paper name')])])
    flag = main
    while b[flag]['parent']:
        flag = b[flag]['parent']
    for comment in n.target['comments'].values():
        if comment.get('blockId') == flag:
            comment['text'] = ('U opens the component library. Edit the calls in UI component library. '
                               'The dots and toolbar switch pages. ' + comment['text'])
            comment['height'] += 80
    n.hat('library', Node('event_whenkeypressed', fields={'KEY_OPTION': ['u', None]}),
          [iff(on, [n.call(HOME)], [n.call(STARTUP)])], 48, 5600)
