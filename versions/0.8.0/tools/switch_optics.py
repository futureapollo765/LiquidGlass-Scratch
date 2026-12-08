"""Capsule switch made of native Pen strokes, with an optically displaced track.

The directed gesture changes the lens center. All lengths in the chord
calculation below are positive and the square roots only see valid domains.
"""
from .stable_pen import iff, arg
from .ui_components import AND, OR, abs_, add, div, eq, gt, length, lt, math, maximum, minimum, mul, repeat, rnd, sub
from .menu_layers import insert_before, procs
from .ui_components import floor, join, letter
from .grid_rows import mod
from .reference_refraction import effonly_offset
from .glass_material import SAMPLE, COMPOSITE
from .ui_components import square
STRIP='UI transmit glass from %s to %s'
from .system_controls import LINE, TEXT, SWITCH, slot_ops

SWITCH_FACE='UI draw glass switch %s'
REFRACT='UI refract switch track'
WS='UI switch width'
HS='UI switch height'
CS='UI switch x'
YS='UI switch y'
WT='UI thumb width'
HT='UI thumb height'
CT='UI thumb x'


def prepare(n,i):
    v=n.v; a=arg; get,put=slot_ops(n,i)
    # A standalone switch fits the supplied box even when the cap lifts over
    # the track. In a settings row the housing itself provides the glass.
    return [put('accent',a('on color')),put('capsule',0),
            n.set(WS,mul(.64,a('switch scale'))),*n.clip(WS,40,256),
            n.set(WS,minimum(v(WS),minimum(mul(1.5,v('UI span h')),sub(v('UI span w'),15)))),
            n.set(CS,sub(add(a('x'),div(v('UI span w'),2)),44)),
            iff(OR(eq(a('style'),'capsule'),eq(length(a('label')),0)),[
                put('capsule',1),n.set(CS,a('x')),
                n.set(WS,minimum(v(WS),mul(.8,v('UI span w')))),
                n.set('UI span w',v(WS)),n.set('UI span h',mul(28/64,v(WS)))]),
            put('rail',v(WS)),put('rail x',v(CS))]


def draw(n):
    v=n.v; i=arg('slot'); get,_=slot_ops(n,i)
    w=v(WS); h=v(HS); cx=v(CS); cy=v(YS); tx=v(CT); tw=v(WT); th=v(HT)
    p=v('UI fraction'); lift=v('UI glass lift'); accent=get('accent')
    # A fast tap also lifts the thumb. Using spring velocity means a regrab
    # can reverse direction without restarting an independent timed animation.
    return [n.set(WS,get('rail')),n.set(HS,mul(28/64,w)),n.set(CS,get('rail x')),n.set(YS,v('UI cy')),
            iff(eq(get('capsule'),0),[
                n.call(TEXT,get('label'),add(v('UI left'),18),cy,sub(v('UI width'),98),'left')],
                [iff(gt(length(get('label')),0),[
                    n.call(TEXT,get('label'),cx,add(cy,add(mul(.69,h),12)),maximum(112,add(w,20)),'center')])]),
            n.set('UI glass lift',maximum(v('UI raised'),mul(.85,get('stretch')))),
            n.set(CT,add(cx,mul(mul(22/64,w),sub(p,.5)))),
            n.set(WT,mul(w,add(38/64,add(mul(20/64,lift),mul(3/64,get('stretch')))))),
            n.set(HT,mul(w,add(24/64,mul(14/64,lift)))),
            n.call(LINE,cx,cy,w,h,0xA6B3C2,32),
            iff(gt(p,0),[n.call(LINE,cx,cy,w,h,accent,sub(100,mul(100,p)))]),
            n.set('UI optical color',accent),
            n.set('UI optical strength',n.item('distortion',i)),
            n.set('UI optical band',mul(div(th,2),n.item('reflection',i))),
            n.set('UI optical blur',n.item('matBlur',i)),
            n.set('UI optical step',n.item('quality',i)),
            n.call(LINE,tx,sub(cy,1.1),add(tw,1.4),add(th,1.4),0x06172A,77),
            n.call(LINE,tx,cy,tw,th,0xE4F2FA,sub(82,mul(.35,lift))),
            iff(gt(lift,.005),[n.call(REFRACT)]),
            n.call(LINE,tx,cy,tw,th,0xFCFDFF,mul(98,lift))]


def refract(n):
    # Intersect the moving lens with the refracted rail, one horizontal chord
    # per stage pixel. This projects the color through the lens and leaves a
    # clear meniscus at the rounded end, including during direction changes.
    v=n.v; w=v(WS); h=v(HS); cx=v(CS); cy=v(YS); tx=v(CT); tw=v(WT); th=v(HT)
    lift=v('UI glass lift'); p=v('UI fraction')
    y=v('UI chord y'); dy=v('UI chord distance'); half=v('UI chord half'); r=v('UI lens radius')
    rail=v('UI rail radius'); span=v('UI rail half')
    left=v('UI chord left'); right=v('UI chord right')
    def chord(radius):
        return math('sqrt',maximum(0,mul(add(radius,dy),sub(radius,dy))))
    def band(inset,shift,color,opacity):
        return n.call(LINE,tx,add(cy,shift),sub(tw,inset),sub(th,inset),color,sub(100,mul(lift,opacity)))
    # Composite each color once, before putting it on the stage. Adjacent
    # strokes can overlap without accumulating extra alpha in alternate rows.
    def packed(red,green,blue):
        return add(add(mul(65536,rnd(red)),mul(256,rnd(green))),rnd(blue))
    def mix_channel(divisor,base):
        color=mod(floor(div(v('UI track RGB'),divisor)),256)
        return add(base,mul(sub(color,base),p))
    rows=v('UI chord rows')
    row_start=n.set('UI chord y',sub(cy,div(sub(rows,1),2)))
    bounds=[n.set('UI chord distance',abs_(sub(y,cy))),
            n.set('UI chord half',add(div(sub(tw,th),2),chord(r)))]
    return [band(0,0,0x102434,65),band(1,0,v('UI optical color'),mul(89,p)),
            band(2.5,-.25,0xE7FFF9,85),
            n.set('UI lens radius',sub(div(th,2),2)),n.set('UI rail inset',effonly_offset(v('UI optical band'),div(sub(h,th),2),v('UI optical strength'))),
            n.set('UI rail radius',sub(div(h,2),v('UI rail inset'))),*n.clip('UI rail radius',.5,div(th,2)),
            n.set('UI chord rows',rnd(mul(r,2))),row_start,
            repeat(rows,[*bounds,
                n.set('UI start x',sub(tx,half)),n.set('UI end x',add(tx,half)),
                n.set('UI chord left',v('UI end x')),n.set('UI chord right',v('UI end x')),
                iff(lt(dy,rail),[
                    n.set('UI rail half',add(mul(.5,sub(w,h)),chord(rail))),
                    n.set('UI chord left',maximum(v('UI start x'),sub(cx,span))),
                    n.set('UI chord right',minimum(v('UI end x'),add(cx,span)))]),
                n.call(STRIP,v('UI start x'),left),n.call(STRIP,right,v('UI end x')),
                n.change('UI chord y',1)]),
            n.set('UI track RGB',v('UI optical color')),
            iff(eq(letter(1,v('UI optical color')),'#'),[
                n.set('UI track RGB','0x'),n.set('UI track digit',2),repeat(6,[
                    n.set('UI track RGB',join(v('UI track RGB'),letter(v('UI track digit'),v('UI optical color')))),
                    n.change('UI track digit',1)])]),
            n.set('UI projected RGB',packed(mix_channel(65536,161),mix_channel(256,179),mix_channel(1,194))),
            row_start,repeat(rows,[*bounds,
                iff(lt(dy,rail),[
                    n.set('UI rail half',add(mul(.5,sub(w,h)),chord(rail))),
                    n.set('UI chord left',maximum(sub(tx,half),sub(cx,span))),
                    n.set('UI chord right',minimum(add(tx,half),add(cx,span))),
                    iff(gt(right,left),[n.call(LINE,div(add(left,right),2),y,sub(right,left),1.95,v('UI projected RGB'),0)])]),
                n.change('UI chord y',1)])]


def transmit(n):
    # Use the same signed-distance falloff, material sampler and compositor
    # as LG shade. The exact capsule normal replaces finite differences over a
    # merged field here because a switch knob is a single isolated lens.
    v=n.v; x=v('UI lens x'); y=v('UI chord y'); dx=v('UI lens dx'); dy=v('UI lens dy')
    d=v('UI lens distance'); step=v('UI optical step'); radius=div(v(HT),2)
    offset=v('UI switch offset'); nx=v('UI switch nx'); ny=v('UI switch ny')
    start=arg('from'); end=arg('to'); width=sub(end,start)
    return [iff(gt(width,.02),[
        n.set('UI lens steps',math('ceiling',div(width,step))),
        n.set('UI lens pitch',div(width,v('UI lens steps'))),
        n.set('UI lens x',add(start,div(v('UI lens pitch'),2))),
        n.set('UI lens dy',sub(y,v(YS))),
        n.set('UI lens spine',div(sub(v(WT),v(HT)),2)),
        repeat(v('UI lens steps'),[
            n.set('UI lens dx',sub(x,v(CT))),
            n.set('UI lens dx',sub(dx,minimum(v('UI lens spine'),maximum(sub(0,v('UI lens spine')),dx)))),
            n.set('UI lens distance',math('sqrt',add(square(dx),square(dy)))),
            n.set('UI normal scale',maximum(.00001,d)),
            n.set('UI switch nx',div(dx,v('UI normal scale'))),n.set('UI switch ny',div(dy,v('UI normal scale'))),
            n.set('UI switch offset',effonly_offset(v('UI optical band'),sub(d,radius),v('UI optical strength'))),
            n.call(SAMPLE,sub(x,mul(nx,offset)),sub(y,mul(ny,offset)),v('UI optical blur')),
            n.call(COMPOSITE,add(.12,mul(.42,div(d,radius))),mul(27,square(ny)),0,0,0,0,.08),
            n.set('UI glass RGB',add(add(mul(65536,rnd(v('R'))),mul(256,rnd(v('G')))),rnd(v('B')))),
            n.call(LINE,x,y,add(v('UI lens pitch'),1.15),2.02,v('UI glass RGB'),0),
            n.change('UI lens x',v('UI lens pitch'))])])]


def install(n):
    n.declare(STRIP,('from','to'))
    n.define(STRIP,transmit(n),(259000,29000))
    n.declare(REFRACT,())
    n.declare(SWITCH_FACE,('slot',))
    n.define(SWITCH_FACE,draw(n),(259000,12000))
    n.define(REFRACT,refract(n),(259000,20000))
    # Include the overhanging lens, shadow and caption in both the new and old
    # frame coverage. The normal band pass erases the last pose after removal.
    bands=next(k for k in procs(n,n.definition('LG render'),'control_repeat')
               if n.blocks[k]['inputs'].get('TIMES')==[1,[4,'45']])
    v=n.v; i=v('UI switch scan'); get,_=slot_ops(n,i); y=n.item('y',i)
    reach=mul(.33,get('rail'))
    insert_before(n,bands,[n.set('UI switch scan',1),repeat(8,[
        iff(AND(eq(get('control'),SWITCH),eq(get('capsule'),1)),[
            n.set('strokeTop',maximum(v('strokeTop'),add(add(y,reach),21))),
            n.set('strokeBottom',minimum(v('strokeBottom'),sub(sub(y,reach),3)))]),
        n.change('UI switch scan',1)])])
