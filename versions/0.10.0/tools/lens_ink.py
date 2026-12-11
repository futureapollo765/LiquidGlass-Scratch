"""Refract only ink covered by the moving tab or segmented capsule.

Native SVG stamps are exact outside the lens and in its uniform interior.
A glyph crossing the rim uses the same single-cover distance atlas as menu
ink. Inverse mapping gives each destination pixel one source location.
"""
from .body_ink import DRAW
from .ink_opacity import MASK, NAMES, ROW
from .menu_layers import STAMP, insert_before, procs
from .stable_pen import Node, iff, go
from .ui_components import (AND, OR, abs_, add, div, eq, gt, lt, math, maximum,
                            minimum, mul, square, sub)
from .ui_labels import costume_info

LETTER = 'UI refract selection glyph'
PIXEL = 'UI locate selection ink'


def brightness(amount):
    return Node('looks_seteffectto',{'VALUE':amount},{'EFFECT':['BRIGHTNESS',None]})


def setup(n,seg):
    v=n.v
    # Bound displacements on extra-wide controls without reducing the normal
    # 16% magnification of the supplied tab and segment layouts.
    return [n.set('UI ink radius',div(v('UI mark height'),2)),
            n.set('UI ink half',div(v('UI mark width'),2)),
            n.set('UI ink spine',sub(v('UI ink half'),v('UI ink radius'))),
            n.set('UI ink zoom',mul(v('UI raised'),minimum(.16,div(17,v('UI pitch'))))),
            n.set('UI ink inverse',div(v('UI ink zoom'),add(1,v('UI ink zoom')))),
            n.set('UI lens tone',0),
            iff(seg,[n.set('UI lens tone',mul(-84,sub(1,v('UI raised'))))]),
            n.set('UI lens ink',1)]


def glyph(n):
    v=n.v; x=v('UI letter world x'); y=v('UI letter world y')
    ax=v('UI cx'); center=v('UI selection x'); half=v('UI ink half')
    zoom=v('UI ink zoom'); near=v('UI ink near'); far=v('UI ink far')
    # Costume pivots sit on the left edge of the advance. The union of the
    # original and enlarged glyph boxes bounds every point in the optical map.
    i=v('UI path index')
    reach=maximum(abs_(v('UI ink left')),abs_(v('UI ink right')))
    core=AND(gt(v('UI ink radius'),21),lt(reach,sub(half,18)))
    resting=AND(eq(zoom,0),AND(gt(v('UI ink radius'),12),lt(reach,sub(half,7))))
    return [n.set('UI path index',costume_info('number')),
            n.set('UI ink shift',mul(sub(x,ax),zoom)),
            n.set('UI ink near',sub(x,center)),
            n.set('UI ink far',add(sub(x,center),v('UI ink shift'))),
            n.set('UI ink left',sub(minimum(near,far),2)),
            n.set('UI ink right',add(maximum(near,far),mul(1.16,
                add(n.item(NAMES['left'],i),div(n.item(NAMES['cols'],i),3))))),
            iff(AND(lt(v('UI ink left'),half),gt(v('UI ink right'),mul(-1,half))),[
                iff(OR(core,resting),[
                    brightness(v('UI lens tone')),
                    Node('looks_setsizeto',{'SIZE':mul(100,add(1,zoom))}),
                    go(add(x,v('UI ink shift')),y),n.call(STAMP),
                    Node('looks_setsizeto',{'SIZE':100})],[
                    n.call(MASK)]),
                brightness(0)],[n.call(STAMP)])]


def locate(n):
    v=n.v; x=v('UI mask x'); y=v('UI mask y')
    d=v('UI ink cap x'); dy=v('UI ink cap y'); f=v('UI ink taper')
    # The signed distance to the capsule determines the sample, not the
    # distance to the closest label. Ease through the rim with a smoothstep.
    # A zero depth leaves the original letter and its placement untouched.
    return [n.set('UI ink cap x',sub(abs_(sub(x,v('UI selection x'))),v('UI ink spine'))),
            iff(lt(d,0),[n.set('UI ink cap x',0)]),
            n.set('UI ink cap y',sub(y,v('UI cy'))),
            n.set('UI ink taper',sub(v('UI ink radius'),math('sqrt',add(square(d),square(dy))))),
            iff(gt(f,0),[
                brightness(v('UI lens tone')),
                n.set('UI ink taper',div(f,14)),
                iff(gt(f,1),[n.set('UI ink taper',1)]),
                n.set('UI ink taper',mul(v('UI ink inverse'),mul(square(f),sub(3,mul(2,f)))))],
                [brightness(0),n.set('UI ink taper',0)]),
            n.set('UI grid x',mul(3,sub(add(sub(x,v('UI letter world x')),mul(f,sub(v('UI cx'),x))),v('UI mask left')))),
            n.set('UI grid y',mul(3,sub(v('UI mask top'),mul(dy,sub(1,f)))))]


def install(n):
    v=n.v
    n.declare(LETTER,()); n.declare(PIXEL,())
    n.define(LETTER,glyph(n),(266000,26000))
    n.define(PIXEL,locate(n),(266000,31000))
    enabled=eq(v('UI lens ink'),1)
    root=n.definition(DRAW); previous=n.blocks[root]['next']
    branch=n.emit(iff(enabled,[n.call(LETTER)]),root)
    n.blocks[branch]['opcode']='control_if_else'
    n.blocks[branch]['inputs']['SUBSTACK2']=[2,previous]
    n.blocks[previous]['parent']=branch;n.blocks[root]['next']=branch
    # Expand the original glyph's destination bounds only on the side to
    # which the optical projection moves it. The atlas remains read-only.
    loop,=procs(n,n.definition(MASK),'control_repeat')
    insert_before(n,loop,[iff(enabled,[
        n.change('UI mask x0',math('floor',minimum(0,v('UI ink shift')))),
        n.change('UI mask x1',add(3,math('ceiling',maximum(0,v('UI ink shift'))))),
        n.change('UI mask y',2),n.change('UI mask y1',-2)])])
    row,=procs(n,n.definition(ROW),'control_repeat')
    insert_before(n,n.blocks[row]['inputs']['SUBSTACK'][1],[iff(enabled,[n.call(PIXEL)])])
    reset=n.definition('UI reset')
    n.attach(reset,[n.set('UI lens ink',0),brightness(0)],n.blocks[reset]['next'])
