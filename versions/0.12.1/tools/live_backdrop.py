"""A moving, refractable Scratch backdrop shared by every surface.

The renderer has two full-size source costumes and their matching texel
banks. A single camera transform drives both Pen presentation and inverse
sampling, including zero blur, prefiltered blur and private sheets. The
lower-light map stays in stage space. It has already sampled the backdrop.
"""
from .glass_material import SAMPLE_BG
from .menu_layers import insert_before, procs, wrap_cond
from .stable_pen import Node, arg, go, iff
from .ui_components import UIProgram, add, div, eq, gt, join, mul, sub
from .ui_labels import costume

BACKDROP = 'Backdrop x %s y %s zoom %s'
FRAME = 'LG commit backdrop'
X, Y, Z = 'LG view x', 'LG view y', 'LG view scale'
REQUEST = ('LG pan x', 'LG pan y', 'LG zoom')


def request(n):
    v = n.v
    result = [n.set(REQUEST[2], div(arg('zoom'), 100)), *n.clip(REQUEST[2], 1, 1.5)]
    for name, axis, radius in zip(REQUEST, 'xy', (240, 180)):
        # Keep opaque content across all four edges even if a drag goes
        # outside the stage. The 150% cap is also safe at Scratch's size fence.
        extent = mul(radius, sub(v(REQUEST[2]), 1))
        result.extend([n.set(name, add(0, arg(axis))), *n.clip(name, sub(0, extent), extent)])
    return result


def commit(n):
    v = n.v
    body = []
    for key, dest in zip(REQUEST, (X, Y, Z)):
        body += [n.set(dest, v(key)), n.set('preparedScene', join(v('preparedScene'), join('/', v(dest))))]
    # Terminate this tuple before length-prefixed slot IDs.
    body.append(n.set('preparedScene', join(v('preparedScene'), '|')))
    return body


def sample(n, code):
    # Change only the source coordinate at the boundary of each sampler.
    # Screen-space normals, rim light, nested glass and the Settings layout
    # all remain in points. A blur radius also describes a length in points.
    b = n.blocks
    seen = set()
    for k in procs(n, n.definition(code), 'argument_reporter_string_number'):
        name = b[k]['fields']['VALUE'][0]
        if name not in ('x', 'y', 'blur') or b[k]['shadow']:
            continue
        seen.add(name)
        parent = b[k]['parent']
        offset = {'x': X, 'y': Y}.get(name)
        expr = sub(arg(name), n.v(offset)) if offset else arg(name)
        socket, = [s for s in b[parent]['inputs'].values() if s[1] == k]
        socket[1] = n.emit(div(expr, n.v(Z)), parent)
        n.remove(k)
    if not {'x', 'y'} <= seen:
        raise ValueError('Missing source coordinates in ' + code)


def install_backdrop(target, studio):
    n = UIProgram(target, exporting=not studio)
    b, v = n.blocks, n.v
    if BACKDROP in n.procs:
        return
    n.declare(BACKDROP, ('x', 'y', 'zoom'), (0, 0, 100))
    n.declare(FRAME, ())
    n.define(BACKDROP, request(n), (488000, 200))
    n.define(FRAME, commit(n), (488000, 3200))
    n.target['variables'][n.storage(Z)[1]][1] = 1
    n.target['variables'][n.storage(REQUEST[2])[1]][1] = 1
    init = n.definition('LG initialize')
    n.attach(init, [n.call(BACKDROP,0,0,100), n.set(X,0), n.set(Y,0), n.set(Z,1)], b[init]['next'])
    sample(n, 'LG background %s %s')
    sample(n, SAMPLE_BG)
    render = n.definition('LG render')
    scene = next(k for k in n.sequence(render) if b[k]['fields'].get('VARIABLE', [''])[0] == 'preparedScene')
    n.attach(scene, [n.call(FRAME)], b[scene]['next'])
    # Static frames retain the 45-band presentation path. When zoomed,
    # stamp one full opaque source instead of independently magnifying
    # 45 cropped textures, which would expose hairline seams while moving.
    bands, = [k for k in procs(n,render,'control_repeat') if b[k]['inputs']['TIMES']==[1,[4,'45']]]
    band_if = b[b[bands]['inputs']['SUBSTACK'][1]]['next']
    assert b[band_if]['opcode'] == 'control_if'
    wrap_cond(n, band_if, eq(v(Z), 1))
    insert_before(n, bands, [iff(gt(v(Z), 1), [
        Node('pen_penUp'), iff(eq(v('frameBG'), 2), [costume('Calibration grid')], [costume('Reference photo')]),
        Node('looks_setsizeto', {'SIZE': mul(100, v(Z))}), go(v(X), v(Y)), Node('pen_stamp'),
        Node('looks_setsizeto', {'SIZE': 100})])])
    # Switching back to the identity must also restore untouched bands.
    prev, = [k for k in procs(n,render,'data_setvariableto') if b[k]['fields']['VARIABLE'][0]=='previousBG']
    n.attach(prev, [iff(gt(v(Z), 1),[n.set('previousBG', 0)])], b[prev]['next'])
