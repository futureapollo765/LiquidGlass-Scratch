"""Route the older 0.7.4 shell through the same response as the native controls."""
import json

from .gesture_spring import BUTTON_BASE, FOLLOW, SURFACE, remove_range
from .menu_layers import insert_before, procs, replace_body, wrap_cond
from .menu_timing import SOLVE
from .motion_layout import GEOMETRY, PULL, set_socket
from .stable_pen import arg, iff
from .ui_components import AND, OR, add, div, eq, gt, maximum, minimum, mul, repeat
from .stretch_gesture import GESTURE

RESPONSE = .34
# A pointer that is still down needs a shorter tracking period. Every free
# transition, including the return to the anchor, uses the full response.
TRACK = .18 / RESPONSE
PERIOD = 'UI surface response'
RATE = 'UI button velocity '


def button_base(n):
    o=arg('owner'); v=n.v
    get=lambda k:n.item(k,o)
    lift=add(1,get('UI surface lift'))
    body=[n.set('UI layout gain',lift),n.set('UI button goal',0),
          iff(eq(v('UI hover id'),o),[n.set('UI button goal',.05)]),
          iff(eq(v('UI pressed id'),o),[n.set('UI button goal',get('UI press gain'))]),
          n.call(SURFACE,o,v('UI button goal'),get('UI grip bounce'))]
    for dim in 'whr':
        key='UI button base '+dim
        # The public Glass call already factors in surface lift. Animate the
        # unscaled layout, then put the same lift back exactly once.
        body.extend([n.set('UI base target',div(get('t'+dim),v('UI layout gain'))),
            iff(eq(get('UI button base ready'),0),[
                n.replace(key,o,v('UI base target')),n.replace(RATE+dim,o,0)],[
                n.call(SOLVE,get(key),get(RATE+dim),v('UI base target'),v(PERIOD),
                       get('UI grip bounce'),get('UI grip seconds')),
                n.replace(key,o,v('UI spring p')),n.replace(RATE+dim,o,v('UI spring v'))]),
            n.replace(dim,o,maximum(0 if dim=='r' else 1,mul(get(key),lift)))])
    # Overshoot may temporarily invert a requested change from wide to
    # narrow. Keep the visible arcs valid while retaining spring momentum.
    body.append(n.replace('r',o,minimum(get('r'),div(minimum(get('w'),get('h')),2))))
    return [iff(eq(get('UI kind'),'Button'),[*body,n.replace('UI button base ready',o,1)])]


def install(n,studio):
    b=n.blocks; v=n.v; period=v(PERIOD)
    # Scratch runs the layout and settle passes in one frame, so they can
    # share this clock without adding a timing input to every legacy call.
    begin=n.sequence(n.definition('UI begin'))[-1]
    n.attach(begin,[n.set(PERIOD,RESPONSE),
        *([iff(eq(v('App running'),1),[n.set(PERIOD,v('App time'))])] if studio else [])],None)
    if studio:
        # Match the presentation's elapsed time clamp on slow frames. Keep
        # fresh slots at rest until their first real timer sample.
        for name,field in [(SURFACE,'UI grip delta'),('UI track controls','UI motion dt')]:
            clock=next(k for k in procs(n,n.definition(name),'data_setvariableto')
                       if b[k]['fields']['VARIABLE'][0]==field and isinstance(b[k]['inputs']['VALUE'][1],str))
            n.attach(clock,[iff(eq(v('App running'),1),[n.set(field,v('App elapsed'))])],b[clock]['next'])
    seconds=json.loads(n.procs[SOLVE]['argumentids'])[3]
    for code,count,interval in [(SURFACE,1,period),(FOLLOW,1,mul(TRACK,period)),(PULL,4,period)]:
        calls=[k for k in procs(n,n.definition(code),'procedures_call') if b[k]['mutation']['proccode']==SOLVE]
        if len(calls)!=count:raise ValueError('Unexpected spring calls in '+code)
        for k in calls:set_socket(n,k,seconds,interval)
    # Normally hold the displayed position for the release event itself.
    # With animations disabled, complete the release and clear velocity now.
    grip=n.sequence(n.definition(PULL))[0]
    released=b[grip]['inputs']['SUBSTACK2'][1]
    wrap_cond(n,released,gt(period,0))
    insert_before(n,released,[iff(eq(period,0),[n.replace(GESTURE,arg('owner'),0)])])

    reset=n.sequence(n.definition('UI reset'))[-1]
    rates=['UI press gain']+[RATE+dim for dim in 'xywhr']+['UI destination speed '+ax for ax in 'xy']
    n.attach(reset,[cmd for rate in rates for cmd in
                    (n.clear(rate),repeat(8,[n.add(rate,0)]))],None)
    # Layout precedes input. Keep the last visible bounds for hit testing
    # and integrate the new hover/press exactly once, after the pointer pass.
    button=n.definition(next(code for code in n.procs if code.startswith('Button %s x ')))
    old=next(k for k in procs(n,button,'procedures_call') if b[k]['mutation']['proccode']==SURFACE)
    width=next(k for k in procs(n,button,'data_replaceitemoflist') if b[k]['fields']['LIST'][0]=='UI resting width')
    pressed=b[width]['parent']; hover=b[pressed]['parent']
    if any(b[k]['opcode']!='control_if' for k in (hover,pressed)):raise ValueError('Unknown Button lift')
    slot=v('UI slot'); circle=OR(eq(v('UI shape'),3),eq(v('UI shape'),'circle'))
    remove_range(n,hover,pressed,[n.replace('UI press gain',slot,add(.08,mul(.08,circle)))])
    remove_range(n,old,old,[n.replace('UI grip bounce',slot,arg('bounce')),
        iff(eq(n.item('UI button base ready',slot),0),[n.replace('UI surface lift',slot,0)])])
    replace_body(n,BUTTON_BASE,button_base(n))
    settle=n.definition('UI settle'); i=v('UI settle id')
    for axis in 'xy':
        anchor='UI anchor shown '+axis
        # The first write initializes a new slot. The second is the actual
        # per-frame pose. Avoid filtering an already animated App anchor twice.
        start,pose=sorted((k for k in procs(n,settle,'data_replaceitemoflist')
                           if b[k]['fields']['LIST'][0]==anchor),
                          key=lambda k:b[k]['inputs']['ITEM'][1]==v('UI pose base'))
        n.attach(start,[n.replace(RATE+axis,i,0)],b[start]['next'])
        old=b[pose]['parent']
        if b[old]['opcode']!='control_if':raise ValueError('Unexpected Button anchor stack')
        body=[n.call(SOLVE,n.item(anchor,i),n.item(RATE+axis,i),v('UI pose base'),period,
                     n.item('UI grip bounce',i),n.item('UI grip seconds',i)),
              n.set('UI pose base',v('UI spring p')),n.replace(RATE+axis,i,v('UI spring v'))]
        if studio:body=[iff(eq(v('App running'),1),[n.replace(RATE+axis,i,0)],body)]
        remove_range(n,old,old,[iff(eq(n.item('UI kind',i),'Button'),body)])

    # A live change of the expanded Menu destination used the last frame's
    # exponential blend. Use the Menu's own clock and bounce. Its four
    # independent travel and growth durations still drive the actual open.
    o=arg('owner'); layout=n.definition(GEOMETRY)
    for axis in 'xy':
        dest='UI destination '+axis; key='UI open '+axis; rate='UI destination speed '+axis
        save=next(k for k in procs(n,layout,'data_replaceitemoflist') if b[k]['fields']['LIST'][0]==dest)
        old=b[save]['parent']
        if b[old]['opcode']!='control_if':raise ValueError('Unexpected Menu destination stack')
        moving=AND(gt(n.item('UI last open phase',o),0),eq(n.item('UI motion kind',o),'Menu'))
        remove_range(n,old,old,[iff(moving,[
            n.call(SOLVE,n.item(dest,o),n.item(rate,o),v(key),period,
                   n.item('UI menu bounce',o),n.item('UI frame seconds',o)),
            n.set(key,v('UI spring p')),n.replace(rate,o,v('UI spring v'))],
            [n.replace(rate,o,0)])])
    first=n.sequence(settle)[0]
    if b[first]['fields']['VARIABLE'][0]!='UI motion relax':raise ValueError('Unexpected UI settle entry')
    b[settle]['next']=b[first]['next']; b[b[first]['next']]['parent']=settle
    n.remove(first)
