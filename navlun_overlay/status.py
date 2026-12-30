"""Local matching of a fixed set of Turkish status captions."""

import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

STATUS_LABELS = {
    "Listening": "Dinliyor",
    "Thinking": "Düşünüyor",
    "Speaking": "Konuşuyor",
}


def glyph_signature(label):
    """Normalize the small, light or dark status label to two ink masks."""
    gray = label.convert("L")
    w0, h0 = gray.size
    low, high = gray.getextrema()
    if high - low < 40:
        return None
    bg = sorted(
        gray.getpixel((i, j)) for i in (0, w0 // 2, w0 - 1) for j in (0, h0 - 1)
    )[2]
    sign = 1 if high - bg >= bg - low else -1
    span = max(high - bg, bg - low)
    ink = gray.point(lambda v: max(0, min(255, round((v - bg) * sign * 255 / span))))
    bounds = ink.point(lambda v: 255 if v >= 85 else 0).getbbox()
    if not bounds:
        return None
    x0, y0, x1, y1 = bounds
    if not 2.7 <= (x1 - x0) / (y1 - y0) <= 5.7 or (y1 - y0) < h0 * 0.45:
        return None
    norm = ink.crop(bounds).resize((64, 16), Image.Resampling.BILINEAR)
    norm = norm.filter(ImageFilter.GaussianBlur(0.55))

    def mask(cutoff):
        raw = norm.point(lambda v: 255 if v >= cutoff else 0, mode="1")
        return int.from_bytes(raw.tobytes(), "big")

    return mask(65), mask(137)


@lru_cache(maxsize=1)
def status_templates():
    # Explicitly reject similar control labels, especially during stop transitions.
    templates = {key: set() for key in STATUS_LABELS}
    templates.update({key: set() for key in ("Stopping", "Working", "Sending")})
    fonts = Path(os.environ["WINDIR"]) / "Fonts"
    for filename in ("SegUIVar.ttf", "segoeui.ttf", "seguisb.ttf"):
        if not (fonts / filename).is_file():
            continue
        for size in (11, 12, 13, 15, 18, 24, 36):
            font = ImageFont.truetype(str(fonts / filename), size)
            for name, examples in templates.items():
                tile = Image.new("L", (size * 6, round(size * 1.55)))
                ImageDraw.Draw(tile).text(
                    (size // 4, round(size * 1.12)),
                    name,
                    font=font,
                    fill=255,
                    anchor="ls",
                )
                sig = glyph_signature(tile)
                if sig:
                    examples.add(sig)
    return templates


def identify_status(label):
    sig = glyph_signature(label)
    if not sig:
        return None
    scores = []
    for name, examples in status_templates().items():
        if not examples:
            continue
        # Compare edges and solid strokes separately to tolerate DPI antialiasing.
        distance = min(
            ((sig[0] ^ a).bit_count() + (sig[1] ^ b).bit_count() for a, b in examples),
            default=2048,
        )
        scores.append((distance, name))
    if len(scores) < 2:
        return None
    scores.sort()
    best, name = scores[0]
    if name not in STATUS_LABELS or best > 305 or scores[1][0] - best < 45:
        return None
    return name


def label_rect(box):
    x, y, width, height, s, _, compact = box
    if not compact:
        return None
    # The task pill has a 12-DIP transparent margin per side on hover.
    hover = abs(height / s - 53) <= 2
    if not hover and abs(height / s - 28) > 2:
        return None
    inner = width / s - (24 if hover else 0)
    if not 70 <= inner <= 101:
        return None
    cx, cy = x + width / 2, y + height / 2
    # Eight DIPs from the left, ending before the native stop button.
    left = round(cx - (inner / 2 - 8) * s)
    top = round(cy - 6 * s)
    return left, top, round((inner - 33) * s), round(16 * s)
