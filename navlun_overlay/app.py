"""Tray commands and window tracking for a non-interactive Windows overlay."""

import ctypes as c
import os
import time
from ctypes import wintypes as w
from pathlib import Path

from . import win32 as win
from .graphics import HERE, compact_logo, compose
from .status import label_rect


def anchor(windows):
    main, task = windows
    box = win.box_for(main)
    pill = win.box_for(task, True)
    if pill and (not box or box[-1] or label_rect(pill)):
        return pill
    return box


def status_for(windows, box):
    # Only the task window, even if the command editor remains open.
    area = label_rect(box)
    if (
        not area
        or not windows[1]
        or win.official_window("Skydive task") != windows[1]
        or win.box_for(windows[1], True) != box
    ):
        return None
    return win.read_status(*area)


class Layer:
    def __init__(self, follow, detect_status):
        self.detect_status = detect_status
        self.owner = win.window(
            0x80, "STATIC", win.TITLE, 0x80000000, 0, 0, 0, 0, None, None, None, None
        )
        # WS_EX_NOACTIVATE | WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_TRANSPARENT
        self.view = win.window(
            0x080800A0,
            "STATIC",
            win.TITLE + " · logo",
            0x80000000,
            0,
            0,
            0,
            0,
            None,
            None,
            None,
            None,
        )
        if not self.owner or not self.view:
            raise c.WinError(c.get_last_error())
        icon = win.icon_file(None, str(HERE / "navlun-ai.ico"), 1, 32, 32, 0x10)
        self.tray = win.TrayIcon(
            c.sizeof(win.TrayIcon),
            self.owner,
            1,
            7,
            win.TRAY,
            icon,
            "Navlun AI · Görünüm",
        )
        win.notify(0, win.ref(self.tray))
        self.taskbar = win.register("TaskbarCreated")
        self.target = self.last = None
        self.status = None
        self.label_due = 0
        self.paused = False
        self.next_check = 0
        self.interval = 0
        if follow:
            self.refresh()
        else:
            self.activate()

    def activate(self):
        self.paused = False
        self.next_check = 0
        if not anchor(win.official_windows()):
            win.shell_open(
                None,
                "open",
                str(Path(os.environ["WINDIR"]) / "explorer.exe"),
                "shell:AppsFolder\\" + win.PACKAGE + "!Skydive",
                None,
                0,
            )
        self.refresh()

    def refresh(self):
        now = time.monotonic()
        if now >= self.next_check:
            self.target = win.official_windows()
            self.next_check = now + (2 if all(self.target) else 0.35)
        box = anchor(self.target)
        if self.last and (not box or (box[-1] and not self.last[-1])):
            # A task window is created on the first switch to voice mode.
            self.target = win.official_windows()
            box = anchor(self.target)
        ms = 500 if self.paused else (80 if box else 200)
        if self.interval != ms:
            win.set_timer(self.owner, 1, ms, None)
            self.interval = ms
        if not box or self.paused:
            if self.last:
                win.show(self.view, 0)
                self.last = None
            self.status = None
            return
        status = self.status
        if box != self.last or now >= self.label_due:
            status = (
                status_for(self.target, box) if self.detect_status and box[-1] else None
            )
            self.label_due = now + 0.15
        changed = status != self.status
        if box == self.last and not changed:
            return
        self.status = status
        x, y, width, height, scale, right, compact = box
        if compact:
            img = compact_logo(scale, status)
            gap = round(5 * scale)
            self.ox = -(width + gap) if right else img.width + gap
            self.oy = (img.height - height) // 2
            if changed or not self.last or not self.last[-1] or self.last[4] != scale:
                win.draw_layer(self.view, img, x - self.ox, y - self.oy)
        elif self.last is None or self.last[2:] != box[2:]:
            img, self.ox, self.oy = compose(width, height, scale, right)
            win.draw_layer(self.view, img, x - self.ox, y - self.oy)
        win.position(self.view, -1, x - self.ox, y - self.oy, 0, 0, 0x51)
        self.last = box

    def menu(self):
        choice = win.new_menu()
        try:
            win.add_menu(choice, 0, 1, "Skydive’ı aç")
            win.add_menu(
                choice, 0, 2, "Görünümü göster" if self.paused else "Görünümü gizle"
            )
            win.add_menu(
                choice, 8 if self.detect_status else 0, 4, "Türkçe durum algılama"
            )
            win.add_menu(choice, 0x800, 0, None)
            win.add_menu(choice, 0, 3, "Yalnızca katmanı kapat")
            pos = w.POINT()
            win.cursor_pos(win.ref(pos))
            win.set_focus(self.owner)
            item = win.menu_at(choice, 0x182, pos.x, pos.y, 0, self.owner, None)
            win.post(self.owner, 0, 0, 0)
        finally:
            win.del_menu(choice)
        if item == 1:
            self.activate()
        if item == 2:
            self.paused = not self.paused
            self.refresh()
        if item == 4:
            self.detect_status = not self.detect_status
            self.label_due = 0
            self.refresh()
        return item != 3

    def run(self):
        msg = w.MSG()
        try:
            while win.message(win.ref(msg), None, 0, 0) > 0:
                if msg.hWnd == self.owner:
                    if msg.message == 0x113:
                        self.refresh()
                        continue
                    if msg.message == win.TRAY:
                        if msg.lParam == 0x205 and not self.menu():
                            break
                        if msg.lParam == 0x203:
                            self.activate()
                        continue
                    if msg.message == win.REOPEN:
                        if msg.wParam:
                            self.detect_status = False
                            self.label_due = 0
                        if msg.lParam:
                            self.refresh()
                        else:
                            self.activate()
                        continue
                    if msg.message == self.taskbar:
                        win.notify(0, win.ref(self.tray))
                        continue
                    if msg.message == 0x10:
                        break
                win.dispatch(win.ref(msg))
        finally:
            win.notify(2, win.ref(self.tray))
            win.destroy(self.view)
            win.destroy(self.owner)


def run(follow=False, detect_status=True):
    win.api(win.user, "SetProcessDpiAwarenessContext", win.I, win.H)(-4)
    previous = win.find(None, None, "STATIC", win.TITLE)
    if previous:
        win.post(previous, win.REOPEN, int(not detect_status), int(follow))
    else:
        Layer(follow, detect_status).run()
