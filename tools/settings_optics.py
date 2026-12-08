"""Sample the actual Settings pane below the slot-eight picker.

Scratch Pen cannot read its framebuffer. Reconstruct the opaque panel, its
rows, and nearby controls in panel space at the renderer's displaced point.
The existing material pass still owns tint, brightness, rim and reflection.
"""
from math import ceil, exp
from .stable_pen import arg, iff
from .ui_components import (AND, NOT, OR, abs_, add, div, eq, floor, gt, letter,
                            lt, math, maximum, minimum, mul, rnd, square, sub)
from .glass_material import SAMPLE, rgb
from .ink_opacity import GRID, NAMES, QUANTA, ROW_DATA, ROW_IDS, SYMBOLS
from .presentation import FIRST_ROW, ROW_STEP, OUTER_R, ROW_R
from .reference_refraction import PUBLIC_SHADER

SHEET = 'Settings sample glass x %s y %s'
COAT = 'Settings sample layer dx %s dy %s inner x %s inner y %s radius %s rgb %s alpha %s'
WORD = 'Settings sample ink %s dx %s dy %s'


def ink_tables(n):
    """Derive small, transparent coverage masks from the project's own atlas."""
    tables=dict(n.target['lists'].values())
    glyphs={c['name'][10:-1]:i for i,c in enumerate(n.target['costumes']) if c['name'].startswith('UI glyph [')}
    first=min(glyphs.values())
    def advance(c):return tables['UI glyph widths'][glyphs[c]-first]
    def atlas(key,i):return tables[NAMES[key]][i]
    digits={ch:i/QUANTA for i,ch in enumerate(tables[SYMBOLS])}
    def sample(i,x,y):
        col=round((x-atlas('left',i))*GRID)
        row=round((atlas('top',i)-y)*GRID)
        if not (0<=col<atlas('cols',i) and 0<=row<atlas('rows',i)):return 0
        idx=tables[ROW_IDS][atlas('start',i)-1+row]
        distance=digits[tables[ROW_DATA][idx-1][col]]
        return min(1,max(0,.5+tables['UI face stroke'][i]/2-distance))
    words=sorted(set(filter(None,tables['App names']))|{'Reset'})
    masks=[]; soft=[]; widths=[]
    taps=[exp(-x*x/32) for x in range(-10,11)]
    weights=[x/sum(taps) for x in taps]
    for word in words:
        scale=.92 if word=='Reset' else .98
        left=-sum(map(advance,word))/2
        half=ceil(-left*scale)+2
        widths.append(half)
        pixels={}
        for ch in word:
            i=glyphs[ch]
            for y in range(-8,9):
                for x in range(round(scale*left)-2,round(scale*(left+advance(ch)))+3):
                    coverage=sample(i,x/scale-left,y/scale)
                    if coverage:pixels[x,y]=max(pixels.get((x,y),0),coverage)
            left+=advance(ch)
        masks.append('@'+''.join(str(round(9*pixels.get((x,y),0)))
                              for y in range(-8,9) for x in range(-half,half+1)))
        # Radius-four Gaussian, sampled at half resolution. Store each coverage
        # digit independently so Scratch never rounds a packed integer.
        xs=range(-half-10,half+11,2)
        line={(x,y):sum(w*pixels.get((x+k,y),0) for k,w in enumerate(weights,-10))
              for x in xs for y in range(-8,9)}
        soft.append('@'+''.join(str(min(9,round(24*sum(w*line.get((x,y+k),0)
                       for k,w in enumerate(weights,-10))))) for y in range(-18,19,2) for x in xs))
    for key,values in [('words',words),('half',widths),('mask',masks),('diffuse',soft)]:
        n.target['lists'][n.storage('Pane '+key,True)[1]][1]=values


def ink(n):
    v=n.v; x=arg('dx');y=arg('dy'); i=v('Pane word'); half=v('Pane half width')
    blur=v('shadeMatBlur'); a=v('Pane ink'); t=v('Pane softness')
    sharp=add(2,add(add(half,rnd(x)),mul(add(8,rnd(y)),add(1,mul(2,half)))))
    diffuse=add(2,add(rnd(div(add(add(half,10),x),2)),mul(add(9,rnd(div(y,2))),add(11,half))))
    return [n.set('Pane word',n.list_op('data_itemnumoflist','Pane words',ITEM=arg('word'))),
            n.set('Pane half width',n.item('Pane half',i)),n.set('Pane ink',0),
            iff(AND(lt(abs_(x),add(half,.5)),lt(abs_(y),8.5)),[
                n.set('Pane ink',mul(div(sub(1,t),9),letter(sharp,n.item('Pane mask',i))))]),
            iff(AND(lt(abs_(x),add(half,11)),lt(abs_(y),19)),[
                n.change('Pane ink',mul(div(t,maximum(24,mul(4,blur))),letter(diffuse,n.item('Pane diffuse',i))))]),
            iff(gt(a,0),[n.change(c,mul(a,sub(245,v(c)))) for c in 'RGB'])]


def coat(n):
    v=n.v; a=v('Pane coverage'); d=v('Pane distance'); x=v('Pane dx'); y=v('Pane dy')
    # Signed distance including the flat interior. Integrate a soft edge
    # over the sample footprint, attenuating very thin rails at high blur.
    return [n.set('Pane dx',sub(abs_(arg('dx')),arg('inner x'))),
            n.set('Pane dy',sub(abs_(arg('dy')),arg('inner y'))),
            n.set('Pane distance',maximum(x,y)),
            iff(AND(gt(x,0),gt(y,0)),[n.set('Pane distance',math('sqrt',add(square(x),square(y))))]),
            n.set('Pane coverage',add(.5,div(sub(arg('radius'),d),v('Pane footprint')))),
            iff(gt(a,0),[
                *n.clip('Pane coverage',0,1),
                n.set('Pane coverage',mul(a,arg('alpha'))),
                *[n.change(ch,mul(a,sub(rgb(arg('rgb'),ch),v(ch)))) for ch in 'RGB']])]


def sample(n):
    v=n.v; x=v('Pane x'); y=arg('y'); dy=v('Pane local y'); row=v('Pane row')
    key=v('Pane setting'); kind=n.item('App types',key); i=add(2,row)
    pos=v('Pane value'); ink=v('Pane opacity'); blur=v('shadeMatBlur')
    def layer(cx,delta,rx,ry,r,color,opacity=1):
        return n.call(COAT,sub(x,cx),delta,rx,ry,r,color,opacity)
    def box(cx,delta,w,h,r,color):
        return layer(cx,delta,w/2-r,h/2-r,r,color)
    # Match UI paint track (140 - 44) and the 90% row-style switch rail.
    track=[n.set('Pane rail alpha',mul(ink,minimum(1,div(6,v('Pane footprint'))))),
           layer(66,dy,48,0,3,0xDEEDFF,mul(.4,v('Pane rail alpha'))),
           iff(gt(pos,0),[layer(add(18,mul(48,pos)),dy,mul(48,pos),0,3,0x42B5FF,v('Pane rail alpha'))]),
           layer(add(18,mul(96,pos)),dy,6.5,0,12,0xFCFDFF,ink)]
    switch=[layer(98,dy,16.2,0,12.6,0xA6B3C2,mul(.68,ink)),
            layer(98,dy,16.2,0,12.6,0x34C759,mul(ink,n.item('UI dye',i))),
            layer(add(88.1,mul(19.8,pos)),dy,6.3,0,10.8,0xFCFDFF,ink)]
    value=n.item('App names',add(mul(sub(key,1),4),n.item('App values',key)))
    choices=[n.call(WORD,value,sub(x,76),dy),
             # A mirrored pair of disclosure strokes, using the same position
             # as the up/down icons. The picker carries its own source ink.
             n.set('Pane chevron',abs_(sub(x,126))),
             iff(lt(v('Pane chevron'),3.9),[
                 layer(x,sub(add(abs_(dy),v('Pane chevron')),5.25),0,0,1.05,0xF5F7FF,
                       minimum(1,div(2,v('Pane footprint'))))])]
    contents=[n.set('Pane setting',add(add(1,row),mul(5,sub(v('App section'),1)))),
              n.set('Pane value',n.item('UI indicator',i)),*n.clip('Pane value',0,1),
              n.set('Pane opacity',1),iff(eq(n.item('UI enabled',i),0),[n.set('Pane opacity',.46)]),
              iff(eq(kind,'slide'),track),iff(eq(kind,'toggle'),switch),
              iff(AND(eq(kind,'pick'),NOT(eq(key,v('App popup')))),choices)]
    return [n.set('Pane x',sub(arg('x'),v('App column'))),
            n.set('Pane footprint',add(1,mul(2.3,blur))),
            n.set('Pane softness',minimum(1,div(blur,4))),
            iff(AND(lt(abs_(x),sub(132,blur)),lt(abs_(y),sub(130,blur))),
                [n.set('R',23),n.set('G',23),n.set('B',27)],
                [n.call(SAMPLE,arg('x'),y,blur),box(0,y,304,300,OUTER_R,0x17171B)]),
            iff(gt(y,98),[box(112,sub(y,129),60,22,ROW_R,0x35363A),
                           n.call(WORD,'Reset',sub(x,112),sub(y,129))]),
            n.set('Pane row',rnd(div(sub(FIRST_ROW,y),ROW_STEP))),*n.clip('Pane row',0,4),
            n.set('Pane local y',add(sub(y,FIRST_ROW),mul(row,ROW_STEP))),
            box(0,dy,284,46,ROW_R,0x39393D),
            iff(lt(abs_(dy),add(18,blur)),contents)]


def install(n):
    ink_tables(n)
    for j,(name,fn,args) in enumerate([
        (SHEET,sample,('x','y')),(COAT,coat,('dx','dy','inner x','inner y','radius','rgb','alpha')),
        (WORD,ink,('word','dx','dy'))]):
        n.declare(name,args)
    for j,(name,fn) in enumerate([(SHEET,sample),(COAT,coat),(WORD,ink)]):
        n.define(name,fn(n),(315000,500+j*12000))
    # The two active surfaces on this screen are separated by x=0. Test
    # ownership BEFORE displacement so a bent edge never changes its source.
    b=n.blocks; v=n.v
    old=next(k for k in n.sequence(n.definition(PUBLIC_SHADER)) if b[k]['opcode']=='control_if_else')
    parent=b[old]['parent'];tail=b[old]['next']
    enabled=AND(eq(v('App flat'),1),AND(eq(v('App panel slot'),8),gt(arg('x'),0)))
    point=[sub(arg(a),mul(v('normal'+a.upper()),v('refraction'))) for a in 'xy']
    gate=n.emit(iff(enabled,[n.call(SHEET,*point)]),parent)
    b[parent]['next']=gate
    b[gate].update(opcode='control_if_else',next=tail)
    b[gate]['inputs']['SUBSTACK2']=[2,old]
    b[old].update(parent=gate,next=None)
    b[tail]['parent']=gate
