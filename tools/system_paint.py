"""Glass foreground for the native system controls. All dimensions are stage pixels."""
from .stable_pen import Node, arg, iff, go, transparency
from .ui_components import AND, NOT, OR, abs_, add, div, eq, gt, length, lt, maximum, minimum, mul, repeat, rnd, sub
from .menu_layers import ghost
from .system_controls import (DRAW_ITEMS, DRAW_NAV, DRAW_SLIDER, LENS, LINE, METER, NAV, SEG, SIDE, SLIDE,
                              SWITCH, TEXT, WASH, slot_ops)


def capsule(n):
    # A single translucent stroke, with no extra Pen dot at the start. Limit
    # the diameter to the shorter dimension. A 0% fill emits no geometry.
    a=arg; v=n.v; x=a('x'); y=a('y'); w=a('width'); h=a('height')
    d=v('UI cap diameter'); dx=v('UI cap dx'); dy=v('UI cap dy')
    return [iff(AND(gt(w,.01),gt(h,.01)),[
        n.set('UI cap diameter',minimum(w,h)),n.set('UI cap dx',div(sub(w,d),2)),
        n.set('UI cap dy',div(sub(h,d),2)),
        Node('pen_penUp'),Node('pen_setPenColorToColor',{'COLOR':a('color')}),
        Node('pen_setPenSizeTo',{'SIZE':d}),go(sub(x,dx),sub(y,dy)),
        n.set('UI cap alpha',sub(100,mul(sub(100,a('transparency')),v('UI ink opacity')))),
        iff(eq(w,h),[transparency(v('UI cap alpha')),Node('pen_penDown')],
            [transparency(100),Node('pen_penDown'),transparency(v('UI cap alpha')),go(add(x,dx),add(y,dy))]),
        Node('pen_penUp'),transparency(0)])]


def lens(n):
    # A lifted thumb becomes translucent and reveals the track beneath it.
    # Keep one continuous stroke per layer, with a fine top light and lower shadow.
    a=arg; x=a('x'); y=a('y'); w=a('width'); h=a('height'); lift=n.v('UI raised')
    return [n.call(LINE,x,sub(y,.85),add(w,1.3),add(h,1.3),0x0B192D,73),
            n.call(LINE,x,y,w,h,0xFBFDFF,mul(77,lift)),
            iff(gt(lift,.02),[
                n.call(LINE,x,add(y,.35),sub(w,2),sub(h,2),0xE4F5FF,sub(100,mul(22,lift))),
                n.call(LINE,x,sub(add(y,div(h,2)),1.5),mul(w,.42),1,0xFFFFFF,sub(100,mul(84,lift)))])]


def paint(n):
    v=n.v; i=arg('slot'); get,_=slot_ops(n,i)
    k=get('control'); x=v('UI cx'); y=v('UI cy'); w=v('UI width'); left=v('UI left')
    p=v('UI fraction'); lift=v('UI raised'); stretch=get('stretch')
    from .switch_optics import SWITCH_FACE
    switch=[n.call(SWITCH_FACE,i)]
    return [n.set('UI draw layer',0),n.call('UI artwork face %s','background'),
            n.set('UI right',add(left,w)),n.set('UI fraction',get('indicator')),*n.clip('UI fraction',0,1),
            n.set('UI raised',get('lift')),*n.clip('UI raised',0,1),
            n.set('UI ink opacity',1),
            iff(AND(eq(get('enabled'),0),NOT(eq(k,METER))),[n.set('UI ink opacity',.46)]),
            ghost(mul(100,sub(1,v('UI ink opacity')))),
            iff(eq(k,NAV),[n.call(DRAW_NAV,i)],[
                iff(eq(k,SWITCH),switch,[
                    iff(OR(eq(k,SLIDE),eq(k,METER)),[n.call(DRAW_SLIDER,i)],[n.call(DRAW_ITEMS,i)])])]),
            n.set('UI ink opacity',1),ghost(0)]


def draw_nav(n):
    v=n.v; get,_=slot_ops(n,arg('slot')); x=v('UI cx'); y=v('UI cy'); w=v('UI width')
    side=mul(w,.26); mid=mul(w,.37)
    body=[n.call(TEXT,get('label'),x,y,mul(.46,w),'center')]
    for name,sign in [('leading',-1),('trailing',1)]:
        col=add(x,mul(sign,mid)); label=get(name)
        body += [iff(gt(length(label),0),[
            iff(AND(eq(v('UI hover id'),arg('slot')),gt(mul(sign,sub(v('UI pointer x'),x)),mul(.24,w))),
                [n.call(WASH,col,y,sub(side,10),30,'selected')]),
            iff(eq(label,'Back'),[n.call('UI symbol %s x %s y %s','back',sub(col,22),y),
                                  n.call(TEXT,label,add(col,5),y,sub(side,22),'center')],
                [n.call(TEXT,label,col,y,sub(side,12),'center')])])]
    return body


def draw_items(n):
    v=n.v; get,_=slot_ops(n,arg('slot')); k=get('control'); side=eq(k,SIDE)
    x=v('UI cx'); y=v('UI cy'); w=v('UI width'); h=v('UI height'); p=v('UI fraction')
    count=get('choices'); pitch=v('UI pitch'); index=v('UI option number')
    loc=v('UI mark'); long=v('UI mark width'); short=v('UI mark height')
    top=sub(v('UI top'),6); left=add(v('UI left'),6)
    # Keep the end caps inside the housing, even at max velocity at an endpoint.
    return [iff(gt(count,0),[
        n.set('UI pitch',div(sub(w,12),count)),iff(side,[n.set('UI pitch',div(sub(h,12),count))]),
        n.set('UI mark',mul(pitch,add(.5,mul(p,sub(count,1))))),
        n.set('UI mark width',add(sub(pitch,2),mul(9,get('stretch')))),
        n.set('UI mark height',add(minimum(38,sub(h,13)),mul(4,v('UI raised')))),
        iff(side,[
            n.set('UI mark width',sub(w,15)),
            n.set('UI mark height',minimum(sub(pitch,1),add(39,add(mul(6,v('UI raised')),mul(12,get('stretch')))))),
            n.call(LINE,x,sub(top,loc),long,short,0x91C9FF,59)],
            [iff(eq(k,SEG),[n.set('UI mark height',sub(h,10))]),
             n.call(LINE,add(left,loc),y,long,short,0xA8D6FF,60)]),
        n.set('UI option number',1),repeat(count,[
            n.set('UI mark',mul(pitch,sub(index,.5))),
            n.set('UI item text',n.item('UI choice labels',add(get('first choice'),index))),
            iff(side,[n.call(TEXT,v('UI item text'),x,sub(top,loc),sub(w,24),'center')],
                [n.call(TEXT,v('UI item text'),add(left,loc),y,sub(pitch,10),'center')]),
            n.change('UI option number',1)])])]


def draw_slider(n):
    v=n.v; get,_=slot_ops(n,arg('slot')); x=v('UI cx'); y=v('UI cy'); w=v('UI width'); h=v('UI height')
    p=v('UI fraction'); vertical=eq(get('axis'),'vertical'); slider=eq(get('control'),SLIDE)
    radius=v('UI knob size'); wide=v('UI knob span')
    body=[n.set('UI knob size',add(24,mul(14,v('UI raised')))),
          n.set('UI knob span',add(add(37,mul(20,v('UI raised'))),mul(3,get('stretch'))))]
    def axis(up):
        span=v('UI track span'); fill=v('UI filled'); center=v('UI track center')
        def stroke(z,a,b,color,alpha):
            return n.call(LINE,center if up else z,z if up else center,b if up else a,a if up else b,color,alpha)
        mid=y if up else x; base=sub(mid,div(span,2)); thumb=add(base,fill)
        cmds=[n.set('UI track span',sub(h if up else w,44)),n.set('UI track center',x if up else y),
              n.set('UI filled',mul(span,p))]
        if not up:
            cmds += [iff(gt(length(get('label')),0),[
                    n.change('UI track center',-10),
                    n.call(TEXT,get('label'),add(v('UI left'),18),add(y,15),sub(w,72),'left'),
                    n.call(TEXT,div(rnd(mul(get('preview'),100)),100),sub(v('UI right'),30),add(y,15),42,'center')])]
        cmds += [stroke(mid,add(span,6),6,0xDEEDFF,60),
                 iff(gt(fill,0),[stroke(add(base,div(fill,2)),add(fill,6),6,0x42B5FF,0)]),
                 iff(slider,[n.call(LENS,center if up else thumb,thumb if up else center,
                                    radius if up else wide,wide if up else radius)])]
        return cmds
    return body+[iff(vertical,axis(True),axis(False))]
