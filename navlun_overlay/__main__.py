"""Command line and offline rendering check."""

import argparse
import sys

from . import PRODUCT, __version__


def self_test():
    from PIL import Image

    from .app import anchor
    from .graphics import HERE, compact_logo, compose
    from .status import STATUS_LABELS, status_templates

    if anchor((None, None)) is not None:
        raise RuntimeError("Missing windows should not have an anchor")
    with Image.open(HERE / "navlun-ai.ico") as icon:
        icon.load()
    for state in STATUS_LABELS:
        if not status_templates()[state]:
            raise RuntimeError("Missing local status font")
        badge = compact_logo(1.0, state)
        if badge.height != 28 or not badge.getbbox():
            raise RuntimeError("Badge rendering failed")
    frame, x, y = compose(320, 72, 1.0, False)
    if frame.getpixel((x + 160, y + 36))[3]:
        raise RuntimeError("The editor must stay transparent")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=PRODUCT, description="Skydive için bağımsız Türkçe durum rozeti."
    )
    parser.add_argument(
        "--version", action="version", version=f"{PRODUCT} {__version__}"
    )
    parser.add_argument(
        "--follow", action="store_true", help="Skydive'ı açmadan bekle."
    )
    parser.add_argument(
        "--no-status", action="store_true", help="Durum alanının piksellerini okuma."
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Pencere açmadan çizimi sınayıp çık."
    )
    args = parser.parse_args(argv)
    if sys.platform != "win32":
        parser.error("Windows gerekli.")
    if args.self_test:
        self_test()
        return
    from .app import run

    run(follow=args.follow, detect_status=not args.no_status)


if __name__ == "__main__":
    main()
