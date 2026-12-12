"""Native views sharing selection, scrolling, hit testing and spring state.

A Scroll View owns a transparent gesture region. Its offset lists can drive
arbitrary user-authored layouts. Stored coordinates stay in Scratch points.
The examples bind the same offsets to a refractable Backdrop.
"""
from .catalog import (BIND, COLLECTION, GAUGE, GROUP, LIST_INPUT, READER, SCROLL, SPLIT, TREE,
                      bound, choice, space, spring)
from .catalog_art import ARC, WHITE, label
from .catalog_fields import row_band, sign
from .disclosure import DISCLOSURE
from .grid_rows import mod
from .menu_layers import clamp1, mix, sprite_alpha
from .menu_timing import SOLVE
from .stable_pen import arg, iff
from .system_controls import FIRE, LINE, PARSE, slot_ops, surface_call
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, join, lt, math,
                            maximum, minimum, mul, repeat, rnd, sub)

MOVE = 'UI track view %s'
LAYOUT = 'UI measure view %s'
DRAW = 'UI draw view %s'
CELL = 'UI draw item %s'
METER = 'UI draw gauge %s'
PAN = 'UI pan %s offset %s velocity %s goal %s start %s movement %s low %s high %s'
LEFT, TOP, W, H, COLS, PITCH, STRIDE = ('UI content ' + s for s in
                                       ('left', 'top', 'width', 'height', 'columns', 'pitch', 'stride'))


def view_wrapper(n, kind):
    i, a = n.v('UI slot'), arg
    get, put = slot_ops(n, i)
    if kind == SCROLL:
        # Give the transparent viewport the lowest available slot. Higher
        # controls then get first refusal during the standard pointer scan.
        return [n.set('UI slot',rnd(a('id'))), *n.clip('UI slot',1,8),
                n.replace('active',i,0), n.replace('tx',i,a('x')), n.replace('ty',i,a('y')),
                n.replace('w',i,bound(abs_(a('width')),1,480)), n.replace('h',i,bound(abs_(a('height')),1,360)),
                n.replace('r',i,0), n.replace('amp',i,0), put('enabled',a('enabled')),put('choices',0),
                put('response',bound(a('response'),0,4)), put('bounce',bound(a('bounce'),0,.7)),
                put('medium',abs_(a('content width'))), put('large',abs_(a('content height'))),
                n.call(BIND,kind,0,3)]
    width = {COLLECTION:92, GROUP:124, SPLIT:246, READER:100}[kind]
    body = [surface_call(n, width, 44 if kind == GROUP else 64, 1, 24,
                         a('label') if kind == GROUP else '', a('enabled')),
            n.call(LIST_INPUT, a('items'),0), put('choices',minimum(get('choices'),64)),
            put('step',bound(a('line height' if kind==READER else 'row height'),
                             18 if kind==READER else 30,100 if kind==COLLECTION else 52))]
    if kind in (SPLIT,COLLECTION):
        data=a('colors' if kind==COLLECTION else 'details')
        body += [put('detail',data),put('medium',n.length('UI choice labels')),n.call(PARSE,data),
                 put('large',sub(n.length('UI choice labels'),get('medium'))),
                 put('leading',a('columns' if kind==COLLECTION else 'sidebar width'))]
    elif kind == READER:
        body += [put('detail',bound(a('text scale'),.55,1.4))]
    else:
        body += [put('leading',a('expanded')),put('large',n.item('th',i))]
    body += [n.call(BIND,kind,1 if kind == READER else a('value'),3)]
    if kind == GROUP:
        # The input pass precedes animation. Align its hit region with the
        # last painted height while leaving the authored header anchor intact.
        h = n.item('h',i)
        body += [n.replace('y',i,maximum(add(-174,div(h,2)),
                     sub(n.item('ty',i),div(sub(h,get('large')),2))))]
    return body


def focus(n, get, put):
    """Match the launcher: retarget the moving band without restarting its fade.

    Centers use the padded top of the visible viewport, not a raw row ID.
    Collapsing tree branches and scrolled lists have nonconsecutive IDs.
    """
    k,part,last=get('kind'),get('part'),get('last part')
    panel=eq(get('widget'),2)
    rows=OR(panel,OR(eq(k,TREE),OR(eq(k,SPLIT),eq(k,GROUP))))
    aim=n.v('UI list aim')
    return [iff(eq(get('fresh'),1), [put('last part',0),put('view focus',0),put('focus speed',0)]),
            iff(NOT(eq(part,0)),[
                iff(AND(rows,gt(part,0)),[
                    # Modal input captures the pointer independently of
                    # the original control's hover and drag feedback.
                    iff(panel,[n.set('UI contact',add(.45,mul(.55,eq(part,n.v('UI modal press')))))]),
                    iff(lt(last,1),[put('view focus',0),put('focus speed',0)]),
                    iff(lt(get('view focus'),.01),[put('band',aim),put('band speed',0)]),
                    *spring(n,get,put,'band','band speed',aim),sign(n,get('band'))],
                    [iff(NOT(eq(part,last)),[put('view focus',0),put('focus speed',0)])]),
                put('last part',part)]),
            *spring(n,get,put,'view focus','focus speed',mul(n.v('UI contact'),NOT(eq(get('part'),0)))),
            sign(n,get('view focus')), sign(n,get('last part'))]


def pan(n):
    i, v = arg('slot'), n.v
    get,_ = slot_ops(n,i)
    old,velocity,goal,start,move,lo,hi=map(arg,('offset','velocity','goal','start','movement','low','high'))
    down=AND(eq(get('enabled'),1),eq(v('UI pressed id'),i))
    drag=AND(down,eq(v('UI moved'),1))
    # Direct manipulation has no lag. Only the inertial destination and
    # the edge return use the spring. A new press catches a moving surface.
    return [n.set('UI pan p',old),n.set('UI pan v',velocity),n.set('UI pan goal',goal),n.set('UI pan start',start),
            iff(eq(get('fresh'),1),[n.set('UI pan p',0),n.set('UI pan v',0),n.set('UI pan goal',0)]),
            iff(down,[
                iff(eq(v('UI edge'),1), [n.set('UI pan start',v('UI pan p')),n.set('UI pan v',0),
                                         n.set('UI pan goal',v('UI pan p'))]),
                iff(drag,[
                    n.set('UI pan p',add(v('UI pan start'),move)),*n.clip('UI pan p',lo,hi),
                    n.set('UI pan v',mix(velocity,div(sub(v('UI pan p'),old),maximum(.008,v('UI motion dt'))),.54)),
                    *n.clip('UI pan v',-1200,1200),
                    n.set('UI pan goal',add(v('UI pan p'),mul(.125,v('UI pan v'))))])]),
            *n.clip('UI pan goal',lo,hi),
            iff(OR(NOT(down),eq(v('UI edge'),0)),[
                n.call(SOLVE,v('UI pan p'),v('UI pan v'),v('UI pan goal'),get('response'),get('bounce'),v('UI motion dt')),
                n.set('UI pan p',v('UI spring p')), n.set('UI pan v',v('UI spring v'))]),
            *n.clip('UI pan p',lo,hi)]


def scroll(n,i,get,put,axis,extent,centered=False):
    span=n.v('UI pan range')
    return [n.set('UI pan range',maximum(0,div(extent,2 if centered else 1))),
            n.call(PAN,i,*[get(q+axis) for q in ('scroll ','glide ','goal ','hold ')],
                   sub(n.v('UI pointer '+axis),n.v('UI down '+axis)),sub(0,span) if centered else 0,span),
            *[put(key+axis,n.v('UI pan '+field)) for key,field in
              (('scroll ','p'),('glide ','v'),('goal ','goal'),('hold ','start'))],
            sign(n,get('scroll '+axis))]


def layout(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    x,y,w,h=space(n,i)
    k=get('kind')
    return [n.set(LEFT,add(sub(x,div(w,2)),6)),n.set(TOP,sub(add(y,div(h,2)),6)),
            n.set(W,sub(w,12)),n.set(H,sub(h,12)),n.set(COLS,1),n.set(PITCH,minimum(get('step'),v(H))),
            iff(eq(k,GROUP),[n.change(TOP,sub(0,sub(get('large'),6))),n.change(H,sub(6,get('large'))),
                             n.set(PITCH,get('step'))]),
            iff(eq(k,COLLECTION),[n.set(COLS,bound(rnd(get('leading')),1,minimum(6,floor(div(v(W),58)))))]),
            iff(eq(k,SPLIT),[n.set(W,bound(get('leading'),78,sub(v(W),132)))]),
            n.set(STRIDE,div(v(W),v(COLS))),
            n.set('UI content length',mul(v(PITCH),math('ceiling',div(get('choices'),v(COLS)))))]


def move(n):
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    x,y,w,h=space(n,i)
    k,count,part=get('kind'),get('choices'),get('part')
    fresh=eq(get('fresh'),1)
    group,split=eq(k,GROUP),eq(k,SPLIT)
    hover=AND(eq(v('UI hover id'),i),eq(get('enabled'),1))
    dx,dy=v('UI cell u'),v('UI cell v')
    slot=add(1,add(mul(floor(div(add(dy,get('scroll y')),v(PITCH))),v(COLS)),floor(div(dx,v(STRIDE)))))
    inside=AND(AND(gt(dx,0),lt(dx,v(W))),AND(gt(dy,0),lt(dy,v(H))))
    tap=AND(eq(v('UI moved'),0),AND(eq(v('UI edge'),0),eq(part,get('origin'))))
    delta=mul(minimum(add(6,mul(count,get('step'))),sub(300,get('large'))),get('fold'))
    # Grow from the header's top edge, preserving the title and its chevron.
    # Fit against the lower stage edge only when necessary.
    grow=[iff(OR(fresh,NOT(eq(get('wrap'),get('leading')))), [
                put('wrap',get('leading')),put('open',mul(1,eq(get('leading'),1)))]),
          iff(fresh,[put('fold',get('open')),put('fold speed',0)]),
          *spring(n,get,put,'fold','fold speed',get('open')),
          n.set('UI growth',bound(delta,0,sub(300,get('large')))),
          n.replace('th',i,add(get('large'),v('UI growth'))),
          n.replace('ty',i,maximum(add(-174,div(n.item('th',i),2)),sub(n.item('ty',i),div(v('UI growth'),2)))),
          n.replace('y',i,n.item('ty',i)),n.replace('h',i,n.item('th',i)),
          n.replace('tr',i,minimum(24,div(get('large'),2)))]
    select=[put('value',part), n.call(FIRE,i,choice(n,get,part),part)]
    reveal=[put('open',sub(1,get('open'))),n.call(FIRE,i,get('label'),get('open'))]
    detail=[iff(fresh,[put('pane item',get('value')),put('fold',1),put('fold speed',0)]),
            iff(NOT(eq(get('pane item'),get('value'))),[put('pane old',get('pane item')),put('pane item',get('value')),
                                                       put('fold',0),put('fold speed',0)]),
            *spring(n,get,put,'fold','fold speed',1)]
    return [iff(eq(k,SCROLL),[
                *scroll(n,i,get,put,'x',sub(get('medium'),w),True),
                *scroll(n,i,get,put,'y',sub(get('large'),h),True)],
            [put('value',minimum(count,maximum(1,rnd(get('value'))))),
             iff(group,grow), n.call(LAYOUT,i),
             *scroll(n,i,get,put,'y',sub(v('UI content length'),v(H))),
             iff(AND(hover,NOT(eq(k,READER))),[
                n.set('UI cell u',sub(v('UI pointer x'),v(LEFT))),n.set('UI cell v',sub(v(TOP),v('UI pointer y'))),
                iff(AND(group,lt(dy,0)),[put('part',-1)]),
                iff(AND(inside,OR(NOT(group),gt(get('fold'),.72))),[
                    put('part',slot),iff(gt(part,count),[put('part',0)]),
                    n.set('UI list aim',sub(mul(sub(part,.5),v(PITCH)),get('scroll y')))])]),
             iff(eq(v('UI pressed id'),i),[
                iff(eq(v('UI edge'),1),[put('origin',part)]),
                iff(AND(tap,hover),[iff(eq(part,-1),reveal,[iff(gt(part,0),select)])])]),
             iff(split,detail),sign(n,get('fold')),sign(n,get('open'))])]


def gauge(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    x,y,w,h=space(n,i)
    r,p=v('UI dial radius'),v('UI arc amount')
    center=add(y,mul(.035,r))
    return [n.set('UI dial radius',mul(.395,minimum(w,h))),
            n.set('UI arc amount',clamp1(get('indicator'))),
            n.set('UI arc start',-135),n.call(ARC,x,center,r,.75,0x556C86),
            n.call(ARC,x,center,r,mul(.75,p),get('accent')),n.set('UI arc start',0),
            n.set('UI reading',div(rnd(mul(100,mix(get('minimum'),get('maximum'),p))),100)),
            label(n,join(v('UI reading'),get('detail')),x,add(center,mul(.10,r)),mul(1.72,r),minimum(1.42,div(r,42))),
            label(n,get('label'),x,sub(center,mul(.34,r)),mul(1.45,r),minimum(.9,div(r,62))),
            *[label(n,get(key),add(x,mul(dx,r)),sub(center,mul(.94,r)),mul(.98,r),minimum(.78,div(r,69)))
              for dx,key in [(-.65,'minimum'),(.65,'maximum')]]]

def cell(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    k,j=get('kind'),v('UI card')
    y=v('UI card y')
    x=v('UI card x')
    width=v(STRIDE)
    in_grid=eq(k,COLLECTION)
    checked=eq(get('value'),j)
    row_height=v(PITCH)
    fit=v('UI card fit')
    hot=v('UI card hover')
    title=choice(n,get,j)
    # Both the label and its selection surface dissolve as a single body
    # at the viewport edge. Hidden items have no Pen or text work.
    space_y=sub(div(v(H),2),abs_(sub(y,sub(v(TOP),div(v(H),2)))))
    # The selected tile keeps its ring while a different one lifts. Grow
    # both axes by the same amount so the ring stays concentric at full press.
    tile_w,tile_h=v('UI tile width'),v('UI tile height')
    grid=[n.set('UI tile color',0x36516F),
          iff(NOT(gt(j,get('large'))),[n.set('UI tile color',n.item('UI choice labels',add(get('medium'),j)))]),
          n.set('UI tile width',add(sub(width,9),mul(4,hot))),
          n.set('UI tile height',mul(fit,add(sub(row_height,8),mul(4,hot)))),
          iff(checked,[n.call(LINE,x,y,add(tile_w,3),add(tile_h,3),WHITE,0)]),
          n.call(LINE,x,y,tile_w,tile_h,v('UI tile color'),sub(22,mul(22,hot))),
          label(n,title,x,y,sub(width,17),add(.95,mul(.16,hot)))]
    row=[iff(checked,[n.call(LINE,x,y,sub(width,5),mul(fit,sub(row_height,5)),0x3C93FF,39)]),
         label(n,title,add(v(LEFT),14),y,sub(width,27),.93,'left')]
    return [n.set('UI card y',add(sub(v(TOP),mul(add(.5,floor(div(sub(j,1),v(COLS)))),row_height)),get('scroll y'))),
            n.set('UI card fit',clamp1(div(mul(2,space_y),row_height))),
            iff(gt(fit,.26), [
                n.set('UI card x',add(v(LEFT),mul(add(.5,mod(sub(j,1),v(COLS))),width))),
                n.set('UI card hover',mul(eq(get('last part'),j),v('UI item lift'))),
                *sprite_alpha(n,mul(v('UI ink strength'),clamp1(mul(1.5,sub(fit,.27))))),
                iff(in_grid,grid, [iff(eq(k,READER),[
                    label(n,title,add(v(LEFT),13),y,sub(width,26),minimum(get('detail'),div(row_height,18)),'left')], row)])])]


def draw(n):
    v,i=n.v,arg('slot')
    get,_=slot_ops(n,i)
    k=get('kind')
    x,y,w,h=space(n,i)
    left,top,width,high=v(LEFT),v(TOP),v(W),v(H)
    ink=v('UI ink strength')
    barx=add(left,width)
    phase=v('UI pane phase')
    # The selected detail can change while the master pane is still moving.
    # The old and new strings have a common anchor and complementary alpha.
    pane_width=sub(sub(w,width),12)
    text_x=add(barx,div(pane_width,2))
    item=v('UI pane entry')
    detail=[n.call(LINE,barx,y,1,sub(h,36),WHITE,78),
            n.set('UI pane phase',clamp1(get('fold'))),n.set('UI pane pass',0),
            repeat(2,[
                n.set('UI pane entry',get('pane item')),n.set('UI pane ink',phase),
                iff(eq(v('UI pane pass'),0),[
                    n.set('UI pane entry',get('pane old')),n.set('UI pane ink',sub(1,phase))]),
                iff(AND(gt(v('UI pane ink'),.002),AND(gt(item,0),NOT(gt(item,get('choices'))))),[
                    n.set('UI pane x',add(text_x,mul(16,sub(v('UI pane pass'),phase)))),
                    *sprite_alpha(n,mul(ink,v('UI pane ink'))),
                    label(n,choice(n,get,item),v('UI pane x'),add(y,13),sub(pane_width,24),1.24),
                    iff(NOT(gt(item,get('large'))),[
                        label(n,n.item('UI choice labels',add(item,get('medium'))),v('UI pane x'),sub(y,13),
                              sub(pane_width,24),.91)])]),
                n.change('UI pane pass',1)])]
    # The header is part -1 in both states. Follow its own contact, not
    # the whole group's, so hovering a child never lights the header.
    head=v('UI head lift')
    group=[n.set('UI head y',add(top,div(get('large'),2))),
           n.set('UI head lift',mul(eq(get('last part'),-1),v('UI item lift'))),
           iff(gt(head,.002),[n.call(LINE,x,v('UI head y'),width,sub(get('large'),12),WHITE,sub(100,mul(32,head)))]),
           label(n,get('label'),add(left,13),v('UI head y'),sub(width,49),add(1.04,mul(.11,head)),'left'),
           n.set('UI cx',sub(barx,19)),n.set('UI cy',v('UI head y')),
           n.set('UI ink scale x',add(.83,mul(.11,head))),n.set('UI ink scale y',v('UI ink scale x')),
           n.call(DISCLOSURE,mul(90,get('fold'))),
           n.set('UI ink scale x',1),n.set('UI ink scale y',1)]
    overflow=sub(v('UI content length'),high)
    rail=sub(high,18)
    thumb=v('UI thumb height')
    return [n.call(LAYOUT,i),
            iff(eq(k,GROUP),group),
            iff(gt(high,1),[
                iff(OR(eq(k,SPLIT),eq(k,GROUP)),row_band(n,get,add(left,div(width,2)),top,width,high,v(PITCH))),
                n.set('UI card',1),repeat(get('choices'),[n.call(CELL,i),n.change('UI card',1)]),
                *sprite_alpha(n,ink),
                iff(AND(gt(overflow,.01),gt(high,42)),[
                    n.set('UI thumb height',maximum(10,div(mul(rail,high),v('UI content length')))),
                    n.call(LINE,sub(barx,1),sub(sub(top,add(9,div(thumb,2))),
                               mul(sub(rail,thumb),div(get('scroll y'),overflow))),2,thumb,WHITE,44)]),
                iff(eq(k,SPLIT),detail)])]


def define(n):
    functions=((PAN,pan),(MOVE,move),(LAYOUT,layout),(DRAW,draw),(CELL,cell),(METER,gauge))
    for code, _ in functions:
        n.declare(code, ('slot','offset','velocity','goal','start','movement','low','high') if code==PAN else ('slot',))
    for j,(code,fn) in enumerate(functions):
        n.define(code,fn(n),(500000+12500*(j//3),200+14500*(j%3)))
