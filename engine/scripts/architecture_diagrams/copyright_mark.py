"""The AkmKawser copyright mark every architecture picture carries: a faint tiled text and a corner line."""
from alex_xu_diagrams import wrap_svg, _text


STRIP = 30  # extra white strip under the picture for the corner line


def marked_svg(body, w, h):
    s = [body, '<g opacity="0.10">']
    for row, y in enumerate(range(90, h + 1, 150)):
        for x in range(60 + (row % 2) * 190, w, 380):
            s.append(f'<g transform="rotate(-28 {x + 100} {y})">'
                     + _text(x, y, "\u00a9 AkmKawser", 34, "#1F4E79", "start", 700) + '</g>')
    s.append('</g>')
    s.append(_text(w - 30, h + STRIP - 9, "\u00a9 2026 AkmKawser", 16, "#2F6690", "end", 700))
    return wrap_svg("".join(s), w, h + STRIP)
