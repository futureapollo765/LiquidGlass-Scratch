"""Emit editable Scratch controls using the existing glass, pointer and spring passes."""
from .stable_pen import Node, arg, iff, go, transparency
from .ui_components import (UIProgram, AND, NOT, OR, abs_, add, div, eq, gt, join, length,
                            letter, lt, maximum, minimum, mul, repeat, rnd, signature, sub)
from .menu_layers import insert_before, procs
from .menu_timing import SOLVE
from .shared_motion import RESPONSE, TRACK, install as install_motion

NAV, TABS, SIDE, SEG = 'Navigation Bar', 'Tab Bar', 'Sidebar', 'Segmented Control'
SLIDE, SWITCH, METER = 'Slider', 'Toggle', 'Progress View'
CHOICES = (TABS, SIDE, SEG)
MATERIAL = ('distortion', 'tint color', 'transparency', 'brightness', 'blur', 'quality', 'bounce', 'response')
FINISH = (1, '#324965', 56, 1, 6, 2, .23, RESPONSE)
RECT = ('id', 'x', 'y', 'width', 'height')
FIELDS = {
    NAV: ('title', 'leading', 'trailing'),
    TABS: ('items', 'value'), SIDE: ('items', 'value'), SEG: ('items', 'value'),
    SLIDE: ('label', 'value', 'minimum', 'maximum', 'step', 'continuous', 'axis'),
    SWITCH: ('label', 'value', 'style', 'on color', 'switch scale'), METER: ('label', 'value', 'minimum', 'maximum', 'axis')
}
DEFAULT = {
    NAV: (2, 0, 140, 334, 46, 'Display', 'Sidebar', 'More'),
    TABS: (1, 0, -140, 346, 62, 'Display|Glass|Motion', 1),
    SIDE: (1, -158, 0, 126, 300, 'Display|Glass|Motion', 1),
    SEG: (5, 0, -56, 334, 48, 'Blue|Graphite|Violet', 1),
    SLIDE: (3, 0, 68, 334, 62, 'Brightness', 50, 0, 100, 1, 1, 'horizontal'),
    SWITCH: (4, 0, 2, 334, 52, 'Grid', 0, 'row', '#34C759', 100),
    METER: (6, -46, 0, 174, 62, 'Level', 50, 0, 100, 'horizontal')
}
NAMES = {k: (*RECT, *names, *(('enabled',) if k != METER else ()), *MATERIAL)
         for k, names in FIELDS.items()}
API = {kind: signature(kind, names) for kind, names in NAMES.items()}
REGISTER = 'UI register control %s at %s'
SURFACE_NAMES = (*RECT, 'min width', 'min height', 'shape', 'radius', 'label', 'enabled', *MATERIAL,
                 'is switch', 'style', 'on color', 'switch scale')
SURFACE = signature('UI control surface', SURFACE_NAMES)
PARSE = 'UI read choices %s'
STEP = 'UI track controls'
MOTION = 'UI animate control %s'
INPUT = 'UI track control %s'
PAINT = 'UI paint control %s'
LENS = 'UI thumb x %s y %s width %s height %s'
LINE = 'UI capsule x %s y %s width %s height %s color %s transparency %s'
DRAW_ITEMS = 'UI paint choices %s'
DRAW_SLIDER = 'UI paint track %s'
DRAW_NAV = 'UI paint navigation %s'
TEXT = 'UI text %s x %s y %s width %s align %s'
FIRE = 'UI fire %s action %s path %s'
WASH = 'UI wash x %s y %s width %s height %s tone %s'
SLOTS = ('control', 'value', 'preview', 'initial', 'identity', 'minimum', 'maximum', 'step',
         'axis', 'continuous', 'enabled', 'first choice', 'choices', 'leading', 'trailing',
         'indicator', 'momentum', 'lift', 'lift speed', 'bounce', 'stretch', 'fresh', 'response', 'accent', 'capsule', 'rail', 'rail x',
         'dye', 'dye speed', 'lift time', 'lens pull', 'pull speed', 'scrubbing')
HELPERS = {SURFACE: SURFACE_NAMES, REGISTER: ('kind','slot'), PARSE: ('items',), STEP: (), INPUT: ('slot',),
           PAINT: ('slot',), LENS: ('x','y','width','height'), LINE: ('x','y','width','height','color','transparency'),
           DRAW_ITEMS: ('slot',), DRAW_SLIDER: ('slot',), DRAW_NAV: ('slot',), MOTION: ('slot',)}

def slot_ops(n, i):
    return (lambda key: n.item('UI '+key,i), lambda key,v: n.replace('UI '+key,i,v))


def sidebar_diameter(height,count):
    # A 24 px outer corner surrounds an 18 px end cap with 6 px padding.
    # A crowded sidebar reduces both radii by the same amount.
    return minimum(36,div(sub(height,12),maximum(1,count)))


def reset(n):
    return [*[n.clear('UI '+key) for key in SLOTS],
            repeat(8,[n.add('UI '+key, '' if key in ('identity','control') else 0) for key in SLOTS]),
            n.clear('UI choice labels'), n.set('UI grab inset',0),n.set('UI motion clock',Node('sensing_timer'))]


def parse(n):
    v=n.v
    return [n.set('UI option text',join(arg('items'),'|')),n.set('UI token',''),n.set('UI token index',1),
            repeat(length(v('UI option text')),[
                n.set('UI token letter',letter(v('UI token index'),v('UI option text'))),
                iff(eq(v('UI token letter'),'|'),[
                    iff(gt(length(v('UI token')),0),[n.add('UI choice labels',v('UI token'))]),n.set('UI token','')],
                    [n.set('UI token',join(v('UI token'),v('UI token letter')))]),
                n.change('UI token index',1)])]


def surface(n):
    """One native material and geometry setup shared by both control families."""
    v=n.v; a=arg; i=v('UI slot'); _,put=slot_ops(n,i)
    from .switch_optics import prepare
    glass=next(c for c in n.procs if c.startswith('Glass %s x '))
    return [n.set('UI slot',rnd(a('id'))),*n.clip('UI slot',1,8),
          n.set('UI span w',abs_(a('width'))), n.set('UI span h',abs_(a('height'))),
          *n.clip('UI span w',a('min width'),440), *n.clip('UI span h',a('min height'),300),
          iff(eq(a('is switch'),1),prepare(n,i)),
          n.call(glass,i,a('x'),a('y'),v('UI span w'),v('UI span h'),a('shape'),
                 a('radius'),.5,a('distortion'),1,.92,
                 -30,.055,0,0,0,18,.85,0,0,a('quality'),a('tint color'),a('transparency'),
                 a('brightness'),a('blur')),
          put('label',a('label')),put('enabled',a('enabled')),
          n.set('UI response bounce',a('bounce')),*n.clip('UI response bounce',0,.7),
          n.set('UI response time',a('response')),*n.clip('UI response time',0,4),
          put('bounce',v('UI response bounce')),put('response',v('UI response time'))]


def surface_call(n, width, height, shape, radius, label, enabled, switch=False):
    return n.call(SURFACE,*map(arg, RECT),width,height,shape,radius,label,enabled,*map(arg,MATERIAL),
                  *((1,arg('style'),arg('on color'),arg('switch scale')) if switch else (0,'','',0)))


def wrapper(n,kind):
    v=n.v; a=arg; i=v('UI slot'); get,put=slot_ops(n,i)
    label='items' if kind in CHOICES else ('title' if kind==NAV else 'label')
    body=[surface_call(n,{SWITCH:88,NAV:152,SIDE:72}.get(kind,60),52 if kind in (SLIDE,METER) else 44,
                       2 if kind in (SWITCH,TABS,SEG) else 1,{SIDE:24,SLIDE:22,METER:22}.get(kind,32),
                       a(label),a('enabled') if kind!=METER else 0,kind==SWITCH),
          put('axis',a('axis') if kind in (SLIDE,METER)
                                         else ('vertical' if kind==SIDE else 'horizontal'))]
    if kind in CHOICES:
        body += [put('first choice',n.length('UI choice labels')),n.call(PARSE,a('items')),
                 put('choices',sub(n.length('UI choice labels'),get('first choice'))),
                 put('minimum',1),put('maximum',maximum(1,get('choices')))]
        if kind==SIDE:
            body += [n.replace('tr',i,add(6,div(sidebar_diameter(n.item('th',i),get('choices')),2)))]
    elif kind == NAV:
        body += [put('leading',a('leading')),put('trailing',a('trailing')),put('minimum',0),put('maximum',2)]
    elif kind in (SLIDE,METER):
        body += [put('minimum',minimum(a('minimum'),a('maximum'))),put('maximum',maximum(a('minimum'),a('maximum')))]
    else:
        body += [put('minimum',0),put('maximum',1)]
    body += [put('step',abs_(a('step')) if kind==SLIDE else (0 if kind==METER else 1)),
             put('continuous',a('continuous') if kind==SLIDE else 0),
             n.set('UI supplied',a('value') if kind!=NAV else 0),
             n.call(REGISTER,kind,i)]
    return body


def register(n):
    i=arg('slot'); k=arg('kind'); v=n.v; get,put=slot_ops(n,i)
    # Keep an ID's local state until its binding changes. Tabs and sidebar can
    # exchange the same ID without disturbing the current section.
    return [put('live',1),put('kind',k),put('control',k),
            n.replace('x',i,n.item('tx',i)),n.replace('y',i,n.item('ty',i)),
            n.replace('vx',i,0),n.replace('vy',i,0),
            n.set('UI family',k),iff(eq(k,SIDE),[n.set('UI family',TABS)]),
            *([] if n.exporting else [iff(eq(v('App flat'),1),[
                n.set('UI family',join(v('UI family'),v('App section')))])]),
            put('fresh',0),
            iff(NOT(eq(get('identity'),v('UI family'))),[
                put('fresh',1),put('identity',v('UI family')),put('momentum',0),
                put('lift',0),put('lift speed',0),put('stretch',0),put('lift time',0),
                put('dye speed',0),put('lens pull',0),put('pull speed',0),put('scrubbing',0)]),
            iff(OR(eq(get('fresh'),1),OR(eq(k,METER),NOT(eq(get('initial'),v('UI supplied'))))),
                [put('initial',v('UI supplied')),put('value',v('UI supplied'))])]


def tracking(n):
    v=n.v; i=v('UI control id'); get,_=slot_ops(n,i)
    # Sign all mutable artwork, including values that change with a stationary mouse.
    fields=('dye','indicator','stretch','lift','preview','enabled','axis','leading','trailing','choices','capsule','accent','rail')
    return [n.set('UI motion now',Node('sensing_timer')),
            n.set('UI motion dt',sub(v('UI motion now'),v('UI motion clock'))),
            n.set('UI motion clock',v('UI motion now')),
            iff(lt(v('UI motion dt'),0),[n.set('UI motion dt',0)]),
            n.set('UI control id',1),n.set('UI control paint',''),
            repeat(8,[iff(NOT(eq(get('control'),'')),[
                n.call(INPUT,i),
                *[n.set('UI control paint',join(v('UI control paint'),join('/',get(f)))) for f in fields]],
                [n.replace('UI identity',i,'')]),
                n.change('UI control id',1)])]


def track(n):
    v=n.v; i=arg('slot'); get,put=slot_ops(n,i); k=get('control')
    x=v('UI pointer x'); y=v('UI pointer y'); edge=v('UI edge'); hot=eq(i,v('UI hover id'))
    start=eq(edge,1); end=eq(edge,0); held=eq(v('UI held'),1)
    switch=eq(k,SWITCH); slider=eq(k,SLIDE); nav=eq(k,NAV)
    lo=get('minimum'); hi=get('maximum'); rng=v('UI distance')
    val=v('UI candidate'); axis=v('UI axis point'); span=v('UI runway')
    target=v('UI destination'); pos=get('indicator')
    cx=n.item('tx',i); cy=n.item('ty',i); w=n.item('tw',i); h=n.item('th',i)
    release=AND(end,held)
    choice=OR(eq(k,SEG),eq(k,TABS))
    # Coordinates are directed, lengths are always unsigned. A centered thumb
    # retains the offset where the mouse first went down, including on reversal.
    pointer=[
        n.set('UI axis point',sub(x,cx)),n.set('UI runway',sub(w,44)),
        iff(eq(get('axis'),'vertical'),[n.set('UI axis point',sub(y,cy)),n.set('UI runway',sub(h,44))]),
        iff(switch,[n.set('UI axis point',sub(x,get('rail x'))),n.set('UI runway',mul(22/64,get('rail')))]),
        iff(AND(NOT(slider),NOT(switch)),[
            n.set('UI runway',sub(w,12)),
            iff(eq(k,SIDE),[n.set('UI runway',sub(sub(h,12),sidebar_diameter(h,get('choices')))),
                            n.set('UI axis point',sub(cy,y))],
                [n.set('UI runway',mul(span,div(rng,add(rng,1))))])]),
        n.set('UI runway',maximum(1,span)),
        iff(start,[n.set('UI grab inset',0),
                   n.set('UI contact delta',sub(axis,mul(sub(pos,.5),span))),
                   iff(OR(AND(choice,lt(abs_(v('UI contact delta')),div(span,mul(2,rng)))),
                          OR(AND(slider,lt(abs_(v('UI contact delta')),18.5)),
                          AND(switch,lt(abs_(v('UI contact delta')),mul(19/64,get('rail')))))),
                       [n.set('UI grab inset',v('UI contact delta'))])]),
        n.set('UI destination',add(.5,div(sub(axis,v('UI grab inset')),span))),
        n.set('UI raw drag',target),*n.clip('UI destination',0,1),
        # Keep excess travel out of the exposed value. The switch can cross
        # the rail ends, with progressively stronger resistance on long pulls.
        iff(AND(switch,eq(v('UI moved'),1)),[
            n.set('UI excess',sub(v('UI raw drag'),target)),
            n.set('UI flex',div(mul(.48,v('UI excess')),add(1,abs_(v('UI excess')))))]),
        iff(AND(switch,eq(v('UI moved'),0)),[
            n.set('UI destination',get('value')),
            iff(AND(end,hot),[n.set('UI destination',sub(1,get('value')))])]),
        iff(AND(switch,gt(abs_(sub(y,cy)),mul(28/64,get('rail')))),[n.set('UI destination',get('value')),n.set('UI flex',0)]),
        n.set('UI candidate',add(lo,mul(rng,target))),
        iff(gt(get('step'),0),[
            iff(eq(target,1),[n.set('UI candidate',hi)],
                [n.set('UI candidate',add(lo,mul(get('step'),rnd(div(sub(val,lo),get('step'))))))]),
            n.set('UI candidate',div(rnd(mul(val,1000000)),1000000)),*n.clip('UI candidate',lo,hi)]),
        iff(OR(slider,AND(choice,eq(v('UI moved'),0))),[
            n.set('UI destination',div(sub(val,lo),rng))]),
        iff(AND(OR(end,eq(get('continuous'),1)),NOT(eq(val,get('value')))),[
            put('value',val),n.set('UI control action',get('label')),
            iff(eq(length(get('label')),0),[n.set('UI control action',k)]),
            iff(AND(NOT(slider),NOT(switch)),[
                n.set('UI control action',n.item('UI choice labels',add(get('first choice'),val)))]),
            n.call(FIRE,i,v('UI control action'),val)])]
    nav_input=[
        n.set('UI zone',0),
        iff(lt(x,sub(cx,mul(w,.24))),[n.set('UI zone',1)]),
        iff(gt(x,add(cx,mul(w,.24))),[n.set('UI zone',2)]),
        iff(hot,[n.set('UI hover row',v('UI zone'))]),
        iff(AND(held,start),[n.set('UI nav origin',v('UI zone'))]),
        iff(AND(release,AND(hot,eq(v('UI zone'),v('UI nav origin')))),[
            *[iff(AND(eq(v('UI zone'),z),gt(length(get(name)),0)),[
                put('value',z),n.call(FIRE,i,get(name),z)]) for z,name in [(1,'leading'),(2,'trailing')]]])]
    return [n.set('UI distance',sub(hi,lo)),n.set('UI candidate',add(0,get('value'))),
            *n.clip('UI candidate',lo,hi),
            iff(AND(eq(get('step'),1),NOT(slider)),[n.set('UI candidate',rnd(val))]),
            put('value',val),n.set('UI destination',div(sub(val,lo),maximum(.000000001,rng))),
            iff(eq(get('fresh'),1),[put('indicator',target),put('dye',target)]),
            n.set('UI flex',0),
            n.set('UI held',0),
            iff(AND(eq(v('UI pressed id'),i),eq(get('enabled'),1)),[n.set('UI held',1)]),
            iff(nav,[iff(OR(hot,held),nav_input)],[iff(AND(held,gt(rng,0)),pointer)]),
            iff(OR(end,NOT(held)),[n.set('UI destination',div(sub(get('value'),lo),maximum(.000000001,rng))),
                                     n.set('UI candidate',get('value'))]),
            put('preview',val),
            n.call(MOTION,i)]


def animate(n):
    # Every visible channel carries its own velocity into the same solution
    # as Menu and Button. A tap's timer only selects the lift target.
    v=n.v; i=arg('slot'); get,put=slot_ops(n,i)
    k=get('control'); switch=eq(k,SWITCH); slider=eq(k,SLIDE)
    choice=OR(eq(k,TABS),eq(k,SEG))
    down=AND(eq(v('UI held'),1),NOT(eq(v('UI edge'),0)))
    pos=get('indicator'); target=v('UI destination'); response=get('response')
    dt=v('UI motion dt'); duration=v('UI duration')
    def spring(field,rate,goal,seconds):
        return [n.call(SOLVE,get(field),get(rate),goal,seconds,get('bounce'),dt),
                put(field,v('UI spring p')),put(rate,v('UI spring v'))]
    return [
        n.set('UI pressure',0),n.set('UI duration',response),
        iff(AND(eq(v('UI hover id'),i),AND(eq(get('enabled'),1),eq(k,SIDE))),
            [n.set('UI pressure',.26)]),
        iff(AND(down,eq(v('UI edge'),1)),[
            iff(OR(switch,choice),[put('lift time',mul(.60,response))])]),
        iff(OR(down,gt(get('lift time'),0)),[n.set('UI pressure',1)]),
        iff(gt(get('lift time'),0),[put('lift time',sub(get('lift time'),dt))]),
        iff(NOT(gt(response,0)),[put('lift time',0),iff(NOT(down),[n.set('UI pressure',0)])]),
        *spring('lift','lift speed',v('UI pressure'),response),
        iff(switch,[
            # The track changes state at the detent, even during overtravel.
            *spring('dye','dye speed',get('preview'),response),
            iff(down,[n.change('UI destination',v('UI flex'))])]),
        iff(AND(down,eq(v('UI moved'),1)),[n.set('UI duration',mul(TRACK,response))]),
        # A track click slides with the full response. Shorten the period
        # only after the pointer drags, then carry it through release.
        iff(slider,[
            iff(down,[put('scrubbing',v('UI moved'))]),
            iff(eq(get('scrubbing'),1),[n.set('UI duration',mul(TRACK/2,response))])]),
        n.set('UI last center',pos),
        *spring('indicator','momentum',target,duration),
        iff(AND(NOT(down),AND(eq(pos,target),eq(get('momentum'),0))),[put('scrubbing',0)]),
        iff(OR(OR(slider,switch),OR(choice,eq(k,SIDE))),lens_pull(n))]


def lens_pull(n):
    # Keep 0.7.4's signed speed input and reciprocal axis scale. Use the
    # shared grip spring in place of the old exponential catch-up. Convert
    # to a magnitude only after integration so reversing unwinds the pull.
    v=n.v; i=arg('slot'); get,put=slot_ops(n,i)
    k=get('control'); span=v('UI motion span'); base=v('UI lens length')
    pull=get('lens pull'); drive=v('UI lens drive'); dt=v('UI motion dt')
    return [n.set('UI motion span',sub(n.item('tw',i),44)),n.set('UI lens length',57),
            iff(eq(get('axis'),'vertical'),[n.set('UI motion span',sub(n.item('th',i),44))]),
            iff(eq(k,SWITCH),[n.set('UI motion span',mul(22/64,get('rail'))),
                              n.set('UI lens length',mul(58/64,get('rail')))]),
            iff(gt(get('choices'),0),[
                iff(OR(eq(k,TABS),eq(k,SEG)),[
                    n.set('UI lens length',div(sub(n.item('tw',i),12),get('choices'))),
                    n.set('UI motion span',mul(base,sub(get('choices'),1)))])]),
            n.set('UI motion speed',div(mul(sub(get('indicator'),v('UI last center')),span),maximum(.001,dt))),
            n.set('UI lens drive',mul(mul(.08,.095),v('UI motion speed'))),
            *n.clip('UI lens drive',mul(-.10,base),mul(.10,base)),
            # A resumed frame can jump all the way to rest. Its displacement
            # took place before the pause and must not start another stretch.
            iff(OR(NOT(gt(get('response'),0)),gt(dt,get('response'))),
                [n.set('UI lens drive',0)]),
            n.call(SOLVE,pull,get('pull speed'),drive,mul(TRACK,get('response')),get('bounce'),dt),
            put('lens pull',v('UI spring p')),put('pull speed',v('UI spring v')),
            n.set('UI strain',div(abs_(pull),maximum(4,div(base,2)))),
            *n.clip('UI strain',0,.135),
            iff(AND(eq(k,SWITCH),gt(v('UI strain'),.085)),[n.set('UI strain',.085)]),
            put('stretch',v('UI strain'))]


def install(n,studio):
    from .system_paint import paint, draw_items, draw_slider, draw_nav, capsule, lens
    from .system_demo import install_demo
    from .switch_optics import install as install_switch
    for k,code in API.items():
        n.declare(code,NAMES[k],(*DEFAULT[k],*((1,) if k!=METER else ()),*FINISH))
    for code,names in HELPERS.items(): n.declare(code,names)
    install_switch(n)
    defs={**{code:wrapper(n,k) for k,code in API.items()},SURFACE:surface(n),REGISTER:register(n),PARSE:parse(n),
          STEP:tracking(n),INPUT:track(n),MOTION:animate(n),PAINT:paint(n),LINE:capsule(n),DRAW_ITEMS:draw_items(n),
          DRAW_SLIDER:draw_slider(n),DRAW_NAV:draw_nav(n),LENS:lens(n)}
    for j,(code,body) in enumerate(defs.items()):
        n.define(code,body,(236000+6500*(j//6),200+8000*(j%6)))
    def append(name,body): n.attach(n.sequence(n.definition(name))[-1],body,None)
    append('UI reset',reset(n))
    append('UI begin',[n.clear('UI choice labels'),n.set('UI control id',1),
                       repeat(8,[n.replace('UI control',n.v('UI control id'),''),n.change('UI control id',1)])])
    insert_before(n,n.sequence(n.definition('UI input'))[-1],[n.call(STEP)])
    append('UI foreground signature',[n.set('preparedScene',join(n.v('preparedScene'),n.v('UI control paint')))])
    root=next(k for k in procs(n,n.definition('UI foreground'),'procedures_call')
              if n.blocks[k]['mutation']['proccode']=='UI draw menu root')
    parent=n.blocks[root]['parent']
    n.attach(parent,[iff(NOT(eq(n.item('UI control',n.v('UI art id')),'')),
                         [n.call(PAINT,n.v('UI art id'))])],n.blocks[parent]['next'])
    install_demo(n,studio)
    from .presentation import install_presentation
    install_presentation(n,studio)
    install_motion(n,studio)


def apply_system_controls(target,studio):
    n=UIProgram(target,exporting=not studio)
    if STEP not in n.procs: install(n,studio)
