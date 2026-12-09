"""Glass foreground for the native system controls. All dimensions are stage pixels."""
from .stable_pen import Node, arg, iff, go, transparency
from .ui_components import AND, NOT, OR, abs_, add, div, eq, gt, length, lt, maximum, minimum, mul, repeat, rnd, sub
from .menu_layers import ghost
from .system_controls import (DRAW_ITEMS, DRAW_NAV, DRAW_SLIDER, LENS, LINE, METER, NAV, SEG, SIDE, SLIDE,
                              SWITCH, TABS, TEXT, WASH, sidebar_diameter, slot_ops)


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
    from .switch_optics import slider_lens
    return slider_lens(n)


def paint(n):
    v=n.v; i=arg('slot'); get,_=slot_ops(n,i)
    k=get('control'); x=v('UI cx'); y=v('UI cy'); w=v('UI width'); left=v('UI left')
    p=v('UI fraction'); lift=v('UI raised'); stretch=get('stretch')
    from .switch_optics import SWITCH_FACE
    switch=[n.call(SWITCH_FACE,i)]
    return [n.set('UI draw layer',0),n.call('UI artwork face %s','background'),
            n.set('UI right',add(left,w)),n.set('UI fraction',get('indicator')),
            iff(eq(k,SWITCH),n.clip('UI fraction',-.49,1.49),[
                iff(OR(eq(k,SEG),eq(k,TABS)),n.clip('UI fraction',-.05,1.05),n.clip('UI fraction',0,1))]),
            n.set('UI lift size',get('lift')),*n.clip('UI lift size',0,1.085),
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
    top=v('UI side origin'); left=add(v('UI left'),6)
    lift=v('UI lift size'); scale=add(1,get('stretch')); seg=eq(k,SEG)
    center=v('UI selection x')
    from .lens_ink import setup
    # At rest each end cap shares the outer capsule's center. Interpolate
    # from that exact inset to the original lifted dimensions. Narrow cells
    # stop at a circle instead of inverting the spine used by the ink mask.
    horizontal=[
        n.set('UI selection x',add(left,loc)),
        n.set('UI mark width',mul(pitch,add(1,mul(.28,lift)))),
        n.set('UI mark height',add(sub(h,12),mul(add(12,mul(.03,h)),lift))),
        iff(seg,[n.set('UI mark width',mul(pitch,add(1,mul(.17,lift)))),
                 n.set('UI mark height',add(sub(h,12),mul(add(12,mul(.02,h)),lift)))]),
        n.set('UI mark width',mul(long,scale)),
        n.set('UI mark height',minimum(long,div(short,scale))),
        iff(AND(gt(lift,.005),gt(short,6)),[n.call(LENS,center,y,long,short)]),
        iff(seg,[n.call(LINE,center,y,long,short,0xFBFDFF,mul(100,v('UI raised')))],
                [n.call(LINE,center,y,long,short,0x78BEFF,add(54,mul(46,v('UI raised'))))]),
        *setup(n,seg)]
    label=[n.set('UI cx',add(left,loc)),
           n.call(TEXT,v('UI item text'),x,y,sub(pitch,10),'center')]
    return [iff(gt(count,0),[
        n.set('UI choice origin',x),
        n.set('UI pitch',div(sub(w,12),count)),
        iff(side,[
            n.set('UI mark height',sidebar_diameter(h,count)),
            n.set('UI pitch',div(sub(sub(h,12),short),maximum(1,sub(count,1)))),
            n.set('UI side origin',add(y,div(mul(count,pitch),2)))]),
        n.set('UI mark',mul(pitch,add(.5,mul(p,sub(count,1))))),
        iff(side,[
            n.set('UI mark width',sub(w,12)),
            n.set('UI mark height',minimum(div(sub(h,12),count),
                 add(short,minimum(10,add(mul(6,lift),mul(88,get('stretch'))))))),
            n.call(LINE,x,sub(top,loc),long,short,0x91C9FF,59)],horizontal),
        n.set('UI option number',1),repeat(count,[
            n.set('UI mark',mul(pitch,sub(index,.5))),
            n.set('UI item text',n.item('UI choice labels',add(get('first choice'),index))),
            iff(side,[n.call(TEXT,v('UI item text'),x,sub(top,loc),sub(w,24),'center')],label),
            n.change('UI option number',1)]),
        n.set('UI lens ink',0),n.set('UI cx',v('UI choice origin'))])]


def draw_slider(n):
    v=n.v; get,_=slot_ops(n,arg('slot')); x=v('UI cx'); y=v('UI cy'); w=v('UI width'); h=v('UI height')
    p=v('UI fraction'); vertical=eq(get('axis'),'vertical'); slider=eq(get('control'),SLIDE)
    radius=v('UI knob size'); wide=v('UI knob span')
    scale=add(1,mul(v('UI raised'),get('stretch')))
    body=[n.set('UI knob size',div(add(24,mul(14,v('UI lift size'))),scale)),
          n.set('UI knob span',mul(add(37,mul(20,v('UI lift size'))),scale))]
    def axis(up):
        span=v('UI track span'); fill=v('UI filled'); center=v('UI track center')
        def stroke(z,a,b,color,alpha):
            return n.call(LINE,center if up else z,z if up else center,b if up else a,a if up else b,color,alpha)
        mid=y if up else x; base=sub(mid,div(span,2)); thumb=add(base,mul(span,p))
        cmds=[n.set('UI track span',sub(h if up else w,44)),n.set('UI track center',x if up else y),
              n.set('UI filled',mul(span,p)),
              iff(AND(slider,AND(eq(v('UI pressed id'),arg('slot')),eq(get('scrubbing'),1))),[
                  n.set('UI fill delta',sub(mul(span,div(sub(get('preview'),get('minimum')),
                        maximum(.000000001,sub(get('maximum'),get('minimum'))))),fill)),
                  *n.clip('UI fill delta',-3,3),n.change('UI filled',v('UI fill delta')),
                  *n.clip('UI filled',0,span)])]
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
