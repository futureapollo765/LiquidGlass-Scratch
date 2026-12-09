"""Draw the legacy E controls in the Pen frame so their thumbs can animate."""
from .menu_layers import ghost, insert_before, procs
from .menu_timing import SOLVE
from .presentation import PANEL, TITLE, SYNC
from .shared_motion import RESPONSE, TRACK
from .stable_pen import Node, arg, iff
from .system_controls import LINE
from .ui_components import (AND, NOT, OR, UIProgram, abs_, add, div, eq, gt, join, lt,
                            mouse, mul, mx, my, repeat, rnd, sub)

STEP = 'Track effect sliders x %s y %s pressed %s'
DRAW = 'Draw effect sliders'
# Public variable, minimum, maximum, whether the value is integral, Settings index.
BINDINGS = (
    ('Reflection', 0, 1, False, 8), ('Distortion', -3, 3, False, 7),
    ('Edge', 0, 6, False, 11), ('Highlight', 0, 3, False, 12),
    ('Light', -180, 180, True, 13), ('Join', 0, 60, True, 14),
    ('Pull', 0, 2, False, 15), ('Quality', 1, 4, True, 5),
)
LEFT, WIDTH, FIRST, PITCH = 73, 145, 99, 29
POS, VEL, VALUES = 'Effect position', 'Effect velocity', 'Effect values'


def track(n):
    v = n.v
    i = v('Effect row')
    held = eq(arg('pressed'), 1)
    hit = v('Effect owner')
    # Capture the full panel, including its padding. A drag that started on
    # the stage keeps ownership when it crosses the overlay.
    capture = AND(AND(gt(arg('x'),57),lt(arg('x'),233)),AND(gt(arg('y'),-118),lt(arg('y'),120)))
    first = NOT(eq(n.length(POS),len(BINDINGS)))
    normal = div(sub(n.item(VALUES,i),n.item('Effect minimum',i)),n.item('Effect span',i))
    # Native monitors bind directly to numbers. Keep the same values and
    # ranges while the drawn position can travel independently of the value.
    down = [
        n.set('Effect owner',-1),n.set('Effect press x',arg('x')),
        iff(AND(gt(arg('x'),LEFT-8),lt(arg('x'),LEFT+WIDTH+8)),[
            n.set('Effect owner',add(1,rnd(div(sub(FIRST+4,arg('y')),PITCH)))),
            *n.clip('Effect owner',1,len(BINDINGS)),
            n.set('Effect grab dx',0),
            n.set('Effect thumb x',add(LEFT,mul(WIDTH,n.item(POS,hit)))),
            iff(lt(abs_(sub(arg('x'),v('Effect thumb x'))),6),[
                n.set('Effect grab dx',sub(v('Effect thumb x'),arg('x')))])])]
    write = [n.set('Effect fraction',div(sub(add(arg('x'),v('Effect grab dx')),LEFT),WIDTH)),
             *n.clip('Effect fraction',0,1),
             n.set('Effect value',add(n.item('Effect minimum',hit),mul(v('Effect fraction'),n.item('Effect span',hit)))),
             n.set('Effect precision',n.item('Effect precision table',hit)),
             n.set('Effect value',div(rnd(mul(v('Effect value'),v('Effect precision'))),v('Effect precision'))),
             iff(NOT(eq(v('Effect value'),n.item(VALUES,hit))),[
                 *[iff(eq(hit,j),[n.set(name,v('Effect value'))]) for j,(name,*_) in enumerate(BINDINGS,1)],
                 n.replace(VALUES,hit,v('Effect value')),
                 iff(eq(v('App running'),1),[n.replace('App values',n.item('Effect index',hit),v('Effect value')),n.call(SYNC)])])]
    return [n.clear(VALUES),*[n.add(VALUES,v(name)) for name,*_ in BINDINGS],
            n.set('Effect now',Node('sensing_timer')),n.set('Effect dt',sub(v('Effect now'),v('Effect clock'))),
            *n.clip('Effect dt',0,.09),n.set('Effect clock',v('Effect now')),
            iff(first,[n.clear(POS),n.clear(VEL),n.set('Effect row',1),
                       repeat(len(BINDINGS),[n.add(POS,normal),n.add(VEL,0),n.change('Effect row',1)])]),
            iff(AND(held,AND(eq(v('Effect was down'),0),capture)),down),
            iff(AND(held,gt(hit,0)),write),
            iff(OR(NOT(eq(hit,0)),AND(NOT(held),capture)),[
                n.set('UI pointer x',-1000),n.set('UI pointer y',-1000),
                iff(NOT(eq(hit,0)),[n.set('UI edge',-1)]),
                iff(held,[n.set('wasDown',1)])]),
            iff(NOT(held),[n.set('Effect owner',0)]),n.set('Effect was down',held),
            n.set('Effect response',RESPONSE),n.set('Effect bounce',.3),
            iff(eq(v('App running'),1),[n.set('Effect response',v('App time')),n.set('Effect bounce',v('App spring'))]),
            n.set('Effect row',1),repeat(len(BINDINGS),[
                n.set('Effect duration',v('Effect response')),
                iff(AND(eq(hit,i),gt(abs_(sub(arg('x'),v('Effect press x'))),3)),[
                    n.set('Effect duration',mul(TRACK/2,v('Effect response')))]),
                n.call(SOLVE,n.item(POS,i),n.item(VEL,i),normal,v('Effect duration'),v('Effect bounce'),v('Effect dt')),
                n.replace(POS,i,v('UI spring p')),n.replace(VEL,i,v('UI spring v')),n.change('Effect row',1)])]


def draw(n):
    v=n.v
    i=v('Effect row')
    y=v('Effect rail y')
    width=v('Effect filled')
    return [n.set('UI ink opacity',1),ghost(0),n.call(PANEL,145,1,174,238,11,0x282A30),
            n.set('Effect row',1),n.set('Effect rail y',FIRST),
            repeat(len(BINDINGS),[
                n.call(TITLE,n.item('Effect labels',i),LEFT,add(y,10),90,.77,'left'),
                n.call(TITLE,n.item(VALUES,i),200,add(y,10),51,.77,'center'),
                Node('looks_switchcostumeto',{'COSTUME':'Reference photo'}),
                n.set('Effect filled',mul(WIDTH,n.item(POS,i))),*n.clip('Effect filled',0,WIDTH),
                n.call(LINE,LEFT+WIDTH/2,y,WIDTH+4,4,0x60646C,0),
                n.call(LINE,add(LEFT,div(width,2)),y,add(width,4),4,0x42B5FF,0),
                n.call(LINE,add(LEFT,width),y,13,9,0xFCFDFF,0),
                n.change('Effect row',1),n.change('Effect rail y',-PITCH)]),
            Node('looks_hide')]


def install_effect_sliders(target):
    n=UIProgram(target)
    if STEP in n.procs:
        return
    b=n.blocks
    defaults={'Effect labels':[row[0] for row in BINDINGS],
              'Effect minimum':[row[1] for row in BINDINGS],
              'Effect span':[row[2]-row[1] for row in BINDINGS],
              'Effect precision table':[1 if row[3] else 100 for row in BINDINGS],
              'Effect index':[row[4] for row in BINDINGS]}
    for name,items in defaults.items():
        target['lists'][n.storage(name,True)[1]][1]=items
    n.declare(STEP,('x','y','pressed'))
    n.declare(DRAW,())
    n.define(STEP,track(n),(320000,200))
    n.define(DRAW,draw(n),(322000,15000))

    def append(code,items):
        n.attach(n.sequence(n.definition(code))[-1],items,None)

    key=next(k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='event_whenkeypressed'
             and z['fields']['KEY_OPTION'][0]=='e')
    keep=b[key]['next']
    old=n.sequence(keep)
    for k in old:n.remove(k)
    reset=[n.clear(POS),n.clear(VEL),n.clear(VALUES),n.set('Effect owner',0),n.set('Effect was down',mouse())]
    # A toggle can arrive while a Pen frame is being prepared. Mark the
    # whole previous overlay dirty, so closing during a drag always reveals
    # the scene underneath on the next committed frame.
    n.attach(keep,[*reset,n.set('displayedScene','refresh effect panel'),
                   n.set('previousTop',180),n.set('previousBottom',-180)],None)
    append('LG initialize',reset)
    on=eq(n.v('Controls'),1)
    append('UI begin',[iff(on,[n.call(STEP,n.v('UI pointer x'),n.v('UI pointer y'),n.v('UI down'))])])
    # The presentation demo also calls LG demo targets. Install on the raw
    # branch's call site, so its pointer never replaces the queued UI event.
    flag=next(k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='event_whenflagclicked'
              and b[z['next']].get('mutation',{}).get('proccode')=='LG initialize')
    raw=next(k for k in procs(n,flag,'procedures_call') if b[k]['mutation']['proccode']=='LG demo targets')
    insert_before(n,raw,[iff(on,[n.call(STEP,mx(),my(),mouse())])])
    append('UI foreground',[iff(on,[n.call(DRAW)])])
    append('UI foreground signature',[iff(on,[
        n.set('preparedScene',join(n.v('preparedScene'),join('|E',join(n.list_op('data_listcontents',POS),
                    join('|',n.list_op('data_listcontents',VALUES))))))])])
    bands=next(k for k in procs(n,n.definition('LG render'),'control_repeat') if b[k]['inputs'].get('TIMES')==[1,[4,'45']])
    insert_before(n,bands,[iff(on,[n.set('strokeTop',180),n.set('strokeBottom',-180)])])
