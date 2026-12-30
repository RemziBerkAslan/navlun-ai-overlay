"""All target windows, screen reads and shell calls are simulated."""

import os
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont

from navlun_overlay import app, status, win32
from navlun_overlay.__main__ import main
from navlun_overlay.graphics import compact_logo, compose

PILL = (400, 60, 84, 28, 1.0, False, True)
FULL = (480, 10, 330, 75, 1.0, False, False)


def sample(text, inverted=False):
    color = 255 if inverted else 0
    tile = Image.new("L", (64, 16), color)
    font = ImageFont.truetype(
        str(Path(os.environ["WINDIR"]) / "Fonts" / "seguisb.ttf"), 12
    )
    ImageDraw.Draw(tile).text((1, 12), text, font=font, fill=255 - color, anchor="ls")
    return tile


class Captions(unittest.TestCase):
    def test_localized_states(self):
        for key, value in {
            "Listening": "Dinliyor",
            "Thinking": "Düşünüyor",
            "Speaking": "Konuşuyor",
        }.items():
            for inverted in (False, True):
                with self.subTest(key=key, inverted=inverted):
                    self.assertEqual(
                        status.STATUS_LABELS[
                            status.identify_status(sample(key, inverted))
                        ],
                        value,
                    )

    def test_rejects_unrelated_states_and_empty_images(self):
        for label in ("Stopping", "Working", "Sending", "Unknown", ""):
            with self.subTest(label=label):
                self.assertIsNone(status.identify_status(sample(label)))

    def test_bounds_including_hover(self):
        self.assertEqual(status.label_rect(PILL), (408, 68, 51, 16))
        self.assertEqual(
            status.label_rect((388, 48, 108, 53, 1.0, False, True)), (408, 68, 51, 16)
        )
        self.assertIsNone(status.label_rect(FULL))
        self.assertIsNone(status.label_rect((0, 0, 56, 56, 1, False, True)))
        for scale in (1, 1.25, 1.5, 2, 4, 8):
            box = (0, 0, round(101 * scale), round(28 * scale), scale, True, True)
            rect = status.label_rect(box)
            if rect:
                self.assertLessEqual(rect[2], round(68 * scale))
                self.assertLessEqual(rect[3], round(16 * scale))
                self.assertLessEqual(rect[0] + rect[2], box[2])
                self.assertLessEqual(rect[1] + rect[3], box[3])

    def test_label_is_read_only_at_verified_target(self):
        with (
            patch.object(win32, "official_window", return_value=7),
            patch.object(win32, "box_for", return_value=PILL),
            patch.object(win32, "read_status", return_value="Speaking") as read,
        ):
            self.assertEqual(app.status_for((3, 7), PILL), "Speaking")
            read.assert_called_once_with(408, 68, 51, 16)

    def test_no_screen_read_for_stale_or_moved_windows(self):
        with (
            patch.object(win32, "official_window", return_value=5),
            patch.object(win32, "box_for", return_value=FULL),
            patch.object(win32, "read_status") as read,
        ):
            for task in (None, 7, 5):
                self.assertIsNone(app.status_for((1, task), PILL))
            self.assertIsNone(app.status_for((1, 5), FULL))
            read.assert_not_called()

    def test_oversized_or_invalid_regions_never_open_display(self):
        with patch.object(win32, "display_dc") as dc:
            for size in ((0, 16), (-4, 16), (100, 0), (545, 16), (70, 129)):
                self.assertIsNone(win32.read_status(0, 0, *size))
            dc.assert_not_called()


class Overlay(unittest.TestCase):
    def test_offline_cli_does_not_connect(self):
        with patch.object(app, "run") as run, patch.object(win32, "display_dc") as dc:
            main(["--self-test"])
            run.assert_not_called()
            dc.assert_not_called()

    def test_cli_flags(self):
        with patch.object(app, "run") as run:
            main(["--follow", "--no-status"])
            run.assert_called_once_with(follow=True, detect_status=False)

    def test_follow_does_not_launch_or_sample_when_disabled(self):
        with (
            patch.object(app, "win") as native,
            patch.object(app, "anchor", return_value=PILL),
            patch.object(app, "status_for") as read,
        ):
            native.TrayIcon = win32.TrayIcon
            native.TRAY = win32.TRAY
            native.window.return_value = 8
            native.icon_file.return_value = 9
            layer = app.Layer(follow=True, detect_status=False)
            native.shell_open.assert_not_called()
            native.draw_layer.assert_called_once()
            self.assertEqual(native.window.call_args.args[0], 0x080800A0)
            layer.detect_status = True
            layer.paused = True
            layer.refresh()
            native.show.assert_called_once_with(layer.view, 0)
            read.assert_not_called()

    def test_window_identity_rejects_other_package(self):
        with (
            patch.object(win32, "find", side_effect=[5, None]),
            patch.object(win32, "thread_pid"),
            patch.object(win32, "open_proc", return_value=6),
            patch.object(win32, "family", return_value=0),
            patch.object(win32, "image_name") as name,
            patch.object(win32, "close_proc") as close,
        ):
            self.assertIsNone(win32.official_window("Skydive"))
            name.assert_not_called()
            close.assert_called_once_with(6)

    def test_badge_width_and_unknown_state(self):
        self.assertEqual(compact_logo(1.0).size, (94, 28))
        self.assertEqual(compact_logo(1.0, "Listening").size, (164, 28))
        self.assertEqual(compact_logo(2.0, "Speaking").size, (368, 56))
        self.assertEqual(
            compact_logo(1.0, "Other").tobytes(), compact_logo(1.0).tobytes()
        )

    def test_editor_stays_clear_on_both_sides(self):
        for right in (False, True):
            frame, x, y = compose(320, 70, 1.0, right)
            self.assertIsNone(
                frame.crop((x + 20, y, x + 300, y + 70)).getchannel("A").getbbox()
            )
            self.assertIsNotNone(frame.getbbox())


if __name__ == "__main__":
    unittest.main()
