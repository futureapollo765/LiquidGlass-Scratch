"""Small original, editable Scratch costumes for the Studio launcher.

Stamp one complete image per symbol so touching strokes cannot build up
opacity during a transition. The Settings colors stay separately editable.
"""
from .ui_labels import append_svg

PREFIX = 'Studio mark '


def install_icons(target, assets):
    if any(c['name'].startswith(PREFIX) for c in target['costumes']):
        return

    def icon(key, w, stroke, body):
        svg = ('<g fill="none" stroke="#F5F7FF" stroke-linecap="round" '
               f'stroke-linejoin="round" stroke-width="{stroke}">{body}</g>')
        append_svg(target, assets, PREFIX + str(key), svg, w, w, w/2, w/2)

    icon('info', 22, 1.65, '<circle cx="11" cy="11" r="8.4"/>'
         '<path d="M9.5 10.4h1.6v5.1m-1.6 0h3.2"/>'
         '<circle fill="#F5F7FF" stroke="none" cx="11" cy="7" r="1.1"/>')
    icon('settings', 22, 1.35, '<path d="M5 3.5v2.9m0 3.8v8.3M11 3.5v8.3m0 3.8v2.9M17 3.5v4m0 3.8v7.2"/>'
         '<circle cx="5" cy="8.3" r="1.9"/><circle cx="11" cy="13.7" r="1.9"/>'
         '<circle cx="17" cy="9.4" r="1.9"/>')
    badges = [
        '<rect x="3.8" y="5" width="11.4" height="7.6" rx="1.3"/><path d="M7 14.7h5"/>',
        '<path d="M9 11a4.1 4.1 0 1 1 2-5"/><circle cx="11.4" cy="11.1" r="3.8"/>',
        '<circle cx="9.5" cy="9.5" r="2.65" fill="#F5F7FF"/>'
        '<path d="M9.5 3.2v1m0 10.6v1M3.2 9.5h1m10.6 0h1M5 5l.8.8m7.4 7.4.8.8M5 14l.8-.8m7.4-7.4L14 5"/>',
        '<path d="M4.5 6h6M4 9.5h11M8.5 13h6"/>',
        '<circle cx="6.2" cy="6.4" r="2"/><rect x="10.6" y="4.6" width="4" height="3.7" rx=".7"/>'
        '<rect x="4.3" y="11" width="10.2" height="3.6" rx="1.8"/>',
        '<path d="M4.4 5.8h10.2M4.4 9.5h10.2M4.4 13.2h10.2"/>',
    ]
    for index, body in enumerate(badges, 1):
        icon(index, 19, 1.45, body)

