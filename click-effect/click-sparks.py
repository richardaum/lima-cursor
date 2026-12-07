"""Click sparks (Lima).

Runs in the background and shows short spark strokes coming out of the pointer tip
every time you click.
  Left click = lime, right click = orange.
A tray icon (bottom-right, near the clock) shows it is running; right-click it to quit.
Quit: Ctrl + Alt + Q, or the tray menu  (or end pythonw.exe in Task Manager).
Try without clicking:  python click-sparks.py --demo
Installs nothing: plain Python + tkinter (bundled with Python). Windows only.
"""

import ctypes
import math
import random
import sys
import time
import tkinter as tk
import winreg
from ctypes import wintypes

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # real pixel coordinates on scaled displays
except Exception:
    pass

VK_LBUTTON, VK_RBUTTON, VK_CONTROL, VK_MENU, VK_Q = 0x01, 0x02, 0x11, 0x12, 0x51
SIZE = 120  # spark window (px)
TRANS = "#010203"  # colour that becomes transparent
OUTLINE = "#101216"
LIME, ORANGE = "#BEFA24", "#FFA33A"
DURATION_MS = 400  # total duration of the effect
FRAME_MS = 8  # redraw interval (position comes from the clock)
N_RAYS = 7
LINE_W = 2
SEG = 7  # stroke length at the start (px)


def cursor_scale():
    """Windows pointer size factor (32 px = 1.0). Read on every click."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors") as k:
            base = int(winreg.QueryValueEx(k, "CursorBaseSize")[0])
    except Exception:
        base = 32
    return max(0.5, base / 32.0)


def cursor_pos():
    pt = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", TRANS)
root.configure(bg=TRANS)
canvas = tk.Canvas(root, width=SIZE, height=SIZE, bg=TRANS, highlightthickness=0)
canvas.pack()
root.geometry("1x1+-100+-100")
root.update_idletasks()

# ghost window: clicks pass straight through and it never takes focus
hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()
GWL_EXSTYLE = -20
WS_EX_LAYERED, WS_EX_TRANSPARENT, WS_EX_TOOLWINDOW, WS_EX_NOACTIVATE = 0x80000, 0x20, 0x80, 0x08000000
style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
user32.SetWindowLongW(
    hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
)

busy = {"on": False}


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 2  # smooth start, no sudden jerk


def burst(x, y, color):
    """Impact strokes leaving the pointer tip (x, y), scaled to the pointer size."""
    sc = cursor_scale()
    S = int(SIZE * sc)
    canvas.delete("all")
    canvas.config(width=S, height=S)
    busy["on"] = True
    root.geometry(f"{S}x{S}+{x - S // 2}+{y - S // 2}")
    root.deiconify()
    # the arrow body lies down/right of the tip, so the strokes fan out the other way
    rays = []
    a0, a1 = math.radians(115), math.radians(365)
    for i in range(N_RAYS):
        ang = a0 + (a1 - a0) * i / (N_RAYS - 1) + random.uniform(-0.07, 0.07)
        rays.append((ang, random.uniform(11, 17) * sc))
    c = S // 2
    start, seg = 5 * sc, SEG * sc
    w = max(1, round(LINE_W * sc))
    t0 = time.perf_counter()

    def step():
        canvas.delete("all")
        t = (time.perf_counter() - t0) * 1000.0 / DURATION_MS
        if t >= 1.0:
            root.geometry("1x1+-100+-100")
            busy["on"] = False
            return
        for ang, dist in rays:
            head = start + dist * ease(t)
            tail = max(start, head - seg * (1 - t))  # short stroke that shrinks
            if head - tail < 0.8:
                continue
            ca, sa = math.cos(ang), math.sin(ang)
            pts = (c + ca * tail, c + sa * tail, c + ca * head, c + sa * head)
            canvas.create_line(*pts, fill=OUTLINE, width=w + max(2, round(3 * sc)), capstyle="round")
            canvas.create_line(*pts, fill=color, width=w, capstyle="round")
        root.after(FRAME_MS, step)

    step()


state = {"l": None, "r": None}  # None = released, else {'pos': press position, 'drag': bool}


def drag_threshold():
    """Same movement Windows itself uses to decide that a press became a drag."""
    return (user32.GetSystemMetrics(68) // 2 or 2, user32.GetSystemMetrics(69) // 2 or 2)  # SM_CXDRAG / SM_CYDRAG


def moved_past_threshold(st):
    x, y = cursor_pos()
    dx, dy = drag_threshold()
    return abs(x - st["pos"][0]) > dx or abs(y - st["pos"][1]) > dy


def update_button(key, vk, color):
    now = down(vk)
    st = state[key]
    if now and st is None:
        state[key] = {"pos": cursor_pos(), "drag": False}
    elif now and not st["drag"]:
        if moved_past_threshold(st):
            st["drag"] = True  # moved while held -> drag, no sparks
    elif not now and st is not None:
        state[key] = None
        if not st["drag"]:  # plain click: sparks at the press point
            burst(st["pos"][0], st["pos"][1], color)


def poll():
    if down(VK_CONTROL) and down(VK_MENU) and down(VK_Q):
        root.destroy()
        return
    for key, vk, color in (("l", VK_LBUTTON, LIME), ("r", VK_RBUTTON, ORANGE)):
        update_button(key, vk, color)
    root.after(8, poll)


# ---- system tray icon (notification area) -------------------------------------------------
shell32, gdi32, kernel32 = ctypes.windll.shell32, ctypes.windll.gdi32, ctypes.windll.kernel32
WM_COMMAND, WM_RBUTTONUP, WM_TRAY = 0x0111, 0x0205, 0x0400 + 1
NIM_ADD, NIM_DELETE = 0, 2
NIF_MESSAGE, NIF_ICON, NIF_TIP = 1, 2, 4
ID_QUIT = 1
TIP = "Lima click sparks (running)"
LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)


class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256),
        ("uTimeout", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD),
    ]


class WNDCLASS(ctypes.Structure):
    _fields_ = [
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
    ]


class ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL),
        ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD),
        ("hbmMask", wintypes.HBITMAP),
        ("hbmColor", wintypes.HBITMAP),
    ]


user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = LRESULT
user32.CreateWindowExW.restype = wintypes.HWND
user32.CreateWindowExW.argtypes = (
    [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
    + [ctypes.c_int] * 4
    + [wintypes.HWND, wintypes.HANDLE, wintypes.HINSTANCE, wintypes.LPVOID]
)
user32.CreatePopupMenu.restype = wintypes.HANDLE
user32.AppendMenuW.argtypes = [wintypes.HANDLE, wintypes.UINT, ctypes.c_size_t, wintypes.LPCWSTR]
user32.TrackPopupMenu.argtypes = [
    wintypes.HANDLE,
    wintypes.UINT,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.HWND,
    wintypes.LPVOID,
]
user32.DestroyMenu.argtypes = [wintypes.HANDLE]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.CreateIconIndirect.restype = wintypes.HICON
gdi32.CreateBitmap.restype = wintypes.HBITMAP
kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE


# Same pointer as the Lima cursor set (generator/params.json, tile units): triangle A-B-C whose
# B-C edge bows inward.
A_, B_, C_ = (0.3193, 0.2871), (0.6807, 0.4788), (0.4309, 0.7129)
BOW_BC, ARROW_ROUND, ARROW_RIM = 0.0663, 0.0629, 0.0467


def bowed_edge(p, q, bow, centroid, n=14):
    """Points of the quadratic curve p -> q, bowed toward the centroid by `bow`."""
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    ln = math.hypot(q[0] - p[0], q[1] - p[1])
    nx, ny = (q[1] - p[1]) / ln, -(q[0] - p[0]) / ln
    if (mx + nx - centroid[0]) ** 2 + (my + ny - centroid[1]) ** 2 > (mx - centroid[0]) ** 2 + (my - centroid[1]) ** 2:
        nx, ny = -nx, -ny
    cx, cy = mx + nx * bow, my + ny * bow
    ts = [k / n for k in range(n)]
    return [
        (
            (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * cx + t * t * q[0],
            (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * cy + t * t * q[1],
        )
        for t in ts
    ]


_CENTROID = tuple(sum(v) / 3 for v in zip(A_, B_, C_))
ARROW = [A_, B_] + bowed_edge(B_, C_, BOW_BC, _CENTROID)[1:] + [C_]


def dist_to_segment(px, py, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * ex + (py - a[1]) * ey) / (ex * ex + ey * ey)))
    return math.hypot(px - a[0] - t * ex, py - a[1] - t * ey)


def inside_polygon(px, py, pts):
    """Even-odd ray casting (the arrow is concave)."""
    inside = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > py) != (b[1] > py) and px < a[0] + (py - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            inside = not inside
    return inside


def arrow_sdf(px, py):
    """Signed distance to the rounded arrow (negative = inside)."""
    dmin = min(dist_to_segment(px, py, a, b) for a, b in zip(ARROW, ARROW[1:] + ARROW[:1]))
    return (-dmin if inside_polygon(px, py, ARROW) else dmin) - ARROW_ROUND


def arrow_sample(px, py):
    """BGRA of the pointer at one point: lime body, dark rim, transparent outside."""
    d = arrow_sdf(px, py)
    if d <= -ARROW_RIM:
        return (0x24, 0xFA, 0xBE, 255)
    return (0x16, 0x12, 0x10, 255) if d <= 0 else (0, 0, 0, 0)


def icon_pixel(x, y, size, ss, view):
    """One BGRA pixel: average of ss*ss samples (antialiasing); colour only from covered samples."""
    cx, cy, span = view
    subs = [
        arrow_sample(cx + ((x + (i + 0.5) / ss) / size - 0.5) * span, cy + ((y + (j + 0.5) / ss) / size - 0.5) * span)
        for i in range(ss)
        for j in range(ss)
    ]
    hit = [q for q in subs if q[3]]
    if not hit:
        return bytes(4)
    rgb = bytes(sum(q[k] for q in hit) // len(hit) for k in range(3))
    return rgb + bytes((255 * len(hit) // len(subs),))


def make_tray_icon(size=32, ss=3):
    """The Lima pointer as a 32-bit BGRA bitmap, antialiased by supersampling."""
    xs, ys = [p[0] for p in ARROW], [p[1] for p in ARROW]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) + 2 * (ARROW_ROUND + 0.01)
    view = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, span)
    px = b"".join(icon_pixel(x, y, size, ss, view) for y in range(size) for x in range(size))
    color = gdi32.CreateBitmap(size, size, 1, 32, px)
    mask = gdi32.CreateBitmap(size, size, 1, 1, bytes(size * size // 8))
    return user32.CreateIconIndirect(ctypes.byref(ICONINFO(True, 0, 0, mask, color)))


def show_tray_menu(hwnd):
    menu = user32.CreatePopupMenu()
    user32.AppendMenuW(menu, 0, ID_QUIT, "Quit  (Ctrl+Alt+Q)")
    x, y = cursor_pos()
    user32.SetForegroundWindow(hwnd)  # so the menu closes when clicking elsewhere
    user32.TrackPopupMenu(menu, 0, x, y, 0, hwnd, None)
    user32.PostMessageW(hwnd, 0, 0, 0)
    user32.DestroyMenu(menu)


class Tray:
    def __init__(self):
        self.taskbar_created = user32.RegisterWindowMessageW("TaskbarCreated")  # sent when explorer restarts
        self.icon = make_tray_icon()
        self.proc = WNDPROC(self.on_message)  # keep a reference or it gets garbage collected
        cls = WNDCLASS()
        cls.lpfnWndProc, cls.lpszClassName = self.proc, "LimaClickSparksTray"
        cls.hInstance = kernel32.GetModuleHandleW(None)
        user32.RegisterClassW(ctypes.byref(cls))
        self.hwnd = user32.CreateWindowExW(0, cls.lpszClassName, TIP, 0, 0, 0, 0, 0, None, None, cls.hInstance, None)
        self.data = NOTIFYICONDATA()
        self.data.cbSize = ctypes.sizeof(NOTIFYICONDATA)
        self.data.hWnd, self.data.uID, self.data.uCallbackMessage = self.hwnd, 1, WM_TRAY
        self.data.uFlags, self.data.hIcon, self.data.szTip = NIF_MESSAGE | NIF_ICON | NIF_TIP, self.icon, TIP
        self.add()

    def add(self):
        self.added = bool(shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self.data)))
        return self.added

    def remove(self):
        shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self.data))
        user32.DestroyIcon(self.icon)

    def on_message(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAY and lparam == WM_RBUTTONUP:
            show_tray_menu(hwnd)
        elif msg == WM_COMMAND and (wparam & 0xFFFF) == ID_QUIT:
            root.after(0, root.destroy)
        elif msg == self.taskbar_created:
            self.add()
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)


tray = Tray()

if "--demo" in sys.argv:
    w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    burst(w // 2, h // 2, LIME)
    root.after(1200, lambda: burst(w // 2 + 150, h // 2, ORANGE))
    root.after(2600, root.destroy)
else:
    poll()
root.mainloop()
tray.remove()
