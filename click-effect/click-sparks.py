"""Click sparks (Lima).

Runs in the background and shows short spark strokes coming out of the pointer tip
every time you click.
  Left click = lime, right click = orange.
Quit: Ctrl + Alt + Q  (or end pythonw.exe in Task Manager).
Try without clicking:  python click-sparks.py --demo
Installs nothing: plain Python + tkinter (bundled with Python). Windows only.
"""
import ctypes
import math
import time
import winreg
import random
import sys
import tkinter as tk
from ctypes import wintypes

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)   # real pixel coordinates on scaled displays
except Exception:
    pass

VK_LBUTTON, VK_RBUTTON, VK_CONTROL, VK_MENU, VK_Q = 0x01, 0x02, 0x11, 0x12, 0x51
SIZE = 120                      # spark window (px)
TRANS = '#010203'               # colour that becomes transparent
OUTLINE = '#101216'
LIME, ORANGE = '#BEFA24', '#FFA33A'
DURATION_MS = 400               # total duration of the effect
FRAME_MS = 8                    # redraw interval (position comes from the clock)
N_RAYS = 7
LINE_W = 2
SEG = 7                         # stroke length at the start (px)


def cursor_scale():
    """Windows pointer size factor (32 px = 1.0). Read on every click."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Cursors') as k:
            base = int(winreg.QueryValueEx(k, 'CursorBaseSize')[0])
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
root.attributes('-topmost', True)
root.attributes('-transparentcolor', TRANS)
root.configure(bg=TRANS)
canvas = tk.Canvas(root, width=SIZE, height=SIZE, bg=TRANS, highlightthickness=0)
canvas.pack()
root.geometry('1x1+-100+-100')
root.update_idletasks()

# ghost window: clicks pass straight through and it never takes focus
hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()
GWL_EXSTYLE = -20
WS_EX_LAYERED, WS_EX_TRANSPARENT, WS_EX_TOOLWINDOW, WS_EX_NOACTIVATE = 0x80000, 0x20, 0x80, 0x08000000
style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
user32.SetWindowLongW(hwnd, GWL_EXSTYLE,
                      style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)

busy = {'on': False}


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 2                          # smooth start, no sudden jerk


def burst(x, y, color):
    """Impact strokes leaving the pointer tip (x, y), scaled to the pointer size."""
    sc = cursor_scale()
    S = int(SIZE * sc)
    canvas.delete('all')
    canvas.config(width=S, height=S)
    busy['on'] = True
    root.geometry('%dx%d+%d+%d' % (S, S, x - S // 2, y - S // 2))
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
        canvas.delete('all')
        t = (time.perf_counter() - t0) * 1000.0 / DURATION_MS
        if t >= 1.0:
            root.geometry('1x1+-100+-100')
            busy['on'] = False
            return
        for ang, dist in rays:
            head = start + dist * ease(t)
            tail = max(start, head - seg * (1 - t))          # short stroke that shrinks
            if head - tail < 0.8:
                continue
            ca, sa = math.cos(ang), math.sin(ang)
            pts = (c + ca * tail, c + sa * tail, c + ca * head, c + sa * head)
            canvas.create_line(*pts, fill=OUTLINE, width=w + max(2, round(3 * sc)), capstyle='round')
            canvas.create_line(*pts, fill=color, width=w, capstyle='round')
        root.after(FRAME_MS, step)

    step()


state = {'l': None, 'r': None}   # None = released, else {'pos': press position, 'drag': bool}


def drag_threshold():
    """Same movement Windows itself uses to decide that a press became a drag."""
    return (user32.GetSystemMetrics(68) // 2 or 2, user32.GetSystemMetrics(69) // 2 or 2)  # SM_CXDRAG / SM_CYDRAG


def poll():
    if down(VK_CONTROL) and down(VK_MENU) and down(VK_Q):
        root.destroy()
        return
    for key, vk, color in (('l', VK_LBUTTON, LIME), ('r', VK_RBUTTON, ORANGE)):
        now = down(vk)
        st = state[key]
        if now and st is None:
            state[key] = {'pos': cursor_pos(), 'drag': False}
        elif now and not st['drag']:
            x, y = cursor_pos()
            dx, dy = drag_threshold()
            if abs(x - st['pos'][0]) > dx or abs(y - st['pos'][1]) > dy:
                st['drag'] = True                      # moved while held -> drag, no sparks
        elif not now and st is not None:
            state[key] = None
            if not st['drag']:                         # plain click: sparks at the press point
                burst(st['pos'][0], st['pos'][1], color)
    root.after(8, poll)


if '--demo' in sys.argv:
    w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    burst(w // 2, h // 2, LIME)
    root.after(1200, lambda: burst(w // 2 + 150, h // 2, ORANGE))
    root.after(2600, root.destroy)
else:
    poll()
root.mainloop()
