"""Keyboard focus, inline filtering and disclosure rows for native Scratch."""
from string import ascii_lowercase, digits
from .catalog import SEARCH, ENTRY, bound, choice, space, spring
from .catalog_art import ARC, WHITE, label
from .disclosure import DISCLOSURE
from .menu_layers import clamp1, insert_before, mix, sprite_alpha
from .menu_timing import SOLVE
from .stable_pen import Node, arg, iff
from .system_controls import FIRE, LINE, STEP, slot_ops
from .ui_components import (ACTIVATION_BROADCAST, AND, NOT, OR, abs_, add, div, eq, floor,
                            gt, join, length, letter, lt, maximum, minimum, mul, repeat, sub, until)
from .grid_rows import mod

FIND = 'UI search input %s'
FIELD = 'UI draw search %s'
OUTLINE = 'UI outline input %s'
ROWS = 'UI draw outline %s'
TYPE = 'UI type %s'
SEGMENT = 'UI characters %s start %s count %s'
FOCUS, KEYS, REQUEST = 'UI text focus', 'UI typed keys', 'UI keyboard'
LIMIT = 64
OPEN, DEPTH, PARENT = 'UI expanded rows', 'UI row depth', 'UI ancestor'
P, SPEED, SHOW, POS = 'UI unfold', 'UI unfold speed', 'UI matching', 'UI row ordinate'
CHILD, FOLDED = 'UI first child', 'UI filter folded'
STATE = (OPEN, DEPTH, PARENT, P, SPEED, SHOW, POS, CHILD, FOLDED)
ACCENT = 0x49B6FF
TEMP = 'UI substring'


def contains(text, part):
    return Node('operator_contains', {'STRING1': text, 'STRING2': part})


def sign(n, value):
    return n.set('UI control paint', join(n.v('UI control paint'), join('/', value)))


def keyboard(n):
    """A hat per printable Scratch key also captures taps shorter than a render.

    When a field is active, the old launcher shortcuts route their keystroke
    to that field. The keyboard prompt also accepts paste and touch input.
    """
    v,b = n.v,n.blocks
    left = 398000  # Separate keyboard stacks from UI draw presented control.
    n.declare(TYPE, ('key',))
    n.define(TYPE, [iff(AND(gt(v(FOCUS), 0), eq(v(REQUEST), 0)), [n.add(KEYS, arg('key'))])],
             (left, 100))
    hats = {z['fields']['KEY_OPTION'][0]: k for k,z in b.items()
            if isinstance(z,dict) and z['opcode']=='event_whenkeypressed'}
    keys = {c:c for c in ascii_lowercase + digits}
    keys.update({'space':' ', 'left arrow':'erase', 'right arrow':'submit'})
    for j,(key,token) in enumerate(keys.items()):
        node = n.call(TYPE, token)
        if key in hats:
            parent = hats[key]
            old = b[parent]['next']
            wrap = n.emit(iff(gt(v(FOCUS),0), [node], []), parent)
            b[parent]['next'] = wrap
            b[wrap]['inputs']['SUBSTACK2'] = [2,old]
            b[old]['parent'] = wrap
        else:
            n.hat('search '+key, Node('event_whenkeypressed', fields={'KEY_OPTION':[key,None]}),
                  [node], left + 940*(j%6), 1100 + 520*(j//6))
    # The Scratch VM understands "enter" but the event dropdown doesn't
    # offer it. Plug a reporter into the native key sensor and preserve
    # the editable Space shadow, exactly as the editor does on a drop.
    sense=Node('sensing_keypressed',{'KEY_OPTION':join('ent','er')})
    hat=n.hat('submit',Node('event_whenkeypressed',fields={'KEY_OPTION':['any',None]}),
              [iff(sense,[n.call(TYPE,'submit')])],left+2000,5300)
    sensor=b[b[hat]['next']]['inputs']['CONDITION'][1]
    shadow=n.emit(Node('sensing_keyoptions',fields={'KEY_OPTION':['space',None]},shadow=True),sensor)
    key_input=b[sensor]['inputs']['KEY_OPTION']
    key_input[:]=[3,key_input[1],shadow]
    # Sensing > ask waits in another native stack. The Pen loop remains live.
    n.hat('text entry', Node('event_whenbroadcastreceived', fields={
        'BROADCAST_OPTION':[ACTIVATION_BROADCAST,n.bids[ACTIVATION_BROADCAST]]}),
        [iff(eq(v(REQUEST),1), [n.set(REQUEST,2),
            Node('sensing_askandwait', {'QUESTION':n.item('UI label',v(FOCUS))}),
            n.set(REQUEST,3)])], left,5300)
    first = n.sequence(n.definition(STEP))[0]
    focus = v(FOCUS)
    kind = n.item('UI control',focus)
    valid = AND(OR(eq(kind, SEARCH),eq(kind,ENTRY)), eq(n.item('UI enabled',focus),1))
    blur = AND(eq(v('UI edge'),1),NOT(eq(v('UI hover id'),focus)))
    insert_before(n, first, [iff(AND(gt(focus,0),OR(NOT(valid),AND(blur,eq(v(REQUEST),0)))),
                                [n.set(FOCUS,0),n.clear(KEYS),n.set(REQUEST,0)])])


def search(n):
    v,i = n.v, arg('slot')
    get,put = slot_ops(n,i)
    x,y,w,h = space(n,i)
    text,code = v('UI edit'), v('UI type code')
    focus, active = v(FOCUS), eq(v(FOCUS), i)
    hot = eq(v('UI hover id'),i)
    dx = sub(v('UI pointer x'),x)
    right = sub(div(w,2),dx)
    tap = AND(AND(eq(v('UI edge'),0),eq(v('UI pressed id'),i)),eq(v('UI moved'),0))
    clear = AND(gt(length(text),0), lt(right, add(35,mul(55,get('indicator')))))
    action = v('UI text action')
    submit = v('UI accept text')
    return [n.set('UI text action',''),n.set('UI edit',get('value')),n.set('UI accept text','Search'),
        iff(eq(get('kind'),ENTRY),[n.set('UI accept text','Submit')]),
        iff(eq(get('fresh'),1), [put('indicator',0),put('momentum',0)]),
        iff(AND(eq(get('enabled'),1),hot), [
            put('part',1),
            iff(lt(add(dx,div(w,2)),32),[put('part',2)]),
            iff(clear,[put('part',3)]),
            iff(AND(active,lt(right,mul(56,clamp1(get('indicator'))))),[put('part',4)]),
            iff(tap,[
                n.set(FOCUS,i),
                iff(eq(get('part'),2),[n.set(REQUEST,1),n.set('UI text action','Keyboard')]),
                iff(eq(get('part'),3),[n.set('UI edit',''),n.set('UI text action','Clear')]),
                iff(eq(get('part'),4),[n.set(FOCUS,0),n.set('UI text action',submit),
                    iff(eq(get('kind'),SEARCH),[n.set('UI edit',''),n.set('UI text action','Cancel')])])])]),
        iff(active, [
            iff(eq(v(REQUEST),3),[
                n.set('UI edit',Node('sensing_answer')),n.set(REQUEST,0),n.set(FOCUS,0),
                n.set('UI text action',submit)]),
            repeat(n.length(KEYS),[
                n.set('UI type code',n.item(KEYS,1)),n.list_op('data_deleteoflist',KEYS,INDEX=1),
                iff(active,[
                    n.set('UI text action','Change'),
                    iff(eq(code,'submit'),[n.set(FOCUS,0),n.set('UI text action',submit)],[
                        iff(eq(code,'erase'),[n.call(SEGMENT,text,1,sub(length(text),1)),n.set('UI edit',v(TEMP))],
                            [iff(lt(length(text),get('maximum')),[n.set('UI edit',join(text,code))])])])])])]),
        iff(gt(length(text),get('maximum')),[n.call(SEGMENT,text,1,get('maximum')),n.set('UI edit',v(TEMP))]),
        put('value',text),iff(gt(length(action),0),[n.call(FIRE,i,action,text)]),
        *spring(n,get,put,'indicator','momentum',mul(1,active)),
        n.set('UI query width',mix(n.item('tw',i),get('panel span'),get('indicator'))),
        *n.clip('UI query width',138,440),
        n.replace('tw',i,v('UI query width')), n.replace('w',i,v('UI query width')),
        put('window',mul(active,lt(mod(v('UI motion now'),1),.58))),
        sign(n,focus)]


def search_paint(n):
    v,i = n.v,arg('slot')
    get,_ = slot_ops(n,i)
    x,y,w,h = space(n,i)
    left,end = sub(x,div(w,2)),add(x,div(w,2))
    t = clamp1(get('indicator'))
    text = get('value')
    start = add(left,35)
    width = v('UI query room')
    ink = v('UI ink strength')
    tail = v('UI query tail')
    search_icon=[
        n.set('UI end title','Cancel'),
        n.call(ARC,add(left,17),add(y,1.5),add(5.2,mul(.75,eq(get('part'),2))),1,WHITE),
        n.set('UI handle dot',0),repeat(5,[
            n.call(LINE,add(add(left,21),v('UI handle dot')),sub(sub(y,2.5),v('UI handle dot')),2,2,WHITE,0),
            n.change('UI handle dot',1)])]
    # A keyboard keycap identifies the same native text prompt on the
    # general-purpose field. The space bar and keys use the Pen extension.
    dot=v('UI handle dot')
    keyboard_icon=[
        n.set('UI end title','Done'),
        n.call(LINE,add(left,18),y,23,16,WHITE,sub(76,mul(14,eq(get('part'),2)))),
        n.set('UI handle dot',0),repeat(6,[
            n.call(LINE,add(add(left,13.5),mul(4.5,mod(dot,3))),sub(add(y,3.5),mul(3.5,floor(div(dot,3)))),
                   2.1,2.1,WHITE,0),n.change('UI handle dot',1)]),
        n.call(LINE,add(left,18),sub(y,3.7),11,1.5,WHITE,0)]
    return [
        n.set('UI query room',sub(w,add(72,mul(55,t)))),
        iff(eq(get('kind'),ENTRY),keyboard_icon,search_icon),
        iff(gt(length(text),0), [
            n.set('UI query tail',text),
            iff(gt(length(text),floor(div(width,9))), [
                n.call(SEGMENT,text,add(1,sub(length(text),floor(div(width,9)))),floor(div(width,9))),
                n.set('UI query tail',v(TEMP))]),
            label(n,tail,start,y,width,.93,'left'),
            n.set('UI caret',add(start,mul(.93,v('UI measured')))),
            n.set('UI clear x',sub(end,add(18,mul(55,t)))),
            n.call(LINE,v('UI clear x'),y,17,17,WHITE,sub(75,mul(20,eq(get('part'),3)))),
            label(n,'×',v('UI clear x'),y,15,.95)],[
            *sprite_alpha(n,mul(.66,ink)),label(n,get('label'),add(start,3),y,add(width,16),.93,'left'),
            n.set('UI caret',start)]),
        iff(eq(get('window'),1),[n.call(LINE,add(v('UI caret'),1),y,1.75,18,ACCENT,0)]),
        iff(gt(t,.32), [*sprite_alpha(n,mul(ink,t)),label(n,v('UI end title'),sub(end,33),y,49,
                     add(.77,mul(.06,eq(get('part'),4))))])]


def outline(n):
    """Build a preorder forest. Reverse filtering keeps all matched ancestors.

    Expansion state belongs to each stable row, separately from its visibility.
    A filter can expose a closed branch without changing the user's choices.
    """
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    x,y,w,h = space(n,i)
    base=mul(sub(i,1),LIMIT)
    key=v('UI node')
    j=v('UI record')
    level=v('UI depth')
    parent=v('UI parent row')
    raw=v('UI outline token')
    current=add(get('first choice'), j)
    count,pitch=get('choices'),get('step')
    filtering=gt(length(get('detail')),0)
    enabled=eq(get('enabled'),1)
    hot=AND(enabled,eq(v('UI hover id'),i))
    start=eq(v('UI edge'),1)
    end=eq(v('UI edge'),0)
    held=AND(enabled,eq(v('UI pressed id'),i))
    dragging=AND(held,eq(v('UI moved'),1))
    total=v('UI outline sum')
    height=v('UI node step')
    amount=n.item(P,key)
    origin=sub(add(y,div(h,2)),6)
    track=get('indicator')
    max_scroll=v('UI last scroll')
    reset=OR(eq(get('fresh'),1),OR(NOT(eq(get('button action'),get('trailing'))),
                                  NOT(eq(get('wrap'),get('leading')))))
    # Parse only leading > marks. A literal > within a title stays in the label.
    scan=[n.set('UI outline token',choice(n,get,j)),n.set('UI depth',0),
          until(NOT(eq(letter(add(level,1),raw),'>')),[n.change('UI depth',1)]),
          n.call(SEGMENT,raw,add(level,1),sub(length(raw),level)),
          n.replace('UI choice labels',current,v(TEMP)),
          n.set('UI parent row',sub(key,1)),
          until(OR(NOT(gt(parent,base)),lt(n.item(DEPTH,parent),level)),
                [n.set('UI parent row',n.item(PARENT,parent))]),
          iff(gt(parent,base),[n.set('UI depth',add(n.item(DEPTH,parent),1))],[n.set('UI depth',0)]),
          n.replace(DEPTH,key,level),n.replace(PARENT,key,parent),
          n.replace(SHOW,key,mul(1,contains(v(TEMP),get('detail')))),
          n.replace(CHILD,key,0),
          iff(eq(v('UI changed filter'),1),[n.replace(FOLDED,key,0)]),
          iff(eq(v('UI new outline'),1),[
              n.replace(OPEN,key,mul(1,contains(join('|',join(get('leading'),'|')),join('|',join(j,'|'))))),
              n.replace(SPEED,key,0)]),n.change('UI record',1),n.change('UI node',1)]
    # Remember an actual matching child. A filtered-out first sibling must
    # not leave a closed chevron above visible results further down a branch.
    match=[n.change('UI node',-1),n.set('UI parent row',n.item(PARENT,key)),
           iff(AND(gt(parent,base),eq(n.item(SHOW,key),1)),
               [n.replace(SHOW,parent,1),n.replace(CHILD,parent,key)])]
    # Keep a row's stored ordinate in unscrolled space. The current scroll
    # offset is applied once by the hit pass and once by the paint pass.
    pos=add(n.item(POS,key),track)
    visible=n.item(SHOW,key)
    target=mul(n.item(OPEN,parent),n.item(SHOW,parent))
    slot_y=sub(origin,total)
    row=[n.set('UI parent row',n.item(PARENT,key)),
         iff(gt(parent,base),[
            iff(filtering,[
                iff(OR(eq(n.item(FOLDED,parent),1),eq(n.item(SHOW,parent),0)),[n.replace(SHOW,key,0)])],
                [n.replace(SHOW,key,target)])]),
         iff(eq(v('UI new outline'),1),[n.replace(P,key,visible)]),
         iff(OR(NOT(eq(amount,visible)),NOT(eq(n.item(SPEED,key),0))),[
             n.call(SOLVE,amount,n.item(SPEED,key),visible,get('response'),get('bounce'),v('UI motion dt')),
             n.replace(P,key,v('UI spring p')),n.replace(SPEED,key,v('UI spring v')),sign(n,amount)]),
         n.set('UI node step',mul(pitch,maximum(0,amount))),
         n.replace(POS,key,sub(slot_y,div(height,2))),
         # Inclusive edges give a shared boundary to the next visible row.
         iff(AND(hot,AND(gt(amount,.62),AND(NOT(gt(abs_(sub(v('UI pointer y'),pos)),div(height,2))),
             lt(abs_(sub(pos,y)),sub(div(h,2),add(5,mul(.24,pitch))))))), [
                put('part',j), n.set('UI list aim',sub(origin,pos))]),
         n.change('UI outline sum',height), n.change('UI record',1),n.change('UI node',1)]
    selected=add(base,get('part'))
    branch=gt(n.item(CHILD,selected),0)
    return [n.set('UI new outline',mul(1,reset)),
            n.set('UI changed filter',mul(1,OR(eq(v('UI new outline'),1),NOT(eq(get('mode'),get('detail')))))),
            n.set('UI node',add(base,1)),n.set('UI record',1),
            repeat(count,scan),repeat(count,match),
            iff(eq(v('UI changed filter'),1),[
                put('indicator',0),put('momentum',0),put('window',0),put('mode',get('detail'))]),
            put('button action',get('trailing')),put('wrap',get('leading')),
            n.set('UI outline sum',0),n.set('UI node',add(base,1)),n.set('UI record',1),repeat(count,row),
            put('section',total),sign(n,total),
            n.set('UI last scroll',maximum(0,sub(add(total,12),h))),
            iff(held,[iff(start,[put('origin',get('part')),put('repeat delay',track)]),
                iff(dragging,[
                    put('window',bound(add(get('repeat delay'),sub(v('UI pointer y'),v('UI down y'))),0,max_scroll)),
                    put('momentum',mix(get('momentum'),div(sub(get('window'),track),
                                                            maximum(.016,v('UI motion dt'))),.65)),
                    put('indicator',get('window')),
                    iff(end,[put('window',bound(add(track,mul(.10,get('momentum'))),0,max_scroll))])],
                    [iff(AND(end,AND(gt(get('part'),0),eq(get('part'),get('origin')))),[
                        iff(branch,[iff(filtering,[n.replace(FOLDED,selected,sub(1,n.item(FOLDED,selected)))],
                                                  [n.replace(OPEN,selected,sub(1,n.item(OPEN,selected)))])],[
                            put('value',get('part')),n.call(FIRE,i,choice(n,get,get('part')),get('part'))])])])]),
            iff(OR(NOT(dragging),end), [put('window',bound(get('window'),0,max_scroll)),
                *spring(n,get,put,'indicator','momentum',get('window'))])]


def row_band(n,get,x,top,width,height,pitch):
    """One moving wash per viewport. Clip it at both edges during a spring."""
    offset=get('band')
    # LINE skips nonpositive dimensions before moving the pen. A band
    # whose center leaves the viewport therefore disappears without a dot.
    return [iff(AND(gt(get('last part'),0),gt(n.v('UI item lift'),.001)),[
        n.set('UI band room',sub(height,abs_(sub(height,mul(2,offset))))),
        n.call(LINE,x,sub(top,offset),sub(width,5),sub(minimum(pitch,n.v('UI band room')),5),
               0xEDF6FF,sub(100,mul(44,n.v('UI item lift'))))])]


def outline_paint(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    x,y,w,h=space(n,i)
    j,key=v('UI record'),v('UI node')
    row=add(n.item(POS,key),get('indicator'))
    ink=v('UI ink strength')
    pitch=get('step')
    left=sub(x,div(w,2))
    amount=n.item(P,key)
    level=n.item(DEPTH,key)
    fit=v('UI visible fraction')
    indent=v('UI indent')
    parent=gt(n.item(CHILD,key),0)
    checked=eq(get('value'),j)
    spare=sub(sub(div(h,2),abs_(sub(row,y))),5)
    line=[n.set('UI visible fraction',clamp1(div(mul(2,spare),pitch))),
          iff(AND(gt(fit,.48),gt(amount,.3)),[
            n.set('UI indent',minimum(mul(14,level),mul(.48,w))),
            *sprite_alpha(n,mul(ink,clamp1(mul(sub(mul(fit,amount),.28),1.44)))),
            iff(checked,[n.call(LINE,x,row,sub(w,17),mul(sub(pitch,5),minimum(fit,amount)),0x3C93FF,39)]),
            iff(parent,[
                n.set('UI cx',add(add(left,22),indent)),n.set('UI cy',row),
                n.set('UI ink scale x',.75),n.set('UI ink scale y',.75),
                n.call(DISCLOSURE,mul(90,n.item(P,n.item(CHILD,key))))]),
            label(n,choice(n,get,j),add(add(left,36),indent),row,sub(sub(w,54),indent),.92,'left')]),
          n.change('UI record',1),n.change('UI node',1)]
    return [*row_band(n,get,x,sub(add(y,div(h,2)),6),sub(w,12),sub(h,12),pitch),
            n.set('UI node',add(1,mul(sub(i,1),LIMIT))),n.set('UI record',1),repeat(get('choices'),line),
            iff(lt(get('section'),1),[*sprite_alpha(n,ink),label(n,'No results',x,y,sub(w,28),.96)]),
            iff(gt(get('section'),sub(h,11)),[
                n.set('UI outline rail',sub(h,34)),
                n.set('UI scroll thumb',div(mul(v('UI outline rail'),sub(h,12)),get('section'))),
                n.call(LINE,sub(add(x,div(w,2)),6),
                    add(y,mul(sub(v('UI outline rail'),v('UI scroll thumb')),
                        sub(.5,div(get('indicator'),sub(get('section'),sub(h,12)))))),
                    2.4,v('UI scroll thumb'),WHITE,42)])]


def define(n):
    n.declare(SEGMENT,('string','start','count'))
    for proc in [FIND,FIELD,OUTLINE,ROWS]:
        n.declare(proc,('slot',))
    substring=[n.set(TEMP,''),n.set('UI slice',arg('start')),repeat(arg('count'),[
        n.set(TEMP,join(n.v(TEMP),letter(n.v('UI slice'),arg('string')))),n.change('UI slice',1)])]
    for j,(code,fn) in enumerate([(SEGMENT,lambda n: substring),(FIND,search),(FIELD,search_paint),
                                    (OUTLINE,outline),(ROWS,outline_paint)]):
        n.define(code,fn(n),(408000+12500*(j//3),180+j%3*16000))
    init=[n.set(FOCUS,0),n.set(REQUEST,0),n.clear(KEYS),*[n.clear(k) for k in STATE],
          repeat(LIMIT*8,[n.add(k,0) for k in STATE])]
    n.attach(n.sequence(n.definition('UI reset'))[-1],init,None)
