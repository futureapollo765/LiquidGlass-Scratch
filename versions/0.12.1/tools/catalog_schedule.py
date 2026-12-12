"""Compact date and time pickers. All computations execute in Scratch.

The date uses numeric YYYYMMDD and a proleptic Gregorian calendar. Clock
values are minutes after midnight. Each wheel keeps its own continuous phase
and velocity. Wrapping the caption never reverses the direction of a flick.
"""
from .catalog import DATE, WELL, bound
from .catalog_art import WHITE, label
from .catalog_fields import ACCENT, sign
from .glass_material import set_list
from .grid_rows import mod
from .menu_layers import clamp1, mix, sprite_alpha
from .menu_timing import SOLVE
from .stable_pen import Node, arg, iff
from .system_controls import FIRE, LINE, slot_ops
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, join, lt, math, maximum,
                            mul, repeat, rnd, sub)

FORMAT = 'UI format picker %s'
START = 'UI begin picker %s'
INPUT = 'UI edit picker %s'
MONTH = 'UI calendar month %s'
DATE_HIT = 'UI choose day %s'
CLOCK_HIT = 'UI scroll clock %s'
CALENDAR = 'UI draw calendar %s'
DIALS = 'UI draw clock %s'
NAME = 'UI time label %s mode %s'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LONG = 'January February March April May June July August September October November December'.split()
DAY, INDEX, DAYS, FIRST = 'UI day', 'UI month index', 'UI month days', 'UI first day'
MONTH_NO, YEAR = 'UI month', 'UI year'
NUM = 'UI clock text'
TARGET, POSITION, VEL = 'UI wheel target', 'UI wheel pose', 'UI wheel velocity'
HIT, PRESS = 'UI modal hit', 'UI modal press'
PX,PY,PW,PH = ('UI panel '+s for s in 'xywh')
SCALE, TOP = 'UI panel scale', 'UI panel top'
ROLL, SPEED = 'UI month roll', 'UI month speed'


def clock_label(n):
    v,t,mode=n.v,arg('minutes'),arg('mode')
    h,m=v('UI hour label'),v('UI minute label')
    return [n.set('UI hour label',floor(div(t,60))), n.set('UI minute label',mod(t,60)),
            n.set('UI meridiem',''),
            iff(eq(mode,1), [iff(lt(h,10),[n.set('UI hour label',join('0',h))])], [
                n.set('UI meridiem',' AM'),iff(gt(h,11),[n.set('UI meridiem',' PM')]),
                n.set('UI hour label',add(mod(sub(h,1),12),1))]),
            iff(lt(m,10), [n.set('UI minute label',join('0',m))]),
            n.set(NUM,join(join(h,':'),join(m,v('UI meridiem'))))]


def month(n):
    """Index zero is January of year one. Day zero is a Sunday."""
    v=n.v
    y,m=v(YEAR),v(MONTH_NO)
    prior=sub(y,1)
    leap=AND(eq(mod(y,4),0),OR(NOT(eq(mod(y,100),0)),eq(mod(y,400),0)))
    # January 1 of year one was Monday. The offset before January is zero.
    whole=add(sub(add(y,floor(div(prior,4))),floor(div(prior,100))),floor(div(prior,400)))
    return [n.set(YEAR,add(1,floor(div(arg('index'),12)))), n.set(MONTH_NO,add(1,mod(arg('index'),12))),
            n.set(DAYS,add(n.item('UI days',m),mul(leap,eq(m,2)))),
            n.set(FIRST,mod(add(add(whole,n.item('UI day offset',m)),mul(leap,gt(m,2))),7))]


def format_value(n):
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    t,step=get('value'),get('step')
    y,m,d=v(YEAR),v(MONTH_NO),v(DAY)
    date=[put('step',bound(step,1,7)),
          n.set('UI date code',bound(floor(t),10101,99991231)),
          n.set('UI calendar year',floor(div(v('UI date code'),10000))),
          n.set('UI calendar month',bound(mod(floor(div(v('UI date code'),100)),100),1,12)),
          n.call(MONTH,add(mul(sub(v('UI calendar year'),1),12),sub(v('UI calendar month'),1))),
          n.set(DAY,bound(mod(v('UI date code'),100),1,v(DAYS))),
          put('value',add(add(mul(y,10000),mul(m,100)),d)),
          put('label',join(join(n.item('UI short months',m),' '),join(d,join(', ',y))))]
    time=[iff(OR(OR(lt(step,1),gt(step,30)),NOT(eq(mod(60,maximum(1,step)),0))),[put('step',1)]),
          put('value',mul(step,floor(div(bound(t,0,1439),step)))),
          n.call(NAME,t,get('continuous')),put('label',v(NUM))]
    return [iff(eq(get('kind'),DATE),date,time)]


def begin(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    value=get('value')
    h=floor(div(value,60))
    time=[n.set('UI clock columns',3),n.set('UI hours',12),
          iff(eq(get('continuous'),1),[n.set('UI clock columns',2),n.set('UI hours',24)]),
          n.set('UI minutes tick',get('step')),
          n.replace(TARGET,1,mod(h,v('UI hours'))),n.replace(TARGET,2,div(mod(value,60),get('step'))),
          n.replace(TARGET,3,floor(div(h,12))), n.set('UI dial',1),
          repeat(3,[n.replace(POSITION,v('UI dial'),n.item(TARGET,v('UI dial'))),
                    n.replace(VEL,v('UI dial'),0),n.change('UI dial',1)])]
    return [iff(eq(get('kind'),DATE),[
              n.set(INDEX,add(mul(sub(v(YEAR),1),12),sub(v(MONTH_NO),1))),
              n.set(ROLL,0),n.set(SPEED,0)],time)]


def date_grid(n,get):
    v=n.v
    return [n.call(MONTH,v(INDEX)),
            n.set('UI week offset',mod(sub(add(v(FIRST),1),get('step')),7)),
            n.set('UI calendar cell',div(sub(v(PW),mul(20,v(SCALE))),7))]


def edit(n):
    from .catalog_color import INPUT as COLOR_INPUT
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    # Map the same fitted panel used for drawing back to its content space.
    return [n.set('UI picker dx',sub(v('UI pointer x'),v(PX))),
            n.set('UI picker dy',div(sub(v(TOP),v('UI pointer y')),v(SCALE))),
            iff(AND(eq(v(HIT),-4),eq(v('UI edge'),1)),[n.set('UI presenting',0)]),
            iff(eq(get('kind'),DATE),[n.call(DATE_HIT,i)],[
                iff(eq(get('kind'),WELL),[n.call(COLOR_INPUT,i)],[n.call(CLOCK_HIT,i)])]),
            iff(eq(v('UI edge'),0),[n.set(PRESS,0)])]


def choose_date(n):
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    hit,down=v(HIT),v(PRESS)
    dx,dy=v('UI picker dx'),v('UI picker dy')
    col,row=v('UI date column'),v('UI date row')
    next_month=v('UI page month')
    swipe=sub(v('UI pointer x'),v('UI down x'))
    day_hit=[n.set('UI date column',floor(add(3.5,div(dx,v('UI calendar cell'))))),
             n.set('UI date row',floor(div(sub(dy,68),34))),
             iff(AND(AND(gt(col,-1),lt(col,7)),AND(gt(row,-1),lt(row,6))),[
                 n.set('UI day candidate',sub(add(add(mul(row,7),col),1),v('UI week offset'))),
                 iff(AND(gt(v('UI day candidate'),0),NOT(gt(v('UI day candidate'),v(DAYS)))),
                     [n.set(HIT,v('UI day candidate'))])])]
    # Four separate controls step the month or year without leaving the picker.
    checks=[]
    for code,relative in [(-10,-.41),(-11,.04),(-12,.17),(-13,.41)]:
        checks.append(iff(lt(abs_(sub(dx,mul(relative,v(PW)))),mul(.064,v(PW))), [n.set(HIT,code)]))
    select=[put('value',add(add(mul(v(YEAR),10000),mul(v(MONTH_NO),100)),hit)),
            n.call(FORMAT,i), n.call(FIRE,i,get('label'),get('value')),
            n.set('UI presenting',0)]
    return [*date_grid(n,get),
        iff(eq(hit,0), [iff(lt(dy,46),checks,day_hit)]),
        iff(eq(v('UI edge'),1),[n.set(PRESS,hit)]),n.set('UI page month',0),
        iff(eq(v('UI edge'),0),[
            iff(AND(eq(hit,down),eq(v('UI moved'),0)),[
               iff(gt(hit,0),select),
               *[iff(eq(hit,cmd),[n.set('UI page month',amount)]) for cmd,amount in
                 [(-10,-1),(-11,1),(-12,-12),(-13,12)]]]),
            iff(AND(NOT(eq(down,-4)),gt(abs_(swipe),29)),[
                n.set('UI page month',sub(1,mul(2,gt(swipe,0))))])]),
        iff(NOT(eq(next_month,0)),[
            n.set(INDEX,bound(add(v(INDEX),next_month),0,119987)),
            n.set(ROLL,sub(mul(2,gt(next_month,0)),1))]),
        n.call(SOLVE,v(ROLL),v(SPEED),0,get('response'),get('bounce'),v('UI motion dt')),
        n.set(ROLL,v('UI spring p')),n.set(SPEED,v('UI spring v')),sign(n,v(INDEX)),sign(n,v(ROLL))]


def time_grid(n):
    v=n.v
    return [n.set('UI dial step',div(sub(v(PW),mul(22,v(SCALE))),v('UI clock columns'))),
            n.set('UI wheel center',sub(v(TOP),mul(132,v(SCALE))))]


def edit_clock(n):
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    slot,hit=v(PRESS),v(HIT)
    dx,dy=v('UI picker dx'),v('UI picker dy')
    release=eq(v('UI edge'),0)
    delta=div(sub(v('UI pointer y'),v('UI down y')),mul(32,v(SCALE)))
    old=n.item(POSITION,slot)
    proposed=v('UI wheel spin')
    seconds=maximum(.008,v('UI motion dt'))
    # The unwrapped selected index can cross midnight or reverse direction
    # mid-flight. Spring back onto an integral index without a discontinuity.
    gesture=[n.set('UI wheel spin',add(v('UI start dial'),delta)),
             iff(eq(slot,3),[n.set('UI wheel spin',bound(proposed,-.15,1.15))]),
             n.replace(VEL,slot,bound(mix(n.item(VEL,slot),div(sub(proposed,old),seconds),.62),-24,24)),
             n.replace(POSITION,slot,proposed),
             # Preview the row under the band while held. Project velocity
             # only on release so the title never races ahead of the wheel.
             n.replace(TARGET,slot,rnd(add(proposed,mul(mul(.115,release),n.item(VEL,slot)))))]
    tap=[n.replace(TARGET,slot,add(rnd(old),bound(rnd(div(sub(dy,132),32)),-2,2)))]
    j=v('UI dial')
    current=n.item(POSITION,j)
    advance=[iff(OR(release,NOT(AND(eq(j,slot),eq(v('UI moved'),1)))),[
                n.call(SOLVE,current,n.item(VEL,j),n.item(TARGET,j),get('response'),get('bounce'),v('UI motion dt')),
                n.replace(POSITION,j,v('UI spring p')),n.replace(VEL,j,v('UI spring v'))]),
             sign(n,current),n.change('UI dial',1)]
    hour=add(mod(n.item(TARGET,1),v('UI hours')),mul(12,mul(eq(v('UI clock columns'),3),n.item(TARGET,3))))
    mins=mod(mul(n.item(TARGET,2),v('UI minutes tick')),60)
    # Modal layers own the press. They don't have an underlying pressed
    # component, so track a short drag slop here, as the sheet handle does.
    phase = floor(div(n.item(TARGET,1),12))
    return [*time_grid(n),
        iff(eq(hit,0),[
            iff(lt(dy,46),[iff(gt(abs_(dx),sub(div(v(PW),2),62)),[
                n.set(HIT,-2),iff(gt(dx,0),[n.set(HIT,-3)])])],
                [n.set(HIT,bound(add(1,floor(add(div(v('UI clock columns'),2),div(dx,v('UI dial step'))))),
                                  1,v('UI clock columns')))])]),
        iff(eq(v('UI edge'),1),[n.set(PRESS,hit),n.set('UI start dial',n.item(POSITION,hit))]),
        iff(gt(slot,0),[
            iff(gt(abs_(sub(v('UI pointer y'),v('UI down y'))),3),[n.set('UI moved',1)]),
            n.set('UI previous half',phase),
            iff(eq(v('UI moved'),1),gesture,[iff(AND(release,eq(slot,hit)),tap)]),
            iff(AND(eq(v('UI hours'),12),eq(mod(sub(phase,v('UI previous half')),2),1)),
                [n.replace(TARGET,3,sub(1,n.item(TARGET,3)))]),
            n.replace(TARGET,3,bound(n.item(TARGET,3),0,1))]),
        n.set('UI dial',1),repeat(v('UI clock columns'),advance),
        n.set('UI draft',add(mul(60,hour),mins)),
        iff(AND(release,eq(hit,slot)), [
            iff(eq(hit,-2),[n.set('UI presenting',0)]),
            iff(eq(hit,-3),[put('value',v('UI draft')),n.call(FORMAT,i),
                            n.call(FIRE,i,get('label'),get('value')),n.set('UI presenting',0)])])]


def calendar(n):
    from .catalog_panels import item_focus
    v,i=n.v,arg('slot')
    get,_=slot_ops(n,i)
    s,x,w,top = v(SCALE),v(PX),v(PW),v(TOP)
    hit = v(HIT)
    j,q=v('UI date number'),v('UI cell number')
    pitch = v('UI calendar cell')
    left = add(x,mul(sub(mod(q,7),3),pitch))
    yy = sub(top,mul(s,add(85,mul(34,floor(div(q,7))))))
    font,ink=v('UI panel font'),v('UI calendar opacity')
    selected=eq(get('value'),add(v('UI day prefix'),j))
    today=eq(v('UI now date'),add(v('UI day prefix'),j))
    weekday=n.item('UI weekdays',add(mod(sub(add(j,get('step')),2),7),1))
    def today_part(field):
        return Node('sensing_current',fields={'CURRENTMENU':[field,None]})
    header=[label(n,n.item('UI months',v(MONTH_NO)),sub(x,mul(.185,w)),sub(top,mul(26,s)),
                  mul(.36,w),mul(1.01,font)),
            label(n,v(YEAR),add(x,mul(.29,w)),sub(top,mul(26,s)),mul(.16,w),mul(.97,font))]
    for cmd,rel in [(-10,-.41),(-11,.04),(-12,.17),(-13,.41)]:
        header.append(label(n,'‹' if cmd in (-10,-12) else '›',add(x,mul(rel,w)),sub(top,mul(26,s)),
                            mul(w,.11),mul(font,add(1.25,mul(.30,item_focus(n,cmd))))))
    day_x,day_y=v('UI day x'),v('UI day y')
    focus=v('UI day emphasis')
    mark=[n.set('UI day color',WHITE), n.set('UI day wash',sub(100,mul(32,focus))),
          iff(today,[n.set('UI day color',ACCENT),n.set('UI day wash',52)]),
          iff(selected,[n.set('UI day color',0x187AF8),n.set('UI day wash',0)]),
          n.set('UI day size',mul(s,add(28,mul(2,focus)))),
          n.call(LINE,day_x,day_y,v('UI day size'),v('UI day size'),v('UI day color'),v('UI day wash'))]
    return [*date_grid(n,get),
        n.set('UI calendar opacity',v('UI ink opacity')),
        n.set('UI day prefix',add(mul(v(YEAR),10000),mul(v(MONTH_NO),100))),
        n.set('UI now date',add(add(mul(today_part('YEAR'),10000),mul(today_part('MONTH'),100)),today_part('DATE'))),
        *header,*sprite_alpha(n,mul(ink,.67)),n.set('UI date number',1),repeat(7,[
            label(n,weekday,add(x,mul(sub(j,4),pitch)),sub(top,mul(54,s)),pitch,mul(.74,font)),
            n.change('UI date number',1)]),
        *sprite_alpha(n,mul(ink,sub(1,mul(.65,abs_(v(ROLL)))))),
        n.set('UI date number',1),n.set('UI cell number',v('UI week offset')),
        repeat(v(DAYS),[
            n.set('UI day x',add(left,mul(5,v(ROLL)))),n.set('UI day y',yy),
            n.set('UI day emphasis',item_focus(n,j)),
            iff(OR(OR(today,selected),gt(focus,.001)),mark),
            label(n,j,day_x,day_y,sub(pitch,4),mul(font,.92)),
            n.change('UI date number',1),n.change('UI cell number',1)])]


def dials(n):
    from .catalog_panels import item_focus
    x,y,w,s,top = (n.v(k) for k in (PX,PY,PW,SCALE,TOP))
    v=n.v
    j=v('UI dial')
    step=v('UI dial step')
    live,font=v('UI wheel opacity'),v('UI panel font')
    pos=n.item(POSITION,j)
    idx,dist=v('UI wheel index'),v('UI wheel distance')
    caption=v('UI wheel item')
    yy=sub(v('UI wheel center'),mul(mul(64,s),math('sin',mul(dist,30))))
    angle=sub(j,div(add(v('UI clock columns'),1),2))
    hour=[n.set('UI wheel item',mod(idx,v('UI hours'))),
          iff(AND(eq(v('UI hours'),12),eq(caption,0)),[n.set('UI wheel item',12)])]
    minute=[n.set('UI wheel item',mod(mul(idx,v('UI minutes tick')),60)),
            iff(lt(caption,10),[n.set('UI wheel item',join('0',caption))])]
    visible=OR(NOT(eq(j,3)),AND(gt(idx,-1),lt(idx,2)))
    slot=[n.set('UI wheel distance',sub(idx,pos)),iff(AND(lt(abs_(dist),2.46),visible),[
         iff(eq(j,1),hour,[iff(eq(j,2),minute,[
             n.set('UI wheel item','AM'),iff(eq(idx,1),[n.set('UI wheel item','PM')])])]),
         *sprite_alpha(n,mul(live,clamp1(sub(1.06,mul(.40,abs_(dist)))))),
         label(n,caption,v('UI wheel x'),yy,sub(step,8),mul(font,sub(1.28,mul(.19,abs_(dist))))) ]),
         n.change('UI wheel index',1)]
    return [*time_grid(n),n.set('UI wheel opacity',v('UI ink opacity')),
            *[label(n,title,add(x,mul(side,sub(div(w,2),38))),sub(top,mul(25,s)),56,
                    mul(font,add(.85,mul(.12,item_focus(n,code))))) for title,side,code in
              [('Cancel',-1,-2),('Done',1,-3)]],
            n.call(LINE,x,v('UI wheel center'),sub(w,15),mul(s,34),WHITE,82),
            n.set('UI dial',1), repeat(v('UI clock columns'),[
                n.set('UI wheel x',add(x,mul(angle,step))),n.set('UI wheel index',sub(rnd(pos),2)),
                repeat(5,slot),n.change('UI dial',1)])]


def define(n):
    for name,values in [('UI months',LONG),('UI short months',MONTHS),('UI weekdays','Su Mo Tu We Th Fr Sa'.split()),
                        ('UI days',[31,28,31,30,31,30,31,31,30,31,30,31]),
                        ('UI day offset',[0,31,59,90,120,151,181,212,243,273,304,334]),
                        (POSITION,[0,0,0]),(TARGET,[0,0,0]),(VEL,[0,0,0])]:
        set_list(n,name,values)
    funcs=[(NAME,clock_label),(MONTH,month),(FORMAT,format_value),(START,begin),(INPUT,edit),
           (DATE_HIT,choose_date),(CLOCK_HIT,edit_clock),(CALENDAR,calendar),(DIALS,dials)]
    for key,_ in funcs:
        n.declare(key, ('minutes','mode') if key==NAME else ('index',) if key==MONTH else ('slot',))
    for j,(code,fn) in enumerate(funcs):
        n.define(code,fn(n),(439000 + (j//3)*14200,200 + (j%3)*17500))
