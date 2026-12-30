"""Windows API bindings. All handles are local to this process or query-only."""

import ctypes as c
from ctypes import wintypes as w
from pathlib import Path

from PIL import Image

from .status import identify_status

PACKAGE = "OpenAI.Codex_2p2nqsd0c76g0"
TITLE = "Navlun AI Overlay"
TRAY, REOPEN = 0x8022, 0x8023
user, kernel, gdi, shell, dwm = (
    c.WinDLL(lib, use_last_error=True)
    for lib in ("user32", "kernel32", "gdi32", "shell32", "dwmapi")
)
H, P, I, U, S = w.HANDLE, c.c_void_p, c.c_int, w.UINT, w.LPCWSTR
ref = c.byref


def api(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn


find = api(user, "FindWindowExW", H, H, H, S, S)
open_proc = api(kernel, "OpenProcess", H, U, I, U)
close_proc = api(kernel, "CloseHandle", I, H)
family = api(kernel, "GetPackageFamilyName", I, H, P, P)
image_name = api(kernel, "QueryFullProcessImageNameW", I, H, U, P, P)
thread_pid = api(user, "GetWindowThreadProcessId", U, H, P)
get_rect = api(user, "GetWindowRect", I, H, P)
get_region = api(user, "GetWindowRgn", I, H, H)
get_dpi = api(user, "GetDpiForWindow", U, H)
is_visible = api(user, "IsWindowVisible", I, H)
is_iconic = api(user, "IsIconic", I, H)
cloaked = api(dwm, "DwmGetWindowAttribute", I, H, U, P, U)
monitor = api(user, "MonitorFromWindow", H, H, U)
monitor_info = api(user, "GetMonitorInfoW", I, H, P)
region = api(gdi, "CreateRectRgn", H, I, I, I, I)
region_box = api(gdi, "GetRgnBox", I, H, P)
inside = api(gdi, "PtInRegion", I, H, I, I)
create_dc = api(gdi, "CreateCompatibleDC", H, H)
del_dc = api(gdi, "DeleteDC", I, H)
delete = api(gdi, "DeleteObject", I, H)
select = api(gdi, "SelectObject", H, H, H)
display_dc = api(user, "GetDC", H, H)
release_dc = api(user, "ReleaseDC", I, H, H)
copy_label = api(gdi, "BitBlt", I, H, I, I, I, I, H, I, I, U)
flush = api(gdi, "GdiFlush", I)
dib = api(gdi, "CreateDIBSection", H, H, P, U, P, H, U)
paint = api(user, "UpdateLayeredWindow", I, H, H, P, P, H, P, U, P, U)
position = api(user, "SetWindowPos", I, H, H, I, I, I, I, U)
show = api(user, "ShowWindow", I, H, I)
window = api(user, "CreateWindowExW", H, U, S, S, U, I, I, I, I, H, H, H, P)
destroy = api(user, "DestroyWindow", I, H)
notify = api(shell, "Shell_NotifyIconW", I, U, P)
post = api(user, "PostMessageW", I, H, U, w.WPARAM, w.LPARAM)
message = api(user, "GetMessageW", I, P, H, U, U)
dispatch = api(user, "DispatchMessageW", w.LPARAM, P)
set_timer = api(user, "SetTimer", c.c_size_t, H, c.c_size_t, U, H)
set_focus = api(user, "SetForegroundWindow", I, H)
icon_file = api(user, "LoadImageW", H, H, S, U, I, I, U)
new_menu = api(user, "CreatePopupMenu", H)
add_menu = api(user, "AppendMenuW", I, H, U, c.c_size_t, S)
menu_at = api(user, "TrackPopupMenu", I, H, U, I, I, I, H, P)
del_menu = api(user, "DestroyMenu", I, H)
shell_open = api(shell, "ShellExecuteW", H, H, S, S, S, S, I)
cursor_pos = api(user, "GetCursorPos", I, P)
register = api(user, "RegisterWindowMessageW", U, S)


class Monitor(c.Structure):
    _fields_ = [("size", U), ("screen", w.RECT), ("work", w.RECT), ("flags", U)]


class TrayIcon(c.Structure):
    # NOTIFYICONDATAW, V2
    _fields_ = [
        ("size", U),
        ("owner", H),
        ("id", U),
        ("flags", U),
        ("msg", U),
        ("icon", H),
        ("tip", c.c_wchar * 128),
        ("state", U),
        ("mask", U),
        ("info", c.c_wchar * 256),
        ("timeout", U),
        ("title", c.c_wchar * 64),
        ("kind", U),
    ]


class BitmapInfo(c.Structure):
    _fields_ = [
        ("size", U),
        ("width", I),
        ("height", I),
        ("planes", w.WORD),
        ("bpp", w.WORD),
        ("compression", U),
        ("bytes", U),
        ("x", I),
        ("y", I),
        ("used", U),
        ("important", U),
    ]


def official_window(title):
    # Standard Windows identity query. Never attach to an unpackaged copy.
    h = fallback = None
    for _ in range(40):
        h = find(None, h, "WinUIDesktopWin32WindowClass", title)
        if not h:
            break
        pid = U()
        thread_pid(h, ref(pid))
        proc = open_proc(0x1000, False, pid.value)
        if not proc:
            continue
        try:
            text = c.create_unicode_buffer(2048)
            n = U(len(text))
            if family(proc, ref(n), text) or text.value != PACKAGE:
                continue
            n.value = len(text)
            if (
                not image_name(proc, 0, text, ref(n))
                or Path(text.value).name.lower() != "skydive.exe"
            ):
                continue
            if is_visible(h):
                return h
            fallback = h
        finally:
            close_proc(proc)
    return fallback


def official_windows():
    return official_window("Skydive"), official_window("Skydive task")


def box_for(h, task=False):
    if not h or not is_visible(h) or is_iconic(h):
        return None
    hidden = I()
    if not cloaked(h, 14, ref(hidden), 4) and hidden.value:
        return None
    bounds, r = w.RECT(), w.RECT()
    if not get_rect(h, ref(bounds)):
        return None
    scale = get_dpi(h) / 96
    shape = region(0, 0, 0, 0)
    if not shape:
        return None
    try:
        if get_region(h, shape) <= 1 or region_box(shape, ref(r)) <= 1:
            return None
        # Only the full composer has a close button protruding at the top-right.
        if not task and r.right - r.left >= 150 * scale:
            cx = (r.left + r.right) // 2
            limit = round(18 * scale)
            for dy in range(limit + 1):
                if inside(shape, cx, r.top + dy):
                    r.top += dy
                    break
            cy = (r.top + r.bottom) // 2
            for dx in range(limit + 1):
                if inside(shape, r.right - 1 - dx, cy):
                    r.right -= dx
                    break
    finally:
        delete(shape)
    width, height = r.right - r.left, r.bottom - r.top
    if not (0.75 <= scale <= 8 and width < bounds.right - bounds.left):
        return None
    full = (
        not task
        and 150 * scale <= width <= 1050 * scale
        and 30 * scale <= height <= 460 * scale
    )
    # The 56-DIP voice orb and the "Listening" pill are separate WinUI regions.
    compact = (
        task
        and 22 * scale <= width <= 1050 * scale
        and 18 * scale <= height <= 96 * scale
    ) or (
        not task
        and 28 * scale <= width < 150 * scale
        and 24 * scale <= height <= 105 * scale
    )
    if not (full or compact):
        return None
    x, y = bounds.left + r.left, bounds.top + r.top
    info = Monitor(c.sizeof(Monitor))
    if not monitor_info(monitor(h, 2), ref(info)):
        return None
    # Keep the caption on screen when the user moves the original box to an edge.
    room = (192 if task else 104 if compact else 120) * scale
    right = x - info.screen.left < room
    if right and info.screen.right - (x + width) < room:
        return None
    return (x, y, width, height, scale, right, compact)


def read_status(x, y, width, height):
    """Read a bounded patch of the composed desktop inside a verified task pill."""
    if not 1 <= width <= 544 or not 1 <= height <= 128:
        return None
    screen = display_dc(None)
    if not screen:
        return None
    dc = create_dc(screen)
    bitmap = old = None
    try:
        if not dc:
            return None
        info = BitmapInfo(40, width, -height, 1, 32)
        pixels = P()
        bitmap = dib(dc, ref(info), 0, ref(pixels), None, 0)
        if not bitmap or not pixels:
            return None
        old = select(dc, bitmap)
        if not old or not copy_label(dc, 0, 0, width, height, screen, x, y, 0x00CC0020):
            return None
        flush()
        data = c.string_at(pixels, width * height * 4)
        return identify_status(
            Image.frombytes("RGB", (width, height), data, "raw", "BGRX")
        )
    finally:
        if old:
            select(dc, old)
        if bitmap:
            delete(bitmap)
        if dc:
            del_dc(dc)
        release_dc(None, screen)


def draw_layer(hwnd, img, x, y):
    width, height = img.size
    info = BitmapInfo(40, width, -height, 1, 32)
    ptr = P()
    dc = create_dc(None)
    handle = dib(dc, ref(info), 0, ref(ptr), None, 0)
    if not handle:
        del_dc(dc)
        raise c.WinError(c.get_last_error())
    old = select(dc, handle)
    try:
        red, green, blue, alpha = img.convert("RGBa").split()
        pixels = Image.merge("RGBA", (blue, green, red, alpha)).tobytes()
        c.memmove(ptr, pixels, len(pixels))
        blend = (c.c_ubyte * 4)(0, 0, 255, 1)
        if not paint(
            hwnd,
            None,
            ref(w.POINT(x, y)),
            ref(w.SIZE(width, height)),
            dc,
            ref(w.POINT(0, 0)),
            0,
            ref(blend),
            2,
        ):
            raise c.WinError(c.get_last_error())
    finally:
        select(dc, old)
        delete(handle)
        del_dc(dc)
