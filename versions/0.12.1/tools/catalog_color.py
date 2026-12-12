"""A draggable swatch grid sharing the picker layer and the caller's spring."""
from .catalog import choice, space
from .catalog_art import WHITE, label
from .grid_rows import mod
from .stable_pen import arg, iff
from .system_controls import FIRE, LINE, TEXT, slot_ops
from .ui_components import AND, abs_, add, div, eq, floor, gt, lt, minimum, mul, repeat, sub

FACE = 'UI color well %s'
INPUT = 'UI choose color %s'
GRID = 'UI draw colors %s'
STEP = 'UI swatch step'
HIT, PRESS = 'UI modal hit', 'UI modal press'


def size(n, get):
    # Six columns and up to six rows. The header, tap region and centers
    # use the same fitted panel throughout a change in the source's size.
    return [n.set('UI visible rows',floor(div(add(get('choices'),5),6))),
            n.set('UI destination height',add(48,mul(38,n.v('UI visible rows'))))]


def face(n):
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    x,y,w,_=space(n,i)
    x,y=v('UI cx'),v('UI cy')
    sx,sy=n.item('scaleX',i),n.item('scaleY',i)
    cx=sub(x,mul(sx,sub(div(w,2),25)))
    return [n.call(LINE,cx,y,mul(sx,28),mul(sy,28),WHITE,0),
            n.call(LINE,cx,y,mul(sx,24),mul(sy,24),get('value'),0),
            n.set('UI ink scale x',sx),n.set('UI ink scale y',sy),
            n.call(TEXT,get('label'),add(x,mul(12,sx)),y,sub(w,70),'center'),
            n.set('UI ink scale x',1),n.set('UI ink scale y',1)]


def input_color(n):
    i,v=arg('slot'),n.v
    get,put=slot_ops(n,i)
    hit,press=v(HIT),v(PRESS)
    u,dy=v('UI picker dx'),v('UI picker dy')
    col=v('UI swatch col')
    candidate=choice(n,get,hit)
    return [iff(AND(eq(hit,0),AND(gt(dy,42),lt(abs_(u),mul(3,v(STEP))))),[
              n.set('UI swatch col',floor(add(3,div(u,v(STEP))))),
              n.set(HIT,add(add(col,1),mul(6,floor(div(sub(dy,42),38))))),
              iff(gt(hit,get('choices')),[n.set(HIT,0)])]),
            iff(eq(v('UI edge'),1),[n.set(PRESS,hit)]),
            iff(gt(press,0),[
                n.set('UI draft',get('value')),iff(gt(hit,0),[n.set('UI draft',candidate)]),
                iff(eq(v('UI edge'),0),[
                    iff(gt(hit,0),[put('value',v('UI draft')),n.call(FIRE,i,get('label'),get('value'))]),
                    n.set('UI presenting',0)])])]


def palette(n):
    from .catalog_panels import item_focus
    i,v=arg('slot'),n.v
    get,_=slot_ops(n,i)
    x,w,s,top=(v(k) for k in ('UI panel x','UI panel w','UI panel scale','UI panel top'))
    j,cx,cy,diam=v('UI swatch'),v('UI swatch x'),v('UI swatch y'),v('UI swatch diameter')
    color=choice(n,get,j)
    hot,checked=item_focus(n,j),eq(color,v('UI draft'))
    row=sub(j,1)
    return [label(n,v('UI draft'),x,sub(top,mul(23,s)),sub(w,30),v('UI panel font')),
            n.set('UI swatch',1),repeat(get('choices'),[
                n.set('UI swatch x',add(x,mul(v(STEP),sub(mod(row,6),2.5)))),
                n.set('UI swatch y',sub(top,mul(s,add(61,mul(38,floor(div(row,6))))))),
                n.set('UI swatch diameter',mul(minimum(s,div(v(STEP),36)),add(27,mul(3,hot)))),
                iff(checked,[n.call(LINE,cx,cy,add(diam,6),add(diam,6),WHITE,0),
                             n.call(LINE,cx,cy,add(diam,3),add(diam,3),0x162231,0)]),
                n.call(LINE,cx,cy,diam,diam,color,0),n.change('UI swatch',1)])]


def define(n):
    for j,(name,fn) in enumerate(((FACE,face),(INPUT,input_color),(GRID,palette))):
        n.declare(name,('slot',))
        n.define(name,fn(n),(482000,200+14000*j))

