"""Ten pages of ordinary My Blocks in the green-flag loop."""
from .catalog import (ACTIONS, ALERT, API, CONTEXT, DATE, TIME, TREE, SEARCH, ENTRY, WELL, PALETTE,
                      PAGES, PANELS, POPOVER, POPUP, PULL, RING, SHEET, EDIT,
                      SPIN, STEPPER, TOOLS, WHEEL, SCROLL, GAUGE, COLLECTION, GROUP, SPLIT, READER, DEFAULT)
from .live_backdrop import BACKDROP
from .system_controls import API as SYSTEM, SLIDE
from .catalog_art import label
from .menu_layers import clamp1, insert_before, mix, procs, sprite_alpha
from .menu_timing import SOLVE
from .presentation import LIST_BOUNCE, START, SYNC, reset_navigation
from .shared_motion import RESPONSE
from .stable_pen import Node, arg, iff
from .ui_components import AND, NOT, OR, abs_, add, eq, gt, join, lt, math, mul, repeat, rnd, sub

SHOW = 'UI component library'
POSE = 'UI place page %s spare offset %s'
EVENTS = 'UI library actions'
CAPTION = 'UI library captions'
STARTUP = 'UI open library'
HOME = 'UI leave library'


def defaults(n):
    return [n.set('Library level', 6), n.set('Library scale', 2), n.set('Library format', 1),
            n.set('Library paper', 2), n.set('Library format name', 'PNG'), n.set('Library paper name', 'A4'),
            n.set('Library folder',5), n.set('Library filter',''), n.set('Library zoom',125),
            n.set('Library swatch',1), n.set('Library finish',1), n.set('Library color','#1866AC'),
            n.set('Library interval',1), n.set('Library clipboard',''),
            n.clear('Library notes'),n.add('Library notes','Design review'),n.add('Library notes','Lunch plans'),
            n.set('Library edit help','Tap or hold a note to edit it'), *appointment(n)]


def appointment(n):
    return [n.set('Library day',20261211), n.set('Library time',570), n.set('Library done',0),
            n.set('Library name','Design review'),n.set('Library tint','#26384F')]


def startup(n, studio):
    return [n.set('UI view', 1), n.set('System demo', 0),
            *([n.set('App running', 0), n.set('App flat', 0)] if studio else []),
            n.call('LG initialize'), n.set('Library open', 1),
            n.set('Library page', 1), n.set('Library slide', 1), n.set('Library source', 1),
            n.set('Library target', 1), n.set('Library phase', 1), n.set('Library velocity', 0),
            n.set('Library clock', Node('sensing_timer')), *defaults(n)]


def home(n, studio):
    return [n.set('UI view', 1), n.set('System demo', 0), n.call('LG initialize'),
            *([n.set('App running', 1), n.set('App flat', 0),
               iff(gt(n.length('App values'), 0), [*reset_navigation(n), n.call(SYNC)],
                   [n.call(START)])] if studio else [])]


def page_motion(n):
    """One spring irrespective of the distance between page numbers.

    A reverse preserves the position and velocity of both pages. If a
    third destination is selected mid-slide, retain only the last request
    and dispatch it as soon as the outgoing controls clear the stage.
    """
    v = n.v
    a, b, goal = v('Library source'), v('Library target'), v('Library page')
    t, speed, direction = v('Library phase'), v('Library velocity'), v('Library direction')
    return [n.set('Library now', Node('sensing_timer')),
            iff(NOT(eq(b,goal)), [
                iff(eq(a,goal), [
                    n.set('Library source',b),n.set('Library target',goal),
                    n.set('Library phase',sub(1,t)),n.set('Library velocity',sub(0,speed))], [
                    iff(gt(t,.96),[
                        n.set('Library source',b),n.set('Library target',goal),
                        n.set('Library phase',0),n.set('Library velocity',0)])])]),
            n.call(SOLVE,t,speed,1,.44,.23,sub(v('Library now'),v('Library clock'))),
            n.set('Library clock',v('Library now')),n.set('Library phase',v('UI spring p')),
            n.set('Library velocity',v('UI spring v')),
            n.set('Library direction',1),iff(lt(b,a),[n.set('Library direction',-1)]),
            iff(lt(t,.5),[n.set('Library slide',add(a,mul(direction,t)))],
                [n.set('Library slide',sub(b,mul(direction,sub(1,t))))]),
            # Keep the toolbar and page control available during the handoff.
            iff(AND(lt(t,.96),gt(v('UI pointer y'),-111)),[n.set('UI pointer x',500)])]


def place(n):
    v = n.v
    t, span = v('Library phase'), mul(480,v('Library direction'))
    return [n.set('Library bank',0),n.set('Library offset',650),
            iff(eq(arg('page'),v('Library target')),[
                n.set('Library offset',mul(span,sub(1,t))),
                iff(lt(t,.96),[n.set('Library bank',arg('spare offset'))])],[
                    iff(eq(arg('page'),v('Library source')),[
                        n.set('Library offset',mul(span,sub(0,t)))])])]


def layout(n):
    v = n.v
    bank, dest = v('Library bank'), v('Library page')
    shift = v('Library offset')
    level = v('Library level')
    mat = (1, '#26384F', 49, 0, 7, 2, .23, RESPONSE)

    def control(k, number, x, y, w, h, *args, tint=None):
        if k in PANELS:
            args = (*args[:-1], 1, args[-1])
        material = (1,tint,40,*mat[3:]) if tint is not None else mat
        # Match the launcher's default spring in the gallery, leaving
        # response and bounce as ordinary editable inputs on every call.
        if k in (TREE, SPLIT, POPUP, PULL, ACTIONS, SHEET, ALERT, CONTEXT, POPOVER):
            material = (*material[:-2], LIST_BOUNCE, RESPONSE)
        return n.call(API[k], add(number,bank), add(x, shift), y, w, h, *args, *material)

    # During a slide the incoming page occupies slots 9–12. Once the
    # outgoing page is off stage its slots are free for the usual examples.
    return [*page_motion(n),
            n.call(POSE,1,8),
            iff(lt(abs_(shift),460), [
                control(RING, 1, -116, 20, 140, 140, 'Complete', level, 10, '#63DFFF'),
                control(STEPPER, 2, 78, 53, 214, 52, 'Level', level, 0, 10, 1, 1, 0, 1),
                n.set('Library working', 1), n.set('Library task', 'In progress'),
                iff(eq(level, 10), [n.set('Library working', 0), n.set('Library task', 'Finished')]),
                control(SPIN, 3, 78, -14, 214, 52, v('Library task'), v('Library working'), 0)]),
            n.call(POSE,2,5),
            iff(lt(abs_(shift), 460), [
                iff(gt(shift, -234), [
                    control(WHEEL, 4, -105, 18, 162, 158, '1x|2x|3x|4x|5x', v('Library scale'), 1)]),
                control(POPUP, 5, 94, 52, 180, 50, 'PNG|JPEG|TIFF', v('Library format'), 204, 1),
                control(PULL, 6, 94, -16, 180, 50, 'Presets', 'For screen|For print|Original size', 204, 1)]),
            n.call(POSE,3,8),
            iff(lt(abs_(shift), 460), [
                control(ACTIONS, 1, -96, 53, 176, 52, 'Canvas', 'Background', 'Photo|Grid', 0, 206, 1),
                control(SHEET, 2, 96, 53, 176, 52, 'Paper size', 'Paper size',
                        'A5|A4|Letter|Legal', v('Library paper'), 402, 190, 316, 1),
                control(ALERT, 3, -96, -16, 176, 52, 'Reset', 'Reset settings?',
                        'This resets the examples.', 'Cancel|Reset', 2, 258, 1),
                iff(NOT(gt(shift, 246)), [
                    control(POPOVER, 4, 96, -16, 176, 52, 'Help', 'Paper size',
                            'Drag the handle to resize.', 'Got it', 234, 1)])]),
            n.call(POSE,4,5),
            iff(lt(abs_(shift),428),[
                control(SEARCH,5,0,85,304,44,'Search folders',v('Library filter'),348,40,1),
                control(TREE,6,0,-22,348,148,
                        'Studio|>Artwork|>>Posters|>>Sketches|>Layouts|Archive|>Drafts|>Notes',
                        v('Library folder'),'1',v('Library filter'),34,1)]),
            n.call(POSE,5,8),
            iff(lt(abs_(shift),460),[
                control(DATE,1,-117,57,194,48,v('Library day'),1,310,1),
                control(TIME,2,117,57,194,48,v('Library time'),5,0,282,1),
                n.set('Library event',v('Library name')),
                iff(eq(v('Library event'),''),[n.set('Library event','Untitled')]),
                n.set('Library tasks','Mark complete|Set to noon|Reset event'),
                iff(eq(v('Library done'),1),[n.set('Library event',join(v('Library event'),'  ✓')),
                                             n.set('Library tasks','Mark incomplete|Set to noon|Reset event')]),
                control(CONTEXT,3,0,-10,270,52,v('Library event'),v('Library tasks'),3,.40,208,1,
                        tint=v('Library tint'))]),
            n.call(POSE,6,5),
            iff(lt(abs_(shift),446),[
                control(ENTRY,4,0,67,304,46,'Event name',v('Library name'),348,26,1),
                control(WELL,5,0,5,304,48,'Glass tint',PALETTE,v('Library tint'),286,1),
                control(TOOLS,6,0,-60,208,46,'‹   View in Schedule',1,tint=v('Library tint'))]),
            n.call(POSE,7,8),
            n.set('Library camera',clamp1(sub(1,mul(abs_(shift),1/480)))),
            n.set('Library zoom id',add(3,bank)),
            iff(lt(abs_(shift),456),[
                iff(eq(bank,0),[
                    n.call(API[SCROLL],1,shift,0,480,360,mul(4.8,v('Library zoom')),
                           mul(3.6,v('Library zoom')),1,.23,RESPONSE)]),
                control(GAUGE,2,-116,23,146,146,'Zoom',v('Library zoom'),100,150,'%','#71E5FF'),
                n.call(SYSTEM[SLIDE],add(3,bank),add(78,shift),54,210,54,'Zoom',v('Library zoom'),100,150,1,1,'horizontal',1,*mat),
                control(POPUP,4,78,-16,210,48,'Photo|Grid',v('Background'),210,1)]),
            n.call(POSE,8,4),
            iff(lt(abs_(shift),450),[
                control(COLLECTION,5,-92,6,216,204,*DEFAULT[COLLECTION][5:8],v('Library swatch'),64,1),
                n.set('Library opacity',54),n.set('Library blur',7),
                iff(eq(v('Library finish'),2),[n.set('Library opacity',89),n.set('Library blur',1)]),
                iff(eq(v('Library finish'),3),[n.set('Library opacity',21),n.set('Library blur',12)]),
                n.call(API[GROUP],add(6,bank),add(118,shift),84,172,48,'Finish','Frosted|Clear|Smoked',v('Library finish'),
                       0,42,1,1,v('Library color'),v('Library opacity'),0,v('Library blur'),2,LIST_BOUNCE,RESPONSE)]),
            n.call(POSE,9,8),
            iff(lt(abs_(shift),450),[
                control(SPLIT,2,0,46,394,126,*DEFAULT[SPLIT][5:7],v('Library interval'),146,38,1),
                control(READER,3,0,-60,394,72,
                        'Drag up to read the routine|Choose a single task for your focus session.|Put distractions away and start the timer.|'
                        'When the interval ends, step away.|Get some water or take a short walk.|Repeat when you are ready.',24,.96,1)]),
            n.call(POSE,10,5),
            iff(lt(abs_(shift),435),[
                n.set('Library note',1),
                repeat(2, [
                    n.set('Library commands','Cut|Copy'),
                    iff(NOT(eq(v('Library clipboard'),'')), [n.set('Library commands','Cut|Copy|Paste')]),
                    n.set('Library selection',n.item('Library notes',v('Library note'))),
                    iff(eq(v('Library selection'),''),[
                        n.set('Library selection','Empty note'),n.set('Library commands','Paste')]),
                    iff(eq(v('UI modal'),add(3,v('Library note'))),
                        [n.set('Library commands',v('UI modal items'))]),
                    control(EDIT,add(3,v('Library note')),0,sub(144,mul(96,v('Library note'))),292,44,
                            v('Library selection'),v('Library commands'),.38,344,1),
                    n.change('Library note',1)])]),
            n.call(API[TOOLS], 7, -65, -136, 242, 48, '‹  Back|Home|Next  ›', 1, *mat),
            n.call(API[PAGES], 8, 151, -136, 170, 48, 10, dest, 'pointer', 1, *mat)]


def events(n, studio):
    v = n.v
    i, value, action = v('UI source'), v('UI path'), v('UI action')
    k = n.item('UI kind', i)
    page = v('Library page')
    pan, auto = v('Library view'), v('Library drift')
    def offset(axis, span, rate):
        return mix(mul(pan,n.item('UI scroll '+axis,1)),
                   mul(span,math('sin',mul(rate,v('Library now')))), auto)
    return [iff(eq(v('UI fired'), 1), [
        iff(eq(k, PAGES), [n.set('Library page', value)]),
        iff(eq(k, TOOLS), [
            iff(eq(value, 2), [n.set('Library request', -1)], [
                n.change('Library page', sub(value, 2)), iff(gt(page, 10), [n.set('Library page', 1)]),
                iff(lt(page, 1), [n.set('Library page', 10)])])]),
        iff(eq(k,EDIT), [
            n.set('Library note',sub(i,3)),
            iff(eq(action,'Paste'),[
                n.replace('Library notes',v('Library note'),v('Library clipboard')),
                n.set('Library edit help','Pasted into this note')],[
                n.set('Library clipboard',n.item('Library notes',v('Library note'))),
                n.set('Library edit help','Copied in Scratch'),
                iff(eq(action,'Cut'),[n.replace('Library notes',v('Library note'),''),
                                     n.set('Library edit help','Cut to the Scratch clipboard')])])]),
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
        iff(eq(k, SLIDE),[n.set('Library zoom',value)]),
        iff(eq(k, COLLECTION),[n.set('Library swatch',value),
             n.set('Library color',n.item('UI choice labels',add(n.item('UI medium',i),value)))]),
        iff(AND(eq(k,GROUP),gt(n.item('UI part',i),0)),[n.set('Library finish',value)]),
        iff(eq(k,SPLIT),[n.set('Library interval',value)]),
        iff(AND(eq(k, POPUP),eq(i,5)), [n.set('Library format', value), n.set('Library format name', action)]),
        iff(eq(k, PULL), [
            n.set('Library scale', 1),
            iff(eq(value, 1), [n.set('Library format', 2), n.set('Library format name', 'JPEG')]),
            iff(eq(value, 2), [n.set('Library scale', 3), n.set('Library format', 3),
                               n.set('Library format name', 'TIFF')])]),
        iff(eq(k, SHEET), [n.set('Library paper', value), n.set('Library paper name', action)]),
        iff(OR(eq(k, ACTIONS),AND(eq(k,POPUP),NOT(eq(i,5)))), [n.set('Background', value),
                             *([n.replace('App values', 4, value)] if studio else [])]),
        iff(AND(eq(k, ALERT), eq(value, 2)), defaults(n))]),
        # Animate the content even when the topmost lens owns the pointer.
        # A new manual pan or zoom takes over from the current pose.
        iff(AND(eq(page,7),AND(eq(v('UI edge'),1),OR(eq(v('UI pressed id'),1),
                    eq(v('UI pressed id'),3)))),[n.set('Library moving',0)]),
        n.set('Library previous view',add(pan,auto)),
        n.set('Library view',v('Library camera')),
        n.call(SOLVE,auto,v('Library drift speed'),v('Library moving'),.8,0,v('UI motion dt')),
        n.set('Library drift',clamp1(v('UI spring p'))),n.set('Library drift speed',v('UI spring v')),
        # On departure release this transform once, then yield to Backdrop.
        iff(gt(add(add(pan,auto),v('Library previous view')),0), [
            n.call(BACKDROP,offset('x',78,43),offset('y',54,61),
                   add(100,mix(mul(50,mul(pan,clamp1(n.item('UI indicator',v('Library zoom id'))))),36,auto)))])]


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
            iff(gt(p,6.5), [n.set('Library title','Backdrop'),n.set('Library message','Drag to pan   •   A for motion')]),
            iff(gt(p,7.5), [n.set('Library title','Swatches'),n.set('Library message','')]),
            iff(gt(p,8.5), [n.set('Library title','Intervals')]),
            iff(gt(p,9.5), [n.set('Library title','Edit'),n.set('Library message',v('Library edit help'))]),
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
    n.declare(POSE,('page','spare offset'))
    n.define(POSE,place(n),(9000,84200))
    for proc in (SHOW, EVENTS, CAPTION, STARTUP, HOME):
        n.declare(proc, ())
    for j, (proc, body) in enumerate([(SHOW, layout(n)), (EVENTS, events(n, studio)), (CAPTION, captions(n)),
                                      (STARTUP, startup(n, studio)), (HOME, home(n, studio))]):
        n.define(proc, body, (9000, 49000 + j * 7200))

    def append(name, nodes):
        n.attach(n.sequence(n.definition(name))[-1], nodes, None)

    append('UI reset', [n.set('Library '+key,0) for key in ('request','open','view','moving','drift','drift speed')])
    main = next(k for k, z in b.items() if isinstance(z, dict) and z['opcode'] == 'procedures_call'
                and z['mutation']['proccode'] == 'UI begin')
    inp = b[b[main]['next']]['next']
    assert b[inp]['mutation']['proccode'] == 'UI input'
    # The flag owns rendering. The U hat simply resets the same slots.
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
    n.hat('animate backdrop',Node('event_whenkeypressed',fields={'KEY_OPTION':['a',None]}),
          [iff(on,[n.set('Library moving',sub(1,v('Library moving')))])],48,6060)
