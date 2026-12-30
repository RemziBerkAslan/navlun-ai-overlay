"""Generate the README preview with the application's own renderer."""

from pathlib import Path

from PIL import Image

from navlun_overlay.graphics import compact_logo
from navlun_overlay.status import STATUS_LABELS


def main():
    badges = [compact_logo(2, key) for key in STATUS_LABELS]
    gap = 22
    preview = Image.new("RGBA", (sum(b.width for b in badges) + 4 * gap, 56 + gap * 2))
    x = gap
    for badge in badges:
        preview.alpha_composite(badge, (x, gap))
        x += badge.width + gap
    preview.save(Path(__file__).resolve().parents[1] / "docs" / "preview.png")


if __name__ == "__main__":
    main()
