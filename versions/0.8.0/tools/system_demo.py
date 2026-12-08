"""An editable settings example inside the existing Scratch flag loop."""
from .stable_pen import Node, iff
from .ui_components import AND, OR, abs_, add, div, eq, join, lt, maximum, mul, sub
from .menu_layers import wrap_cond, procs
from .system_controls import API, NAV, TABS, SIDE, SEG, SLIDE, SWITCH, METER

LAYOUT='UI system layout'
EVENTS='UI system actions'
DATA={'title':('Display','Glass','Motion'),'parameter':('Brightness','Transparency','Bounce'),
      'switch':('Grid','Refraction','Animations'),'options':('Blue|Graphite|Violet','Soft|Clear|Frosted','Slow|Normal|Fast'),
      'levels':(50,52,34),'switches':(0,1,1),'selections':(1,1,2),'pages':(0,0,0),
      'palette':('#29486C','#343746','#564676'),'radii':(5,0,12),'times':(.5,.34,.21)}

def reset(n):
    return [n.set('System section',1),n.set('System sidebar',0),n.set('System detail',0),
            *[node for field,values in DATA.items() for node in
              [n.clear('System '+field),*[n.add('System '+field,val) for val in values]]]]


def layout(n):
    v=n.v; i=v('System section'); get=lambda name,j=i:n.item('System '+name,j)
    return [n.set('System x',0),n.set('System width',334),n.set('System left','Sidebar'),
            iff(eq(v('System sidebar'),1),[n.set('System x',66),n.set('System width',286),
                                         n.set('System left','Tabs')]),
            n.set('System right','More'),n.set('System heading',get('title')),
            n.set('System detail',get('pages')),
            iff(eq(v('System detail'),1),[n.set('System left','Back'),n.set('System right','Reset'),
                                          n.set('System heading',get('parameter'))]),
            n.set('Background',add(1,get('switches',1))),
            n.set('System timing',get('times',get('selections',3))),
            n.set('System bounce',mul(.007,get('levels',3))),
            iff(eq(get('switches',3),0),[n.set('System timing',0),n.set('System bounce',0)]),
            n.set('System color',get('palette',get('selections',1))),
            n.set('System blur',get('radii',get('selections',2))),
            n.set('System brightness',mul(.42,sub(get('levels',1),50)))]


def events(n):
    v=n.v; i=v('System section'); src=v('UI source'); val=v('UI path')
    put=lambda key,x:n.replace('System '+key,i,x)
    return [iff(eq(v('UI fired'),1),[
        iff(eq(src,2),[iff(eq(v('UI action'),'More'),[put('pages',1)],
                         [iff(eq(v('UI action'),'Back'),[put('pages',0)],
                            [iff(eq(v('UI action'),'Reset'),[put('levels',50)],
                                 [n.set('System sidebar',sub(1,v('System sidebar')))])])])]),
        iff(OR(eq(src,3),eq(src,7)),[put('levels',val)]),
        iff(OR(eq(src,4),eq(src,8)),[put('switches',val),n.set('Background',add(1,n.item('System switches',1)))]),
        iff(eq(src,5),[put('selections',val)]),
        iff(eq(src,1),[n.set('System section',val)])])]


def examples(n):
    v=n.v; i=v('System section'); x=v('System x'); w=v('System width')
    get=lambda name,j=i:n.item('System '+name,j)
    mat=(get('switches',2),v('System color'),get('levels',2),v('System brightness'),v('System blur'),2,v('System bounce'),v('System timing'))
    destinations='Display|Glass|Motion'
    return [n.call(LAYOUT),
            iff(eq(v('System sidebar'),1),[n.call(API[SIDE],1,-158,0,126,300,destinations,i,1,*mat)],
                [n.call(API[TABS],1,0,-140,346,62,destinations,i,1,*mat)]),
            n.call(API[NAV],2,x,140,w,46,v('System heading'),v('System left'),v('System right'),1,*mat),
            iff(eq(v('System detail'),0),[
                n.call(API[SLIDE],3,x,68,w,62,get('parameter'),get('levels'),0,100,1,1,'horizontal',1,*mat),
                n.call(API[SWITCH],4,x,2,w,52,get('switch'),get('switches'),'row','#34C759',100,1,*mat),
                n.call(API[SEG],5,x,-56,w,48,get('options'),get('selections'),1,*mat)],[
                n.call(API[METER],6,sub(x,46),34,sub(w,118),62,get('parameter'),get('levels'),0,100,'horizontal',*mat),
                n.call(API[SWITCH],8,sub(x,46),-60,100,52,get('switch'),get('switches'),'capsule','#34C759',100,1,*mat),
                n.call(API[SLIDE],7,add(x,99),0,64,208,'Level',get('levels'),0,100,1,1,'vertical',1,*mat)])]


def install_demo(n,studio):
    v=n.v; b=n.blocks; mode=eq(v('System demo'),1)
    for code,body,y in [(LAYOUT,layout(n),100),(EVENTS,events(n),5000)]:
        n.declare(code,());n.define(code,body,(259000,y))
    d=n.definition('UI reset')
    n.attach(n.sequence(d)[-1],reset(n),None)
    main=next(k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='procedures_call'
              and z['mutation']['proccode']=='UI begin')
    first=b[main]['next'];last=b[b[first]['next']]['next'];tail=b[last]['next']
    assert b[tail]['mutation']['proccode']=='UI input'
    branch=n.emit(iff(mode,examples(n),[]),main)
    b[main]['next']=branch;b[branch]['next']=tail;b[tail]['parent']=branch
    b[branch]['inputs']['SUBSTACK2']=[2,first];b[first]['parent']=branch;b[last]['next']=None
    after=b[tail]['next']
    if studio:
        assert b[after]['mutation']['proccode']=='UI demo action'
        actions=n.definition('UI demo action')
        n.attach(n.sequence(actions)[-1],[n.set('UI sidebar caption',join(v('UI sidebar caption'),'|N Controls'))],None)
        end=b[after]['next'];n.remove(after);after=end
    n.attach(tail,[iff(mode,[n.call(EVENTS)],[n.call('UI demo action')] if studio else None)],after)
    flag=main
    while b[flag]['parent']:flag=b[flag]['parent']
    init=b[flag]['next']
    assert b[init]['mutation']['proccode']=='LG initialize'
    n.attach(init,[n.set('System demo',0)],b[init]['next'])
    for comment in n.target['comments'].values():
        if comment.get('blockId')==flag:
            comment['text']='N opens the system controls. Edit the seven example calls below. N again returns here. '+comment['text']
            comment['height']+=88
    n.hat('system',Node('event_whenkeypressed',fields={'KEY_OPTION':['n',None]}),
          [iff(eq(v('UI view'),0),[n.set('System demo',1)],[n.set('System demo',sub(1,v('System demo')))]),
           n.set('UI view',1),n.call('LG initialize')],48,3500)
    # Keep disabled rows and passive progress displays out of hit testing.
    hit=next(k for k in procs(n,n.definition('UI input'),'procedures_call')
             if b[k]['mutation']['proccode'].startswith('LG shape '))
    j=v('UI scan')
    # UIKit's visible switch sits inside a taller interactive target.
    on_switch=AND(eq(n.item('UI control',j),SWITCH),eq(n.item('UI capsule',j),1))
    inside=AND(lt(abs_(sub(v('UI pointer x'),n.item('x',j))),maximum(22,div(n.item('w',j),2))),
               lt(abs_(sub(v('UI pointer y'),n.item('y',j))),maximum(22,div(n.item('h',j),2))))
    n.attach(hit,[iff(AND(on_switch,inside),[n.set('sd',-1)])],b[hit]['next'])
    wrap_cond(n,b[hit]['parent'],OR(eq(n.item('UI control',j),''),eq(n.item('UI enabled',j),1)))
