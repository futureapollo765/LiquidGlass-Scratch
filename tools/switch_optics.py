"""Switch and slider lenses made of native Pen strokes over a displaced track.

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
from .system_controls import LINE, TEXT, SEG, SLIDE, SWITCH, TABS, slot_ops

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
    p=v('UI fraction'); lift=v('UI glass lift'); accent=get('accent'); dye=v('UI dye mix')
    strain=add(1,mul(get('stretch'),lift))
    # Color reaches its target independently of the moving lens. A quick
    # tap can change the rail while the cap is still settling.
    return [n.set(WS,get('rail')),n.set(HS,mul(28/64,w)),n.set(CS,get('rail x')),n.set(YS,v('UI cy')),
            iff(eq(get('capsule'),0),[
                n.call(TEXT,get('label'),add(v('UI left'),18),cy,sub(v('UI width'),98),'left')],
                [iff(gt(length(get('label')),0),[
                    n.call(TEXT,get('label'),cx,add(cy,add(mul(.69,h),12)),maximum(112,add(w,20)),'center')])]),
            n.set('UI glass lift',v('UI raised')),n.set('UI dye mix',get('dye')),*n.clip('UI dye mix',0,1),
            n.set(CT,add(cx,mul(mul(22/64,w),sub(p,.5)))),
            n.set(WT,mul(mul(w,add(38/64,mul(20/64,v('UI lift size')))),strain)),
            n.set(HT,div(mul(w,add(24/64,mul(14/64,v('UI lift size')))),strain)),
            n.call(LINE,cx,cy,w,h,0xA6B3C2,32),
            iff(gt(dye,0),[n.call(LINE,cx,cy,w,h,accent,sub(100,mul(100,dye)))]),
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
    lift=v('UI glass lift'); p=v('UI dye mix')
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


def slider_lens(n):
    # Work in along-track and across-track coordinates. Only the sampler and
    # final Pen calls transpose them for a vertical slider. The fill terminus
    # follows the value even when the glass trails it on a fast reversal.
    v=n.v; x=arg('x'); y=arg('y'); w=arg('width'); h=arg('height')
    i=v('UI art id'); lift=v('UI raised'); tx=v(CT); ty=v(YS)
    slider=eq(n.item('UI control',i),SLIDE)
    saved=(CT,YS,WT,HT,'UI ink opacity')
    r=v('UI lens radius'); half=v('UI chord half'); dy=v('UI chord distance')
    stride=v('UI row stride'); hole=v('UI clear half'); core=v('UI clear radius')
    def chord(radius):
        return add(div(sub(v(WT),v(HT)),2),math('sqrt',sub(square(radius),square(dy))))
    return [iff(slider,[n.call(LINE,x,sub(y,1.4),add(w,2),add(h,2),0x06172A,79)]),
            iff(gt(lift,.005),[
                # Selection lenses share the switch's horizontal chord pass.
                # Keep the last switch pose available to other Scratch scripts.
                *[n.set('saved '+name,v(name)) for name in saved],
                n.set('UI lens mode',-1),n.set(CT,x),n.set(YS,y),n.set(WT,w),n.set(HT,h),
                n.set('UI row stride',1),
                iff(slider,[
                    n.call(LINE,x,y,w,h,0x0D1E31,24),
                    n.call(LINE,x,add(y,.25),sub(w,1.6),sub(h,1.6),0xF2FAFF,90),
                    n.set('UI lens mode',1),n.set('UI rail origin',v('UI cx')),
                    iff(gt(h,w),[n.set('UI lens mode',2),n.set(CT,y),n.set(YS,x),n.set(WT,h),n.set(HT,w),
                                 n.set('UI rail origin',v('UI cy'))]),
                    n.change('UI rail origin',div(v('UI track span'),-2))],[
                    n.set('UI row stride',1.5),n.set('UI ink opacity',mul(v('UI ink opacity'),lift)),
                    n.call(LINE,x,sub(y,1.4),add(w,2),add(h,2),0x06172A,88),
                    n.call(LINE,x,add(y,.35),w,h,0xF2FAFF,91),
                    n.call(LINE,x,sub(y,.15),sub(w,2),sub(h,2),0x102237,92),
                    n.set('UI rim opacity',mul(.074,v('UI ink opacity')))]),
                n.set('UI optical strength',n.item('distortion',i)),
                n.set('UI optical band',mul(div(v(HT),2),n.item('reflection',i))),
                n.set('UI optical blur',n.item('matBlur',i)),
                n.set('UI optical step',maximum(1,n.item('quality',i))),
                n.set('UI lens radius',sub(div(v(HT),2),2)),
                n.set('UI clear radius',sub(r,4)),
                n.set('UI chord rows',rnd(div(mul(r,2),stride))),
                n.set('UI chord y',sub(ty,mul(stride,div(sub(v('UI chord rows'),1),2)))),
                repeat(v('UI chord rows'),[
                    n.set('UI chord distance',sub(v('UI chord y'),ty)),
                    n.set('UI chord half',chord(r)),
                    # The middle of a selection passes the housing through.
                    # Skip all interior samples instead of painting over them.
                    iff(AND(gt(stride,1),lt(abs_(dy),core)),[
                        n.set('UI clear half',chord(core)),
                        n.call(STRIP,sub(tx,half),sub(tx,hole)),n.call(STRIP,add(tx,hole),add(tx,half))],
                        [n.call(STRIP,sub(tx,half),add(tx,half))]),
                    n.change('UI chord y',stride)]),
                n.set('UI lens mode',0),*[n.set(name,v('saved '+name)) for name in saved]]),
            iff(slider,[n.call(LINE,x,y,w,h,0xFCFDFF,mul(100,lift))])]


def slider_rail(n):
    # Test the original six-point rail at the displaced sample coordinates.
    # This gives the narrow flare near the meniscus and a rounded fill end.
    v=n.v; u=v('UI rail u'); z=v('UI rail v'); nearest=v('UI rail nearest')
    inside=lt(add(square(sub(u,nearest)),square(z)),9)
    return [n.set('UI rail v',sub(v('UI projected y'),v(YS))),
            iff(lt(abs_(z),3),[
                n.set('UI rail u',sub(v('UI projected x'),v('UI rail origin'))),
                n.set('UI rail nearest',u),*n.clip('UI rail nearest',0,v('UI track span')),
                iff(inside,[
                    n.call(COMPOSITE,0,0,.4,88.8,94.8,102,0),
                    n.set('UI rail nearest',minimum(nearest,v('UI filled'))),
                    iff(AND(gt(v('UI filled'),0),inside),[
                        n.set('R',66),n.set('G',181),n.set('B',255)])])])]


def transmit(n):
    # Use the same signed-distance falloff, material sampler and compositor
    # as LG shade. The exact capsule normal replaces finite differences over a
    # merged field here because a switch knob is a single isolated lens.
    v=n.v; x=v('UI lens x'); y=v('UI chord y'); dx=v('UI lens dx'); dy=v('UI lens dy')
    d=v('UI lens distance'); step=v('UI optical step'); radius=div(v(HT),2)
    offset=v('UI switch offset'); nx=v('UI switch nx'); ny=v('UI switch ny')
    start=arg('from'); end=arg('to'); width=sub(end,start)
    vertical=eq(v('UI lens mode'),2); u=v('UI projected x'); z=v('UI projected y')
    pitch=add(v('UI lens pitch'),1.15)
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
            n.set('UI projected x',sub(x,mul(nx,offset))),n.set('UI projected y',sub(y,mul(ny,offset))),
            # A static row is the visible substrate. Never transmit wallpaper
            # through an opaque setting. Keep the lifted slider clear except
            # for a narrow grazing highlight near the rounded edge.
            iff(eq(v('App flat'),1),[n.set('R',57),n.set('G',57),n.set('B',61)],[
                iff(vertical,[n.call(SAMPLE,z,u,v('UI optical blur'))],[n.call(SAMPLE,u,z,v('UI optical blur'))])]),
            iff(eq(v('UI lens mode'),0),[
                n.call(COMPOSITE,add(.12,mul(.42,div(d,radius))),mul(27,square(ny)),0,0,0,0,.08)],[
                n.call(COMPOSITE,0,mul(19,square(square(div(d,radius)))),0,0,0,0,0)]),
            iff(gt(v('UI lens mode'),0),slider_rail(n)),
            # Fade the refracted edge continuously into the unmodified center.
            # Limit partially transparent Pen overlaps on the inside contour.
            iff(eq(v('UI lens mode'),-1),[
                n.set('UI ink opacity',mul(v('UI rim opacity'),maximum(0,sub(d,v('UI clear radius')))))]),
            n.set('UI glass RGB',add(add(mul(65536,rnd(v('R'))),mul(256,rnd(v('G')))),rnd(v('B')))),
            iff(vertical,[n.call(LINE,y,x,2.02,pitch,v('UI glass RGB'),0)],
                         [n.call(LINE,x,y,pitch,2.02,v('UI glass RGB'),0)]),
            n.change('UI lens x',v('UI lens pitch'))])])]


def install(n):
    from .lens_ink import install as install_ink
    install_ink(n)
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
    # The longest moving slider is 57 * 1.135 units. At the upper and
    # lower detents its center is 22 units inside the housing. Include the
    # 2.4-unit shadow and a subpixel guard only while a lens is lifted.
    k=get('control'); lifted=OR(eq(k,SLIDE),OR(eq(k,TABS),eq(k,SEG)))
    ext=v('UI lifted bounds')
    insert_before(n,bands,[n.set('UI switch scan',1),repeat(8,[
        iff(AND(eq(get('control'),SWITCH),eq(get('capsule'),1)),[
            n.set('strokeTop',maximum(v('strokeTop'),add(add(y,reach),21))),
            n.set('strokeBottom',minimum(v('strokeBottom'),sub(sub(y,reach),3)))]),
        iff(AND(gt(get('lift'),.005),lifted),[
            n.set('UI lifted bounds',add(div(n.item('h',i),2),14)),
            n.set('strokeTop',maximum(v('strokeTop'),add(y,ext))),
            n.set('strokeBottom',minimum(v('strokeBottom'),sub(y,ext)))]),
        n.change('UI switch scan',1)])])
