"""Build the presentation and its controls from editable native Scratch blocks."""
from .stable_pen import Node, arg, go, iff, transparency
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, join, length, letter,
                            lt, math, maximum, minimum, mul, repeat, rnd, sub)
from .menu_layers import insert_before, procs, ghost, wrap_cond, sprite_alpha, clamp1
from .menu_timing import SOLVE
from .glass_material import packed, rgb
from .system_controls import API, LINE, TEXT, PAINT, SLIDE, SWITCH
from .ui_labels import GLYPH, ICON, costume

VERSION='0.12.1'
LIST_BOUNCE=.30
PANEL='Rectangle x %s y %s width %s height %s radius %s color %s'
PICK='Picker %s x %s y %s width %s options %s value %s response %s bounce %s'
TITLE='App label %s x %s y %s width %s scale %s align %s'
SYMBOL='App symbol %s x %s y %s scale %s'
DOCK='Home menus diameter %s reflection %s distortion %s edge %s highlight %s light %s tint %s color %s transparency %s brightness %s blur %s quality %s bounce %s'
START='App defaults'
FRAME='App layout'
EVENT='App actions'
DRAW='App foreground'
ROWS='Settings page %s'
ART='Settings artwork'
OPEN='App show choices %s'
PRINT='App paint choices'
DEMO='Three shapes'
BADGE='Settings icon %s x %s y %s color %s'
SYNC='Apply settings'
BLEND='UI dock tint %s toward %s amount %s'
DECODE='UI read dock tint %s'
KEY = 'App store shortcut %s value %s'
RESET = 'App reset navigation'
DOCK_MATERIAL=('reflection','distortion','edge','highlight','light','tint','color','transparency','brightness','blur','quality')
# A nested corner shares its parent's arc center when its radius is
# reduced by the inset. Use the same dimensions in hit tests and drawing.
OUTER_R=20
PANE_INSET=10
ROW_R=OUTER_R-PANE_INSET
SIDE_INSET=9
CHIP_R=OUTER_R-SIDE_INSET
BADGE_INSET=6
FIRST_ROW=89
ROW_STEP=51.5
SIDE_STEP=(66+150-SIDE_INSET-15.5)/5
PAGES=('Display','Glass','Lighting','Motion','Demo','Menus')
# Label, binding, initial state, minimum, maximum, increment or choice titles.
# Picker values are 1-based, like Scratch lists.
DATA=[
 ('Brightness','App brightness',0,-50,50,1),
 ('Transparency','App transparency',64,0,100,1),
 ('Color','App palette',1,0,0,'Slate|Graphite|Violet'),
 ('Background','Background',1,0,0,'Photo|Grid'),
 ('Quality','Quality',2,0,0,'Fine|Balanced|Fast|Draft'),
 ('Refraction','App refract',1,0,1,'toggle'),
 ('Distortion','Distortion',1,-3,3,.05),
 ('Reflection','Reflection',.5,0,1,.01),
 ('Blur','App blur',6,0,16,1),
 ('Tint','Tint',.05,0,.75,.01),
 ('Edge','Edge',1,0,6,.05),
 ('Highlight','Highlight',1,0,3,.05),
 ('Light angle','Light',-30,-180,180,1),
 ('Join distance','Join',15,0,60,1),
 ('Pull','Pull',.3,0,2,.05),
 ('Animations','App animate',1,0,1,'toggle'),
 ('Bounce','App bounce',LIST_BOUNCE,0,.7,.01),
 ('Response','App response',.34,.12,.9,.01),
 ('Speed','App speed',2,0,0,'Slow|Normal|Fast'),
 ('Drag shapes','App draggable',1,0,1,'toggle'),
 ('Shape','Shape',1,0,0,'Rectangle|Capsule|Circle'),
 ('Expanded','Menu',0,0,1,'toggle'),
 ('Auto join','Auto',0,0,1,'toggle'),
 ('Pull demo','PullDemo',0,0,1,'toggle'),
 ('Demo view','App launch',0,0,0,'action'),
 ('Finish','App finish',1,0,0,'Frosted|Clear|Smoked'),
 ('Brightness','Menu brightness',4,-50,50,1),
 ('Transparency','Menu transparency',66,0,100,1),
 ('Blur','Menu blur',6,0,16,1),
 ('Menu color','App menu palette',1,0,0,'Slate|Graphite|Violet')]
def kind(t):
    return t if t in ('toggle','action') else ('pick' if isinstance(t,str) else 'slide')

def constants(n):
    tables={'page names':PAGES, 'page colors':[0x2386F8,0x15ACAE,0xEF9847,0x9660DB,0xE85679,0x657490],
            'colors':['#364254','#2E2F35','#574777'],'rates':[1.38,1,.68],
            'labels':[d[0] for d in DATA],'defaults':[d[2] for d in DATA],
            'min':[d[3] for d in DATA],'max':[d[4] for d in DATA],
            'steps':[d[5] for d in DATA],'types':[kind(d[5]) for d in DATA]}
    for name,items in tables.items():
        n.target['lists'][n.storage('App '+name,True)[1]][1]=list(items)

def reset_navigation(n):
    return [n.call(RESET)]

def reset_pose(n):
    return [n.set('App '+key,val) for key,val in (
        ('screen',0),('goal',0),('reveal',0),('reveal speed',0),('section',1),('requested',1),
        ('page',1),('page speed',0),('popup',0),('expand',0),('amount',0),('amount speed',0),
        ('hit',0),('child',1),('child speed',0),('hot',0),('hot speed',0),('capture',0),('flat',0),('clock',Node('sensing_timer')),('active picker',0))]

def init(n):
    return [*reset_navigation(n),n.set('App row',1),n.clear('App values'),repeat(len(DATA),[
            n.add('App values',n.item('App defaults',n.v('App row'))),n.change('App row',1)]),
        n.call(SYNC)]

def sync(n):
    v=n.v
    return [*[n.set(key,n.item('App values',j)) for j,(_,key,*_) in enumerate(DATA,1)],
            n.set('App tint',n.item('App colors',v('App palette'))),
            n.set('Menu color',n.item('App colors',v('App menu palette'))),
            n.set('App power',mul(v('Distortion'),v('App refract'))),
            n.set('App time',mul(v('App animate'),mul(v('App response'),n.item('App rates',v('App speed'))))),
            n.set('App spring',mul(v('App bounce'),v('App animate')))]

def spring(n,name,goal,seconds,bounce):
    key='App '+name; rate=key+' speed'
    return [n.call(SOLVE,n.v(key),n.v(rate),goal,seconds,bounce,n.v('App elapsed')),
            n.set(key,n.v('UI spring p')),n.set(rate,n.v('UI spring v'))]

def mark(n,i):
    return [n.replace('UI live',i,1),n.replace('UI kind',i,'Background'),n.replace('UI label',i,'')]

def glass_code(n):
    return next(k for k in n.procs if k.startswith('Glass %s x '))

def button_code(n):
    return next(k for k in n.procs if k.startswith('Button %s x '))

def home(n):
    a=arg;v=n.v
    def material(key):return v('App dock '+key)
    # A launcher and its expanded surface always own the same glass slot.
    # The other two controls make room above the expanding More menu.
    config=[n.set('App diameter home',a('diameter')),
            *[n.set('App dock '+key,a(key)) for key in DOCK_MATERIAL]]
    body=[n.set('App lift',0),
          iff(eq(v('App panel slot'),7),[n.set('App lift',mul(68,v('App size')))])]
    for i,y,action in [(5,-38,'About'),(1,-91,'Settings'),(7,-144,'More')]:
        anchor=add(y,v('App lift')) if i!=7 else y
        body.append(iff(NOT(eq(v('App panel slot'),i)),[
            n.replace('UI anchor shown y',i,anchor),
            n.call(button_code(n),i,-204,anchor,'','circle',v('App diameter home'),v('App diameter home'),20,action,1,0,0,
                    material('reflection'),material('distortion'),material('edge'),material('highlight'),material('light'),material('tint'),material('quality'),
                    material('color'),material('transparency'),material('brightness'),material('blur'),a('bounce'))]))
    # The sidebar occupies the middle launcher's slot. Its neighbors shrink
    # into that surface and re-emerge as it comes home. Their hit areas become
    # active again when the dock owns input.
    visibility=v('App dock neighbors')
    size=mul(v('App diameter home'),visibility)
    slot=v('App neighbor id')
    neighbors=[n.set('App dock gap',div(v('App phase'),.34)),*n.clip('App dock gap',0,1),
        n.set('App dock neighbors',sub(1,smoothstep(v('App dock gap')))),
        iff(gt(size,2),[n.set('App neighbor id',5),n.set('App neighbor offset',53),
            repeat(2,[*mark(n,slot),n.call(glass_code(n),slot,-204,
                add(-91,mul(v('App neighbor offset'),visibility)),size,size,3,div(size,2),
                material('reflection'),material('distortion'),material('edge'),material('highlight'),material('light'),material('tint'),
                0,0,0,18,.85,0,0,material('quality'),material('color'),material('transparency'),material('brightness'),material('blur')),
                n.set('App neighbor id',7),n.set('App neighbor offset',-53)])])]
    return config+[n.set('App dock neighbors',0),iff(eq(v('App screen'),0),body),
        iff(AND(eq(v('App screen'),1),lt(v('App phase'),.34)),neighbors)]

def smoothstep(t):
    return mul(mul(t,t),sub(3,mul(2,t)))

def landing(n, phase):
    # Continue through zero with unit slope. Bound deep overshoot so even
    # maximum bounce leaves a positive lens on the longest sidebar travel.
    value=n.v(phase)
    return iff(lt(value,0),[n.set(phase,div(value,sub(1,mul(16,value))))])

def at_rest(n, channel):
    return AND(eq(n.v('App '+channel),0),eq(n.v('App '+channel+' speed'),0))

def decode_tint(n):
    token=arg('color')
    return [n.set('App decoded',token),iff(eq(letter(1,token),'#'),[
        n.set('App hex','0x'),n.set('App digit',2),repeat(6,[
            n.set('App hex',join(n.v('App hex'),letter(n.v('App digit'),token))),n.change('App digit',1)]),
        n.set('App decoded',add(0,n.v('App hex')))])]

def blend_tint(n):
    v=n.v
    return [n.call(DECODE,arg('start')),n.set('App from color',v('App decoded')),
            n.call(DECODE,arg('end')),n.set('App blended color',packed(*[
                morph(rgb(v('App from color'),ch),rgb(v('App decoded'),ch),arg('amount')) for ch in 'RGB']))]

def morph(start,end,progress):
    return add(start,mul(sub(end,start),progress))


def demo(n):
    v=n.v; p=v('App phase')
    glass=glass_code(n)
    body=[n.call('LG demo targets'),n.set('App ease',0),n.set('App allow drag',0),
          iff(AND(gt(p,.76),eq(v('App goal'),2)),[n.set('App allow drag',v('App draggable')),n.set('App ease',v('App time')),
              iff(inside(n,-205,146,44,44),[n.set('App allow drag',0)])])]
    for j,w,h,shape,r in [(1,v('mainW'),v('mainH'),v('mainShape'),24),(2,76,76,3,38),(3,176,44,2,22)]:
        body += [*mark(n,j),n.call(glass,j,v('demoX'+str(j)),v('demoY'+str(j)),
            mul(w,p),mul(h,p),shape,r,v('Reflection'),v('App power'),v('Edge'),v('Highlight'),v('Light'),
            v('Tint'),v('Join'),1,v('App ease'),15,.75,v('Pull'),v('App allow drag'),v('Quality'),
            v('App tint'),v('App transparency'),v('App brightness'),v('App blur'))]
    return [*body,n.call(button_code(n),4,-205,146,'','circle',38,38,19,'Home',1,0,0,
            .5,1,1,1,-30,.05,2,'#252A36',48,-4,6,v('App spring'))]

def inside(n,x,y,w,h):
    return AND(lt(abs_(sub(n.v('UI pointer x'),x)),div(w,2)),lt(abs_(sub(n.v('UI pointer y'),y)),div(h,2)))

def page(n):
    v=n.v; row=v('App row'); key=v('App index'); typ=v('App type'); slot=add(row,1)
    y=v('App row y'); x=v('App column'); value=n.item('App values',key)
    read=lambda what:n.item('App '+what,key)
    # Static host geometry is handled in the foreground, outside the optical pass.
    material=(v('App power'),'#39393D',0,0,0,v('Quality'),v('App spring'),v('App time'))
    enabled=v('App usable')
    return [n.set('App row',1),n.set('App index',add(1,mul(5,sub(arg('section'),1)))),
        n.set('App row y',FIRST_ROW),repeat(5,[
            n.set('App type',read('types')),
            iff(eq(typ,'slide'),[n.call(API[SLIDE],slot,add(x,66),y,140,52,'',value,
                read('min'),read('max'),read('steps'),1,'horizontal',enabled,*material)]),
            iff(eq(typ,'toggle'),[n.call(API[SWITCH],slot,x,y,284,46,read('labels'),value,
                'row','#34C759',90,enabled,*material)]),
            iff(OR(eq(typ,'pick'),eq(typ,'action')),[
                iff(AND(eq(enabled,1),inside(n,x,y,284,46)),[n.set('App hit',add(100,key))])]),
            n.change('App index',1),n.change('App row',1),n.change('App row y',-ROW_STEP)])]

def layout(n):
    v=n.v;p=v('App phase');screen=v('App screen'); time=v('App time'); bounce=v('App spring')
    s=v('App section'); dest=v('App requested'); x=v('App side'); row=v('App row')
    blend=v('App coat phase')
    optic=lambda key,end:morph(v('App dock '+key),end,blend)
    settings=[n.set('App flat',1),n.set('App coat phase',p),*n.clip('App coat phase',0,1),
        n.call(BLEND,v('App dock color'),0x181920,blend),
        n.set('App side',morph(-204,-157,p)),n.set('App side y',morph(-91,0,p)),
        n.set('App column',add(80,add(mul(315,sub(1,p)),mul(315,sub(1,minimum(1.04,v('App page'))))))),
        *mark(n,1),n.call(glass_code(n),1,x,v('App side y'),morph(v('App diameter home'),142,p),
            morph(v('App diameter home'),300,p),1,morph(div(v('App diameter home'),2),OUTER_R,blend),
            optic('reflection',.28),optic('distortion',0),optic('edge',.25),optic('highlight',.4),
            optic('light',-32),optic('tint',.02),0,0,0,18,.85,0,0,optic('quality',3),v('App blended color'),
            optic('transparency',25),optic('brightness',-6),optic('blur',14)),
        n.set('App row',1),n.set('App row y',66),repeat(len(PAGES),[
            iff(inside(n,x,v('App row y'),126,SIDE_STEP),[n.set('App hit',add(10,row))]),
            n.change('App row',1),n.change('App row y',-SIDE_STEP)]),
        iff(inside(n,x,119,126,42),[n.set('App hit',1)]),
        iff(OR(lt(p,.90),NOT(eq(v('App goal'),1))),[n.set('App hit',0)]),
        iff(AND(eq(v('App goal'),0),AND(lt(p,.25),inside(n,-204,-91,v('App diameter home'),v('App diameter home')))),
            [n.set('App hit',3)]),
        n.set('App usable',0),
        iff(AND(AND(eq(s,dest),eq(v('App goal'),1)),AND(eq(v('App popup'),0),AND(gt(v('App page'),.92),gt(p,.94)))),[
            n.set('App usable',1),
            iff(inside(n,add(v('App column'),112),129,60,28),[n.set('App hit',2)])]),
        iff(lt(x,392),[n.call(ROWS,s)])]
    return [n.set('App now',Node('sensing_timer')),n.set('App elapsed',sub(v('App now'),v('App clock'))),
        *n.clip('App elapsed',0,.09),n.set('App clock',v('App now')),n.set('App flat',0),
        n.set('App hit',0),n.set('App showing',0),n.set('App panel slot',0),
        iff(gt(v('App goal'),0),[n.set('App showing',1),n.set('App screen',v('App goal'))]),
        *spring(n,'reveal',v('App showing'),time,bounce),
        n.set('App phase',v('App reveal')),iff(eq(screen,1),[landing(n,'App phase')],n.clip('App phase',0,1.04)),
        iff(gt(p,1.04),[n.set('App phase',1.04)]),
        iff(AND(eq(v('App goal'),0),OR(at_rest(n,'reveal'),AND(eq(screen,2),lt(v('App reveal'),.012)))),[
            iff(eq(screen,1),[n.replace('w',1,v('App diameter home')),n.replace('h',1,v('App diameter home')),
                n.replace('r',1,div(v('App diameter home'),2)),n.replace('x',1,-204),n.replace('y',1,-91)]),
            n.set('App screen',0),
            n.set('App reveal',0),n.set('App reveal speed',0),n.set('App phase',0)]),
        n.set('App page goal',1),iff(NOT(eq(s,dest)),[n.set('App page goal',0)]),
        *spring(n,'page',v('App page goal'),time,bounce),
        iff(AND(NOT(eq(s,dest)),lt(v('App page'),.02)),[
            n.set('App section',dest),n.set('App page',0),iff(eq(time,0),[n.set('App page',1)]),n.set('App page speed',0)]),
        iff(eq(screen,1),settings),iff(eq(screen,2),[n.call(DEMO)]),
        # Commit choice and word in the same layout pass. A mouse-up runs
        # after layout and must not hide a different word for that frame.
        iff(gt(v('App popup'),0),[
            iff(lt(v('App popup'),31),[
                n.set('App selected',n.item('App values',v('App popup'))),
                n.set('App origin x',add(v('App column'),76))]),
            n.call(PICK,v('App popup'),v('App origin x'),v('App origin y'),
            v('App width'),v('App options'),v('App selected'),time,bounce)]),
        n.call(DOCK,40,v('Reflection'),v('App power'),v('Edge'),v('Highlight'),v('Light'),
            v('Tint'),v('App tint'),v('App transparency'),v('App brightness'),v('App blur'),v('Quality'),bounce)]

def show(n):
    # A single reversible popover follows its source. Keep its contents
    # until the closing spring is done, including on a fast second click.
    v=n.v; key=arg('source')
    previous=v('App popup')
    swapping=OR(AND(eq(previous,32),eq(key,33)),AND(eq(previous,33),eq(key,32)))
    return [iff(swapping,[
                n.set('App old options',v('App options')),n.set('App old first',v('App first')),
                n.set('App direction',sub(key,previous)),n.set('App child',0),
                n.set('App amount speed',div(-2.9,maximum(.1,v('App time'))))],
                [n.set('App child',1)]),
            n.set('App child speed',0),n.set('App hot',0),n.set('App hot speed',0),
            n.set('App popup',key),n.set('App expand',1),n.set('App selected',0),
            n.set('App width',168),n.set('App origin x',-204),n.set('App origin y',-144),
            iff(eq(key,31),[n.set('App origin y',-38),n.set('App options','Version '+VERSION)]),
            iff(eq(key,32),[n.set('App options','Background|Demo view|Components')]),
            iff(eq(key,33),[n.set('App options','Photo|Grid|Back'),n.set('App selected',v('Background'))]),
            iff(lt(key,31),[n.set('App width',154),n.set('App origin x',156),
                n.set('App origin y',sub(FIRST_ROW,mul(ROW_STEP,Node('operator_mod',{'NUM1':sub(key,1),'NUM2':5})))),
                n.set('App options',n.item('App steps',key)),n.set('App selected',n.item('App values',key)),
                n.set('App initial choice',v('App selected'))])]

def fit_value(n):
    # Measure the very same glyphs as UI text. The leading margin and the
    # trailing chevrons travel with the label, even when a new value is chosen.
    v=n.v; p=v('App size'); source=arg('x')
    return [n.set('App word',n.item('UI choice labels',add(v('App first'),arg('value')))),
        n.set('App measured',0),n.set('App glyph',1),repeat(length(v('App word')),[
            n.call(GLYPH,letter(v('App glyph'),v('App word'))),
            n.change('App measured',v('UI letter advance')),n.change('App glyph',1)]),
        n.set('App text left',sub(source,mul(.49,v('App measured')))),
        n.set('App source w',sub(add(source,72),v('App text left'))),
        n.set('App pop w',morph(v('App source w'),arg('width'),p)),
        n.set('App pop h',morph(30,add(mul(34,v('App count')),12),p)),
        n.set('App pop x',sub(morph(add(source,62),add(source,60),p),div(v('App pop w'),2))),
        n.set('App target y',add(arg('y'),mul(34,sub(v('App initial choice'),div(add(v('App count'),1),2))))),
        n.set('App limit',sub(146,div(add(mul(34,v('App count')),12),2)))]


def picker(n):
    v=n.v; a=arg; p=v('App size'); w=v('App pop w'); h=v('App pop h')
    cx=v('App pop x'); cy=v('App pop y'); rows=v('App count')
    first=v('App first');slot=v('App panel slot');diameter=v('App diameter home')
    blend=v('App coat phase')
    optic=lambda key,end:morph(v('App dock '+key),end,blend)
    return [*spring(n,'amount',v('App expand'),a('response'),a('bounce')),
            n.set('App size',v('App amount')),
            iff(AND(gt(a('id'),30),eq(v('App screen'),0)),[landing(n,'App size')],n.clip('App size',0,1.04)),
            iff(gt(p,1.04),[n.set('App size',1.04)]),
            *spring(n,'child',1,a('response'),a('bounce')),
            n.set('App first',n.length('UI choice labels')),n.call('UI read choices %s',a('options')),
            n.set('App count',sub(n.length('UI choice labels'),first)),
            iff(lt(v('App child'),1),[n.set('App old first',n.length('UI choice labels')),
                                       n.call('UI read choices %s',v('App old options'))]),
            n.set('App panel slot',8),
            iff(gt(a('id'),30),[
                n.set('App panel slot',7),iff(eq(a('id'),31),[n.set('App panel slot',5)]),
                n.set('App pop w',morph(diameter,a('width'),p)),
                n.set('App pop h',morph(diameter,add(mul(34,rows),12),p)),
                n.set('App pop x',add(a('x'),div(sub(w,diameter),2))),
                n.set('App target y',a('y')),n.set('App limit',sub(166,div(add(mul(34,rows),12),2)))],
                fit_value(n)),
            *n.clip('App target y',sub(0,v('App limit')),v('App limit')),
            n.set('App pop y',add(a('y'),mul(p,sub(v('App target y'),a('y'))))),
            # A six-unit list padding and a 2.5-unit half-gap give an
            # 8.5-unit inset on all four sides, even during spring travel.
            n.set('App option pitch',div(sub(h,12),maximum(1,rows))),
            n.set('App corner',add(6,div(v('App option pitch'),2))),
            iff(eq(slot,8),[
                n.change('App corner',mul(sub(1,p),sub(9,div(9,rows)))),
                n.set('App carry x',morph(v('App text left'),sub(add(a('x'),90),a('width')),p)),
                n.set('App carry y',add(cy,mul(mul(34,p),sub(div(add(rows,1),2),a('value')))))]),
            # Use the current minor axis as the circle diameter near home.
            # Match the list corners before any row can be highlighted.
            iff(NOT(eq(slot,8)),[
                n.set('App round mix',div(p,.72)),*n.clip('App round mix',0,1),
                n.set('App round mix',smoothstep(v('App round mix'))),
                n.set('App corner',morph(div(minimum(w,h),2),v('App corner'),v('App round mix')))]),
            n.set('App hit',0),
            n.set('App interactive',0),iff(AND(eq(v('App expand'),1),gt(minimum(p,v('App child')),.72)),[n.set('App interactive',1)]),
            iff(AND(eq(v('App interactive'),1),inside(n,cx,cy,sub(w,6),sub(h,10))),[
                n.set('App hit',add(201,floor(div(sub(add(cy,div(sub(h,12),2)),v('UI pointer y')),div(sub(h,12),rows))))),
                *n.clip('App hit',201,add(200,rows))]),
            iff(gt(v('App hit'),200),[
                iff(lt(v('App hot'),.01),[n.set('App band',sub(v('App hit'),200)),n.set('App band speed',0)]),
                n.set('App hover index',sub(v('App hit'),200))]),
            *spring(n,'hot',mul(1,gt(v('App hit'),200)),a('response'),a('bounce')),
            *spring(n,'band',v('App hover index'),a('response'),a('bounce')),
            iff(AND(eq(v('App expand'),0),AND(gt(a('id'),30),AND(eq(v('App screen'),0),lt(p,.25)))),[
                iff(inside(n,a('x'),a('y'),diameter,diameter),[n.set('App hit',3)])]),
            iff(AND(eq(v('App expand'),0),OR(at_rest(n,'amount'),
                AND(OR(eq(slot,8),NOT(eq(v('App screen'),0))),lt(p,.012)))),[
                n.set('App popup',0),n.set('App panel slot',0),n.set('App amount',0),n.set('App amount speed',0)],[
                *mark(n,slot),n.set('App coat phase',p),*n.clip('App coat phase',0,1),
                iff(eq(slot,8),[n.set('App coat phase',1),n.set('App blended color',v('Menu color'))],
                    [n.call(BLEND,v('App dock color'),v('Menu color'),blend)]),
                n.call(glass_code(n),slot,cx,cy,w,h,1,v('App corner'),optic('reflection',.4),
                    optic('distortion',v('App power')),optic('edge',.75),optic('highlight',1),optic('light',-30),
                    optic('tint',.045),0,0,0,18,.9,0,0,optic('quality',v('Quality')),v('App blended color'),
                    optic('transparency',v('Menu transparency')),optic('brightness',v('Menu brightness')),
                    optic('blur',v('Menu blur')))])]

def events(n):
    v=n.v; hit=v('App hit'); key=v('App popup'); choice=v('App pick'); src=v('UI source')
    act=v('UI action'); section=v('App section'); edge=v('UI edge')
    setval=lambda k,x:n.replace('App values',k,x)
    # Gate the entire click, so dismissing a picker cannot also change a slider behind it.
    select=[n.set('App pick',sub(hit,200)),n.set('App expand',0),
        iff(eq(key,32),[iff(eq(choice,1),[n.call(OPEN,33)]),
                        iff(eq(choice,2),[n.set('App goal',2)]),
                        iff(eq(choice,3),[n.set('Library request',1)])]),
        iff(eq(v('App active picker'),33),[iff(eq(choice,3),[n.call(OPEN,32)],[setval(4,choice),n.call(SYNC)])]),
        iff(lt(key,31),[setval(key,choice),
            iff(eq(key,26),[setval(27,n.item('App finish light',choice)),setval(28,n.item('App finish alpha',choice)),
                             setval(29,n.item('App finish blur',choice)),setval(30,n.item('App finish color',choice))]),
            n.call(SYNC)])]
    reset=[n.set('App key',add(1,mul(5,sub(section,1)))),repeat(5,[
                setval(v('App key'),n.item('App defaults',v('App key'))),n.change('App key',1)]),n.call(SYNC)]
    gohome=[n.set('App goal',0),n.set('App expand',0),n.set('grab',0)]
    normal=[iff(eq(hit,1),gohome),iff(eq(hit,2),reset),
            iff(AND(gt(hit,10),lt(hit,20)),[n.set('App requested',sub(hit,10))]),
            iff(AND(gt(hit,100),lt(hit,200)),[
                iff(eq(hit,125),[n.set('App goal',2),n.set('App reveal',0),n.set('App reveal speed',0)],
                    [n.call(OPEN,sub(hit,100))])])]
    # A fresh press can reverse a landing as soon as the launcher is
    # visible again. Consume the press so its release cannot select a row.
    return [iff(AND(eq(edge,1),eq(hit,3)),[
                iff(eq(v('App screen'),1),[n.set('App goal',1)],[
                    iff(eq(key,31),[n.call(OPEN,31)],[n.call(OPEN,32)])])]),
        iff(eq(edge,1),[n.set('App capture',hit),n.set('App active picker',key),
            iff(OR(eq(hit,3),AND(gt(key,0),eq(v('App interactive'),0))),[n.set('App capture',-1)])]),
        iff(AND(eq(v('UI fired'),1),eq(v('App active picker'),0)),[
            iff(eq(act,'About'),[n.call(OPEN,31)]),iff(eq(act,'More'),[n.call(OPEN,32)]),
            iff(eq(act,'Settings'),[n.set('App goal',1)]),iff(eq(act,'Home'),gohome),
            iff(AND(eq(v('App screen'),1),AND(gt(src,1),lt(src,7))),[
                n.set('App key',add(mul(5,sub(section,1)),sub(src,1))),
                setval(v('App key'),v('UI path')),
                iff(AND(eq(v('App key'),23),eq(v('UI path'),1)),[setval(24,0)]),
                iff(AND(eq(v('App key'),24),eq(v('UI path'),1)),[setval(23,0)]),n.call(SYNC)])]),
        iff(eq(edge,0),[
            iff(AND(eq(hit,v('App capture')),eq(v('UI moved'),0)),[
                iff(gt(v('App active picker'),0),[
                    iff(AND(gt(hit,200),eq(key,v('App active picker'))),select,[n.set('App expand',0)])],normal)]),
            n.set('App active picker',0)])]

def panel(n):
    # An opaque rounded rectangle. Each horizontal capsule spans the exact
    # width, and the last sweep lands flush with the lower edge.
    a=arg; v=n.v; w=v('App rect w'); h=v('App rect h'); r=v('App diameter')
    return [costume('Reference photo'),n.set('App rect w',abs_(a('width'))),n.set('App rect h',abs_(a('height'))),
            n.set('App diameter',mul(2,abs_(a('radius')))),*n.clip('App diameter',1,minimum(w,h)),
            iff(AND(gt(w,1),gt(h,1)),[
                n.set('App sweeps',math('ceiling',div(sub(h,r),mul(.5,math('sqrt',r))))),
                n.set('App sweep',0),repeat(add(v('App sweeps'),1),[
                    n.call(LINE,a('x'),add(a('y'),mul(sub(h,r),sub(.5,div(v('App sweep'),maximum(1,v('App sweeps')))))),
                        w,r,a('color'),0),n.change('App sweep',1)])])]

def text(n):
    a=arg
    return [n.set('UI cx',a('x')),n.set('UI cy',a('y')),
            n.set('UI ink scale x',a('scale')),n.set('UI ink scale y',a('scale')),
            n.call(TEXT,a('text'),a('x'),a('y'),div(a('width'),a('scale')),a('align')),
            n.set('UI ink scale x',1),n.set('UI ink scale y',1)]

def stamp(n, name, x, y, scale):
    from .presentation_icons import PREFIX
    return [costume(join(PREFIX,name)),Node('looks_setsizeto',{'SIZE':mul(100,scale)}),
            go(x,y),Node('pen_stamp'),Node('looks_setsizeto',{'SIZE':100})]


def symbol(n):
    k,x,y,scale=map(arg,('name','x','y','scale'))
    return [n.set('UI cx',x),n.set('UI cy',y),n.set('UI ink scale x',scale),n.set('UI ink scale y',scale),
            iff(OR(eq(k,'info'),eq(k,'settings')),stamp(n,k,x,y,scale),[n.call(ICON,k,x,y)]),
            n.set('UI ink scale x',1),n.set('UI ink scale y',1)]


def badge(n):
    x,y=arg('x'),arg('y')
    size=n.v('App entry')
    return [n.call(PANEL,x,y,mul(19,size),mul(19,size),mul(CHIP_R-BADGE_INSET,size),arg('color')),
            *stamp(n,arg('index'),x,y,size)]


def shortcut(n):
    i,value=arg('index'),arg('value')
    popup=n.v('App popup')
    return [iff(eq(n.v('App running'),1),[
        n.change('App values key',1),n.replace('App values',i,value),
        iff(OR(eq(popup,i),AND(eq(i,4),eq(popup,33))),[n.set('App selected',value)]),
        iff(eq(i,21),[n.replace('App values',22,0)]),
        iff(eq(i,24),[n.replace('App values',23,0)]),
        iff(eq(i,23),[n.set('PullDemo',0),n.replace('App values',24,0)])])]


def dissolve(n, symbol, x, y, phase, scale):
    # Move and shrink as the label picks up the same spring. A ghosted
    # vector stamp gives the ring and its dot identical coverage.
    t=n.v('App mark weight')
    return [n.set('App mark weight',clamp1(mul(2.45,sub(.69,phase)))),
            iff(gt(t,.001),[*sprite_alpha(n,t),
               n.call(SYMBOL,symbol,x,y,mul(scale,add(.68,mul(.32,t)))),*sprite_alpha(n,1)])]


def art(n):
    v=n.v; x=v('App column'); sx=v('App side'); row=v('App row'); y=v('App row y');key=v('App index')
    kind=n.item('App types',key); section=v('App section'); slot=add(row,1); value=n.item('App values',key)
    def label(s,x,y,w,size=1,align='left'):return n.call(TITLE,s,x,y,w,size,align)
    # Draw the untinted settings furniture once. Interactive lenses are
    # rendered separately so there is no refractive outline around each row.
    body=[label(n.item('App page names',section),sub(x,139),129,213,1.44),
        iff(lt(x,158),[costume('Reference photo'),n.call(PANEL,add(x,112),129,60,22,ROW_R,0x35363A),label('Reset',add(x,112),129,52,.92,'center')]),
        n.set('App row',1),n.set('App index',add(1,mul(5,sub(section,1)))),n.set('App row y',FIRST_ROW),
        repeat(5,[
            n.call(PANEL,x,y,284,46,ROW_R,0x39393D),
            iff(NOT(eq(kind,'toggle')),[
                label(n.item('App labels',key),sub(x,130),y,96,.9)]),
            iff(eq(kind,'slide'),[
                label(div(rnd(mul(value,100)),100),sub(x,25),y,44,.84,'center')]),
            iff(AND(AND(eq(kind,'pick'),lt(x,214)),NOT(AND(eq(v('App panel slot'),8),eq(key,v('App popup'))))),[
                label(n.item('App names',add(mul(sub(key,1),4),value)),add(x,76),y,88,.98,'center'),
                iff(lt(x,119),[n.call(SYMBOL,'up',add(x,126),add(y,3.4),.61),n.call(SYMBOL,'down',add(x,126),sub(y,3.4),.61)])]),
            iff(AND(eq(kind,'action'),lt(x,124)),[n.call(SYMBOL,'next',add(x,122),y,.95)]),
            iff(OR(AND(eq(kind,'slide'),lt(x,265)),eq(kind,'toggle')),[
                costume('Reference photo'),n.set('UI art id',slot),n.call(PAINT,slot)]),
            n.change('App row',1),n.change('App index',1),n.change('App row y',-ROW_STEP)])]
    phase=v('App phase'); sy=v('App side y')
    # The sidebar grows from the Settings circle. Keep text and icons
    # within its current bounds while the right pane enters independently.
    return [iff(lt(x,392),[n.call(PANEL,x,0,304,300,OUTER_R,0x17171B)]),
        *dissolve(n,'settings',sx,sy,phase,add(1,mul(.45,phase))),
        iff(gt(phase,.58),[
            n.set('App entry',clamp1(mul(2.5,sub(phase,.58)))),
            n.set('App entry',smoothstep(v('App entry'))),
            *sprite_alpha(n,v('App entry')),
            n.set('App row y',add(sy,mul(119,phase))),
            n.call(SYMBOL,'back',sub(sx,mul(52,phase)),y,.94),label('Settings',sub(sx,mul(34,phase)),y,101,mul(1.31,phase)),
            n.set('App chip width',sub(n.item('w',1),2*SIDE_INSET)),
            n.set('App row',1),n.set('App row y',add(sub(sy,div(n.item('h',1),2)),
                add(SIDE_INSET+15.5,mul(5*SIDE_STEP,phase)))),repeat(len(PAGES),[
                n.set('App chip',0x35373F),
                iff(eq(v('App hit'),add(row,10)),[n.set('App chip',0x4A4C54)]),
                iff(eq(row,v('App requested')),[n.set('App chip',0x2468C9)]),
                n.call(PANEL,sx,y,v('App chip width'),mul(31,v('App entry')),mul(CHIP_R,v('App entry')),v('App chip')),
                n.call(BADGE,row,add(sub(sx,div(v('App chip width'),2)),BADGE_INSET+9.5),y,n.item('App page colors',row)),
                label(n.item('App page names',row),sub(sx,mul(31,phase)),y,78,mul(.95,phase)),
                n.call(SYMBOL,'next',add(sx,mul(49,phase)),y,.8),
                n.change('App row',1),n.change('App row y',mul(-SIDE_STEP,phase))]),
            n.set('UI ink opacity',1),ghost(0)]),
        iff(lt(x,382),body)]

def print_choices(n):
    # The normal renderer has already sampled slot 8. Replay its isolated
    # strokes above flat settings, never over the labels on the sidebar.
    v=n.v; j=v('App stroke'); cx=v('App pop x');cy=v('App pop y');p=v('App size')
    k=v('App option');y=v('App line y');w=v('App pop w');h=v('App pop h')
    sx=n.item('frameX',j); sy=n.item('frameY',j)
    incoming,alpha,travel=v('App incoming'),v('App row alpha'),v('App row travel')
    text_x=add(sub(cx,div(w,2)),30)
    return [iff(eq(v('App flat'),1),[
        n.set('App stroke',1),Node('pen_setPenSizeTo',{'SIZE':add(v('q'),.15)}),
        repeat(v('strokeCount'),[
            iff(gt(sx,0),[Node('pen_setPenColorToColor',{'COLOR':n.item('frameRGB',j)}),
                transparency(n.item('frameTransparency',j)),go(sub(sx,div(v('q'),2)),sy),Node('pen_penDown'),
                go(add(sx,div(v('q'),2)),sy),Node('pen_penUp')]),n.change('App stroke',1)]),transparency(0)]),
        iff(gt(p,.42),[
            n.set('App row alpha',clamp1(mul(sub(p,.42),2.08))),
            n.set('App incoming',clamp1(v('App child'))),
            n.set('App row travel',mul(16,v('App direction'))),
            n.set('App option',1),n.set('App line y',add(cy,mul(div(v('App option pitch'),2),sub(v('App count'),1)))),
            iff(gt(v('App hot'),.001),[
                n.call(LINE,cx,sub(y,mul(sub(v('App band'),1),v('App option pitch'))),
                       sub(w,17),sub(v('App option pitch'),5),0xEDF6FF,sub(100,mul(20,mul(alpha,v('App hot')))))]),
            repeat(v('App count'),[
                iff(lt(incoming,.999),[
                    *sprite_alpha(n,mul(alpha,sub(1,incoming))),
                    n.call(TITLE,n.item('UI choice labels',add(v('App old first'),k)),
                           text_x,add(y,mul(travel,incoming)),125,sub(.97,mul(.17,incoming)),'left')]),
                *sprite_alpha(n,mul(alpha,incoming)),
                iff(eq(v('App selected'),k),[
                    iff(eq(v('App panel slot'),8),[
                        n.call(SYMBOL,'check',sub(v('App carry x'),14),v('App carry y'),mul(.8,p))],[
                        n.call(SYMBOL,'check',add(sub(cx,div(w,2)),16),sub(y,mul(travel,sub(1,incoming))),.8)])]),
                iff(NOT(AND(eq(v('App panel slot'),8),eq(v('App selected'),k))),[
                    n.call(TITLE,n.item('UI choice labels',add(v('App first'),k)),text_x,sub(y,mul(travel,sub(1,incoming))),
                           minimum(125,sub(w,38)),add(.65,mul(.32,mul(alpha,incoming))),'left')]),
                iff(AND(eq(v('App popup'),32),eq(k,1)),[n.call(SYMBOL,'next',sub(add(cx,div(w,2)),17),y,.9)]),
                n.change('App option',1),n.change('App line y',mul(-1,v('App option pitch')))]),
            n.set('UI ink opacity',1),ghost(0)]),
        # Only one stamp of the current word. It takes over at the exact
        # inline position and returns there on dismissal or reselection.
        iff(eq(v('App panel slot'),8),[
            n.call(TITLE,v('App word'),v('App carry x'),v('App carry y'),116,morph(.98,.97,p),'left'),
            iff(lt(p,.83),[
                n.set('UI ink opacity',sub(1,div(p,.83))),ghost(mul(100,sub(1,v('UI ink opacity')))),
                *[n.call(SYMBOL,k,sub(add(cx,div(w,2)),12),add(v('App carry y'),dy),.61)
                  for k,dy in [('up',3.4),('down',-3.4)]],
                n.set('UI ink opacity',1),ghost(0)])])]

def draw(n):
    v=n.v;screen=v('App screen')
    def icon(i,k):
        return n.call(SYMBOL,k,n.item('x',i),n.item('y',i),div(mul(n.item('w',i),n.item('scaleX',i)),40))
    return [n.set('UI draw layer',0),n.set('UI ink opacity',1),ghost(0),
            iff(eq(screen,0),[icon(1,'settings'),*[
                iff(NOT(eq(v('App panel slot'),i)),[icon(i,symbol)],
                    dissolve(n,symbol,v('App pop x'),v('App pop y'),v('App size'),div(v('App diameter home'),40)))
                for i,symbol in [(5,'info'),(7,'more')]]]),
            iff(eq(screen,1),[n.call(ART),
                iff(gt(mul(v('App diameter home'),v('App dock neighbors')),2),[
                    icon(5,'info'),icon(7,'more')])]),iff(eq(screen,2),[icon(4,'back')]),
            iff(gt(v('App panel slot'),0),[n.call(PRINT)]),
            Node('pen_penUp'),Node('looks_hide'),ghost(0),transparency(0)]

def install_presentation(n,studio):
    v=n.v; b=n.blocks
    if not studio:
        # Retain the portable component's original startup and three shortcuts.
        n.declare(PANEL,('x','y','width','height','radius','color'),(0,0,284,46,10,'#39393D'))
        n.define(PANEL,panel(n),(269000,200))
        return
    constants(n)
    caption=next(k for k in procs(n,n.definition('UI foreground'),'procedures_call')
                 if b[k]['mutation']['proccode']=='UI passive caption %s')
    wrap_cond(n,b[caption]['parent'] if b[b[caption]['parent']]['opcode']=='control_if'
              else b[b[caption]['parent']]['parent'],NOT(eq(v('App running'),1)))
    # A small glyph costume gets fenced at the stage edge. Cull offscreen
    # letters while panels move so they cannot pile up in a vertical seam.
    ink=next(k for k in procs(n,n.definition(TEXT),'procedures_call')
             if b[k]['mutation']['proccode']=='UI artwork at x %s y %s')
    wrap_cond(n,b[ink]['parent'],OR(NOT(eq(v('App flat'),1)),
        lt(abs_(add(v('UI cx'),mul(sub(v('UI cursor x'),v('UI cx')),v('UI ink scale x')))),241)))
    names=[]
    for d in DATA:
        items=d[5].split('|') if kind(d[5])=='pick' else []
        names.extend(items+['']*(4-len(items)))
    for key,values in [('names',names),('finish light',[4,0,-8]),('finish alpha',[66,100,40]),
                       ('finish blur',[6,0,10]),('finish color',[1,1,2])]:
        n.target['lists'][n.storage('App '+key,True)[1]][1]=values
    definitions=[
        (PANEL,panel,('x','y','width','height','radius','color'),(0,0,284,46,10,'#39393D')),
        (DECODE,decode_tint,('color',),None),(BLEND,blend_tint,('start','end','amount'),None),
        (PICK,picker,('id','x','y','width','options','value','response','bounce'),(1,156,84,154,'Fine|Balanced|Fast',2,.34,.3)),
        (TITLE,text,('text','x','y','width','scale','align'),None),
        (SYMBOL,symbol,('name','x','y','scale'),None),
        (DOCK,home,('diameter','reflection','distortion','edge','highlight','light','tint','color','transparency','brightness','blur','quality','bounce'),
         (40,.5,1,1,1,-30,.05,'#364254',64,0,6,2,.3)),
        (KEY,shortcut,('index','value'),None),(RESET,reset_pose,(),None),
        (BADGE,badge,('index','x','y','color'),None),(ROWS,page,('section',),None),(OPEN,show,('source',),None),
        *[(key,fn,(),None) for key,fn in [(START,init),(SYNC,sync),(FRAME,layout),(EVENT,events),
              (ART,art),(PRINT,print_choices),(DRAW,draw),(DEMO,demo)]]]
    for code,_,args,defaults in definitions:n.declare(code,args,defaults)
    for j,(code,fn,_,_) in enumerate(definitions):
        n.define(code,fn(n),(269000+(j//4)*9500,200+(j%4)*11500))
    running=eq(v('App running'),1)
    hit=next(k for k in procs(n,n.definition('UI input'),'procedures_call')
             if b[k]['mutation']['proccode'].startswith('LG shape '))
    wrap_cond(n,b[hit]['parent'],OR(NOT(running),eq(v('App popup'),0)))
    def after(k,nodes):n.attach(k,nodes,b[k]['next'])
    def append(key,nodes):after(n.sequence(n.definition(key))[-1],nodes)
    def wrap(parent,nodes):
        old=b[parent]['next'];tail=b[old]['next']
        new=n.emit(iff(running,nodes,[]),parent)
        b[parent]['next']=new;b[new]['next']=tail;b[tail]['parent']=new
        b[new]['inputs']['SUBSTACK2']=[2,old];b[old]['parent']=new;b[old]['next']=None
    main=next(k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='procedures_call' and z['mutation']['proccode']=='UI begin')
    inp=b[b[main]['next']]['next']
    wrap(main,[n.call(FRAME)]);wrap(inp,[n.call(EVENT)])
    # Remove optical housings from the flat rows only after the normal input
    # and geometry passes. The thumb still reads the original material.
    render=next(k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='procedures_call'
                and z['mutation']['proccode']=='LG render' and b[z['parent']].get('mutation',{}).get('proccode')=='UI settle')
    insert_before(n,render,[iff(AND(running,eq(v('App flat'),1)),[n.replace('active',i,0) for i in (2,3,4,6)]+[
        iff(NOT(gt(mul(v('App diameter home'),v('App dock neighbors')),2)),[n.replace('active',5,0)])])])
    append('UI foreground',[iff(running,[n.call(DRAW)])])
    append('UI foreground signature',[iff(running,[
        n.set('preparedScene',join(v('preparedScene'),join('/',v(key)))) for key in
        ('App screen','App section','App hit','App popup','App reveal','App child','App page','App values key',
         'App selected','App column','App size','App carry x','App carry y','App side','App side y','App band','App hot')])])
    append(SYNC,[n.change('App values key',1)])
    bands=next(k for k in procs(n,n.definition('LG render'),'control_repeat') if b[k]['inputs'].get('TIMES')==[1,[4,'45']])
    insert_before(n,bands,[iff(AND(running,eq(v('App flat'),1)),[n.set('strokeTop',180),n.set('strokeBottom',-180)])])
    flag=main
    while b[flag]['parent']:flag=b[flag]['parent']
    after(b[flag]['next'],[n.set('App running',1),n.call(START)])
    for note in n.target['comments'].values():
        if note.get('blockId')==flag:
            note.update(text='START HERE • App layout calls Home menus, Settings page and Three shapes. H returns home. N opens the controls gallery. C opens the original Menu example. G opens the raw renderer.',height=260)
    for k,z in list(b.items()):
        if not isinstance(z,dict) or z['opcode']!='event_whenkeypressed':continue
        key=z['fields']['KEY_OPTION'][0]
        if key in ('n','g'):after(k,[n.set('App running',0),n.set('App flat',0)])
        if key=='r':after(b[k]['next'],[iff(running,[n.call(START)])])
        if key in ('1','2','3','space','m','p','b','q'):
            idx={'1':21,'2':21,'3':21,'space':22,'m':23,'p':24,'b':4,'q':5}[key]
            end=k
            while b[end]['next']:end=b[end]['next']
            after(end,[n.call(KEY,idx,v(DATA[idx-1][1]))])
    for key,active in [('h',1),('c',0)]:
        n.hat(key,Node('event_whenkeypressed',fields={'KEY_OPTION':[key,None]}),
              [n.set('App running',active),n.set('App flat',0),n.set('UI view',1),n.set('System demo',0),
               n.call('LG initialize'),*([iff(eq(n.length('App values'),len(DATA)),[*reset_navigation(n),n.call(SYNC)],[n.call(START)])] if active else [])],48,4200+active*550)
    from .settings_optics import install as install_settings_optics
    install_settings_optics(n)
