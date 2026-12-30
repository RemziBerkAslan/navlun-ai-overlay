"""Render the logo, caption and transparent frame at the current monitor DPI."""

import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .status import STATUS_LABELS

HERE = Path(__file__).resolve().parent / "assets"


@lru_cache(maxsize=24)
def compact_logo(scale, status=None):
    # Independent, non-interactive badge. Leave the entire task pill and orb untouched.
    caption = STATUS_LABELS.get(status)
    badge_width = 94 if not caption else (164 if status == "Listening" else 184)
    w0, h0 = round(badge_width * scale), round(28 * scale)
    k = 3
    size = w0 * k, h0 * k
    image = Image.new("RGBA", size)
    mask = Image.new("L", size)
    frame = (0, 0, size[0] - 1, size[1] - 1)
    ImageDraw.Draw(mask).rounded_rectangle(frame, radius=size[1] // 2, fill=255)
    brush = ImageDraw.Draw(image)
    for y in range(size[1]):
        t = y / (size[1] - 1)
        brush.line(
            (0, y, size[0], y),
            fill=(round(30 - 17 * t), round(49 - 24 * t), round(123 - 45 * t), 255),
        )
    image.putalpha(mask)
    brush.rounded_rectangle(
        frame,
        radius=size[1] // 2,
        outline=(92, 116, 193, 255),
        width=max(1, round(0.8 * scale * k)),
    )
    with Image.open(HERE / "navlun-ai.png") as src:
        logo = src.convert("RGBA").resize(
            (round(72 * k * scale), round(14.4 * k * scale)), Image.Resampling.LANCZOS
        )
        image.alpha_composite(
            logo,
            (round(11 * k * scale), (size[1] - logo.height) // 2 - round(scale * k)),
        )
    if caption:

        def px(value):
            return round(value * k * scale)

        brush.line((px(92), px(7), px(92), px(21)), fill="#546AAB", width=px(0.8))
        brush.ellipse((px(100), px(11.5), px(105), px(16.5)), fill="#FF983F")
        font = ImageFont.truetype(
            str(Path(os.environ["WINDIR"]) / "Fonts" / "seguisb.ttf"), px(12)
        )
        brush.text((px(110), px(13.6)), caption, font=font, anchor="lm", fill="#FFFFFF")
    return image.resize((w0, h0), Image.Resampling.LANCZOS)


def compose(width, height, scale, right):
    def px(v):
        return round(v * scale)

    wing, pad, shade = px(112), px(4), px(9)
    ox, oy = shade + pad + (0 if right else wing), shade + pad
    w0, h0 = width + wing + 2 * oy, height + 2 * oy
    k = 3
    size = (w0 * k, h0 * k)
    frame = (shade * k, shade * k, (w0 - shade) * k - 1, (h0 - shade) * k - 1)
    radius = min(px(18), height // 2)
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle(frame, radius=k * (radius + pad), fill=255)
    shadow = Image.new("RGBA", size, (5, 12, 43, 0))
    shadow.putalpha(
        mask.filter(ImageFilter.GaussianBlur(px(4) * k)).point(lambda a: a * 0.31)
    )
    art = Image.new("RGBA", size, (0, 0, 0, 0))
    brush = ImageDraw.Draw(art)
    for j in range(frame[1], frame[3] + 1):
        t = (j - frame[1]) / max(1, frame[3] - frame[1])
        brush.line(
            (0, j, size[0], j),
            fill=(round(30 - 17 * t), round(49 - 24 * t), round(123 - 45 * t), 255),
        )
    art.putalpha(mask)
    brush.rounded_rectangle(
        frame,
        radius=k * (radius + pad),
        outline=(79, 101, 171, 255),
        width=max(1, px(1) * k - 1),
    )
    midx = round(k * (shade + (wing + pad) / 2 + px(2)))
    if right:
        midx = w0 * k - midx
    midy = h0 * k // 2
    with Image.open(HERE / "navlun-ai.png") as logo:
        logo = logo.convert("RGBA").resize(
            (px(82) * k, round(16.4 * scale * k)), Image.Resampling.LANCZOS
        )
        art.alpha_composite(
            logo, (midx - logo.width // 2, midy - round(15 * scale * k))
        )
    font = ImageFont.truetype(
        str(Path(os.environ["WINDIR"]) / "Fonts" / "segoeui.ttf"),
        round(10.7 * k * scale),
    )
    brush.text(
        (midx, midy + round(8 * k * scale)),
        "Bilgisayar kontrolü",
        font=font,
        anchor="mm",
        fill="#E2EBFF",
    )
    shadow.alpha_composite(art)
    out = shadow.resize((w0, h0), Image.Resampling.LANCZOS)
    # Entire input area is transparent: no pixel over text, mic, stop or alerts.
    ImageDraw.Draw(out).rounded_rectangle(
        (ox - 1, oy - 1, ox + width, oy + height), radius=radius + 1, fill=(0, 0, 0, 0)
    )
    return out, ox, oy
