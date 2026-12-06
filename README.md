# lima-cursor

Lima is a lime-green cursor set for Windows: rounded pointers with a dark outline, animated busy and
hover states, a click-spark effect, and a script that re-applies the scheme after Windows resets it.
Everything is generated from code (`generator/lima.py`).

![Lima cursors preview](previews/preview-light.gif)

Cursors marked `(anim)` are animated. The bottom row simulates the click-spark effect (left and right click).

## What's included
- **18 cursors** in `dist/`: 10 static (`.cur`) and 8 animated (`.ani`), covering all 17 Windows pointer roles. The horizontal-resize role uses `split-horizontal`; the plain double arrow is kept as an extra file (`horizontal.cur`).
- **Click sparks** (`click-effect/click-sparks.py`): short strokes leave the pointer tip on every click. Lime for left click, orange for right click.
- **`apply-lima.ps1`**: re-applies the scheme and can change the pointer size without losing it.
- **Generator** (`generator/`): redraws every cursor and the preview GIF from `params.json`.

## Get it
    git clone git@github.com:richardaum/lima-cursor.git
    cd lima-cursor

## Install the cursors
1. Right-click `dist/install.inf` → **Install** (asks for administrator rights).
   This copies the files to `C:\Windows\Cursors\Lima` and registers the **Lima** scheme.
2. Activate it: Mouse settings → **Pointers** tab → scheme **Lima** → Apply.
   Or run `powershell -ExecutionPolicy Bypass -File dist\apply-lima.ps1`.

## Change the pointer size
Moving the pointer-size slider in Windows Accessibility **resets the pointers to the default set**.
Use the script instead; it changes the size and re-applies Lima:

    powershell -ExecutionPolicy Bypass -File dist\apply-lima.ps1 -Size 96

32 is the default; try 64, 96 or 128. Without `-Size` it only re-applies the scheme at the current size.

## Click sparks
    python click-effect\click-sparks.py          # use pythonw.exe to avoid a console window
    python click-effect\click-sparks.py --demo   # try it without clicking

- Quit with `Ctrl + Alt + Q`.
- Follows the Windows pointer size (reads `CursorBaseSize` on every click).
- Adjust the constants at the top of the file: `DURATION_MS` (400), `N_RAYS`, `SEG` (stroke length), `LINE_W`.
- Plain Python + tkinter, nothing to install. Probably not visible over exclusive-fullscreen games.
- To start with Windows, put a shortcut to `pythonw.exe "<path>\click-sparks.py"` in `shell:startup`.

## Regenerate
    cd generator
    python lima.py             # writes the cursors to ..\dist
    python gif_preview.py 24   # rebuilds the preview GIF in ..\previews

Shapes and animations live in `lima.py`; measurements live in `params.json`. Requires Python 3 and Pillow.

## Project layout
| Path | Contents |
|---|---|
| `dist/` | Ready-made cursors, `install.inf`, `apply-lima.ps1` |
| `click-effect/` | `click-sparks.py` |
| `generator/` | `lima.py`, `params.json`, `gif_preview.py` |
| `previews/` | Preview images (PNG, GIF) |

## Known limits
- Electron/Chromium apps (for example Orca) draw their own cursor for splitters (`col-resize`) and ignore the scheme. `split-horizontal` works on native window edges.
- Windows cannot animate a cursor on click, so the click effect is a separate program.
- `split-horizontal.cur` (arrow, bar, bar, arrow) takes the horizontal-resize role. The plain double arrow stays in `horizontal.cur`.
