"""Protect menu corner interpolation from overshoot without damping the body."""
from .menu_handoff import GEOMETRY as SHEET
from .menu_layers import POSE, clamp1, insert_before, li, mix
from .motion_layout import GEOMETRY as ROOT, set_socket
from .stable_pen import arg
from .ui_components import UIProgram, abs_, div, maximum, minimum


def apply_safe_geometry(target, *, studio):
    n = UIProgram(target, exporting=not studio)

    corner = 'UI sheet corner radius'
    if corner in n.var_ids:
        return

    def writes(procedure, field, name):
        return [key for key in n.sequence(n.definition(procedure))
                if n.blocks[key]['fields'].get(field, [None])[0] == name]

    # Geometry already uses abs(panel width) with 8..440 limits. Store the
    # same width for the child header and ink so a negative input cannot put
    # them on the fallback path that ignores the panel's live stretch.
    width, = writes(POSE, 'LIST', 'UI menu panel width')
    set_socket(n, width, 'ITEM', minimum(440, maximum(8, abs_(arg('width')))))

    # The physical spring can overshoot by 37% at bounce .70. Extrapolating a
    # capsule's radius down to a smaller corner would briefly square it off.
    # Only bound the radius mix. Travel, body size and drag stay on the spring.
    root, _, _ = writes(ROOT, 'VARIABLE', 'UI blended radius')
    set_socket(n, root, 'VALUE', mix(n.v('UI rounded start'), maximum(0, arg('radius')),
                                    clamp1(n.v('UI size phase'))))
    child, = writes(SHEET, 'LIST', 'UI layer r')
    i = arg('layer')
    half = div(minimum(li(n, 'w', i), li(n, 'h', i)), 2)
    # UI sheet growth is already lower-bounded at zero. Store the result
    # once instead of expanding the whole blend inside every comparison.
    radius = mix(n.v('UI origin r'), maximum(0, arg('radius')),
                 minimum(1, n.v('UI sheet growth')))
    insert_before(n, child, [n.set(corner, radius), *n.clip(corner, 0, half)])
    set_socket(n, child, 'ITEM', n.v(corner))
