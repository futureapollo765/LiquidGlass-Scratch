"""One live bevel for stage surfaces, stacked views, switches and sliders.

The samples in LG bend curve describe the slope of a superelliptic lens.
They contain no image coordinates or color data. Each Pen texel uses this
frame's signed distance, normal, strength, source transform and material.
EffOnly remains selectable for projects authored with quadratic offsets.
"""
from math import asin, atan, sin, tan

from .glass_material import SAMPLE_BG, set_list
from .live_backdrop import FRAME
from .menu_layers import SHADE, insert_before, li, procs
from .panel_optics import PUBLIC_NORMAL
from .reference_refraction import effonly_offset
from .stable_pen import arg, iff
from .switch_optics import HT, HS, REFRACT, STRIP
from .ui_components import (AND, UIProgram, abs_, add, div, eq, floor, gt, join,
                            lt, math, minimum, mul, square, sub)


PROFILE = 'Lens profile %s'
BEND = 'LG bend band %s distance %s strength %s'
MODE, TABLE = 'LG lens profile', 'LG bend curve'
SHIFT, FOCUS = 'LG displacement', 'LG focus'
STEPS = 128
SCALE = 32


def bend_curve():
    """Normal incidence, Snell refraction and lateral travel to the substrate.

    u goes from the flat interior to the outer lip. Stop slightly before
    the vertical tangent to keep the one-point outer samples stable.
    These are visual calibration parameters, independent of control size.
    """
    result = []
    for k in range(STEPS + 1):
        u = .94 * k / STEPS
        height = (1 - u ** 2.4) ** (1 / 2.4)
        angle = atan((u / height) ** 1.4)
        exit_angle = angle - asin(sin(angle) / 1.46)
        result.append(round((1.72 + height) * tan(exit_angle), 7))
    # Duplicate the endpoint so a fractional lookup at exactly one is valid.
    return result + result[-1:]


def bend(n):
    v = n.v
    band, distance, strength = map(arg, ('band', 'distance', 'strength'))
    width, u, k = v('LG bevel'), v('LG slope'), v('LG bend index')
    # The authored reflection band follows the short axis. Compress only
    # the optical depth on large panes. Geometry and joins stay untouched.
    active = AND(gt(band, 0), gt(abs_(strength), 0))
    curve = [n.set('LG bevel', div(band, math('sqrt', add(1, div(square(band), SCALE*SCALE))))),
             iff(gt(distance, sub(0, width)), [
                 n.set('LG slope', 1),
                 iff(lt(distance, 0), [n.change('LG slope', div(distance, width))]),
                 n.set('LG bend index', add(1, floor(mul(STEPS, u)))),
                 n.set('LG near slope', n.item(TABLE, k)),
                 n.set('LG arc', add(v('LG near slope'),
                     mul(sub(add(1, mul(STEPS, u)), k),
                         sub(n.item(TABLE, add(k, 1)), v('LG near slope'))))),
                 n.set(SHIFT, mul(strength, mul(width, v('LG arc')))),
                 # Keep a diffuse center and clearer moving contours at the lip.
                 n.set(FOCUS, sub(1, mul(.9, mul(mul(square(u), sub(3, mul(2, u))),
                                                 minimum(1, abs_(strength))))))])]
    return [n.set(SHIFT, 0), n.set(FOCUS, 1),
            iff(active, [iff(eq(v(MODE), 'EffOnly'),
                             [n.set(SHIFT, effonly_offset(band, distance, strength))], curve)])]


def install_optics(target, studio):
    n = UIProgram(target, exporting=not studio)
    b, v = n.blocks, n.v
    if PROFILE in n.procs:
        return
    set_list(n, TABLE, bend_curve())
    n.declare(PROFILE, ('profile',), ('Liquid',))
    n.declare(BEND, ('band', 'distance', 'strength'))
    n.define(PROFILE, [n.set(MODE, 'Liquid'),
                       iff(eq(arg('profile'), 'EffOnly'), [n.set(MODE, 'EffOnly')])], (488000, 5000))
    n.define(BEND, bend(n), (488000, 6000))
    # One native L hat doubles as the text-entry key. Reuse the ordinary
    # field input in focus, including keyboard submission and pasted text.
    key, = [k for k,z in b.items() if isinstance(z,dict) and z['opcode']=='event_whenkeypressed'
            and z['fields']['KEY_OPTION'][0]=='l']
    n.attach(key, [iff(eq(v('UI text focus'),0),[
        iff(eq(v(MODE),'Liquid'),[n.call(PROFILE,'EffOnly')],[n.call(PROFILE,'Liquid')])])], b[key]['next'])
    init = n.definition('LG initialize')
    n.attach(init, [n.call(PROFILE, 'Liquid')], b[init]['next'])
    frame = n.definition(FRAME)
    n.attach(frame, [n.set('preparedScene', join(v('preparedScene'), join('/', v(MODE))))], b[frame]['next'])

    def replace(code, field, band, d, strength, gain=None):
        key, = [i for i in procs(n, n.definition(code), 'data_setvariableto')
                if b[i]['fields']['VARIABLE'][0] == field]
        insert_before(n, key, [n.call(BEND, band, d, strength)])
        n.remove(b[key]['inputs']['VALUE'][1])
        b[key]['inputs']['VALUE'] = [2, v(SHIFT) if gain is None else n.emit(mul(v(SHIFT), gain), key)]
        return key

    def sharpen(key, blur):
        n.attach(key, [n.set(blur, mul(v(blur), v(FOCUS)))], b[key]['next'])

    glass = replace(PUBLIC_NORMAL, 'refraction', v('band'), v('D'), v('shadeDistortion'), v('opticalGain'))
    sharpen(glass, 'shadeMatBlur')
    owner = li(n, 'owner', arg('layer'))
    replace(SHADE, 'UI lens offset', v('UI lens band'), v('UI distance'), n.item('distortion', owner))
    tap, = [k for k in procs(n, n.definition(SHADE), 'procedures_call')
            if b[k]['mutation']['proccode'] == SAMPLE_BG]
    blur = list(b[tap]['inputs'].values())[2]
    n.remove(blur[1])
    blur[1] = n.emit(mul(v(FOCUS), n.item('matBlur', owner)), tap)
    replace(STRIP, 'UI switch offset', v('UI optical band'),
            sub(v('UI lens distance'), div(v(HT), 2)), v('UI optical strength'))
    replace(REFRACT, 'UI rail inset', v('UI optical band'),
            div(sub(v(HS), v(HT)), 2), v('UI optical strength'))

