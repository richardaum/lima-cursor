# Graph Report - lima-cursor  (2026-12-07)

## Corpus Check
- 9 files · ~5,690 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 110 nodes · 197 edges · 14 communities (11 shown, 3 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d605b140`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- lima.py
- click-sparks.py
- anim_set
- lima-cursor
- gif_preview.py
- Pt
- CLAUDE.md
- check.sh
- burst
- arrow_sdf
- Tray
- make_tray_icon
- main
- draw_op

## God Nodes (most connected - your core abstractions)
1. `anim_set()` - 11 edges
2. `static_set()` - 9 edges
3. `lima-cursor` - 9 edges
4. `burst()` - 8 edges
5. `main()` - 7 edges
6. `update_button()` - 6 edges
7. `make_tray_icon()` - 6 edges
8. `arrow()` - 6 edges
9. `working()` - 6 edges
10. `Pt()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `burst()` --calls--> `math`  [EXTRACTED]
  click-effect/click-sparks.py →   _Bridges community 8 → community 4_
- `update_button()` --calls--> `burst()`  [EXTRACTED]
  click-effect/click-sparks.py → click-effect/click-sparks.py  _Bridges community 8 → community 1_
- `dist_to_segment()` --calls--> `math`  [EXTRACTED]
  click-effect/click-sparks.py →   _Bridges community 9 → community 4_
- `icon_pixel()` --calls--> `arrow_sample()`  [EXTRACTED]
  click-effect/click-sparks.py → click-effect/click-sparks.py  _Bridges community 9 → community 11_
- `make_tray_icon()` --calls--> `ctypes`  [EXTRACTED]
  click-effect/click-sparks.py →   _Bridges community 11 → community 1_

## Import Cycles
- None detected.

## Communities (14 total, 3 thin omitted)

### Community 0 - "lima.py"
Cohesion: 0.27
Nodes (9): compute_kfit(), cross(), double_arrow(), extent(), head(), ibeam(), rot(), split_arrow() (+1 more)

### Community 1 - "click-sparks.py"
Cohesion: 0.30
Nodes (7): cursor_pos(), down(), drag_threshold(), moved_past_threshold(), poll(), show_tray_menu(), update_button()

### Community 2 - "anim_set"
Cohesion: 0.16
Nodes (16): anim_set(), ar(), arrow(), arrow_hollow(), arrow_pts(), bounce(), busy(), dots() (+8 more)

### Community 3 - "lima-cursor"
Cohesion: 0.20
Nodes (9): Change the pointer size, Click sparks, Get it, Install the cursors, Known limits, lima-cursor, Project layout, Regenerate (+1 more)

### Community 4 - "gif_preview.py"
Cohesion: 0.25
Nodes (4): bowed_edge(), draw_rays(), ease(), rays()

### Community 5 - "Pt"
Cohesion: 0.38
Nodes (7): _circle_op(), _path_op(), _poly(), _poly_edges(), _poly_op(), Pt(), _ring()

### Community 8 - "burst"
Cohesion: 0.25
Nodes (4): burst(), step(), cursor_scale(), ease()

### Community 9 - "arrow_sdf"
Cohesion: 0.29
Nodes (4): arrow_sample(), arrow_sdf(), dist_to_segment(), inside_polygon()

### Community 10 - "Tray"
Cohesion: 0.38
Nodes (3): NOTIFYICONDATA, Tray, WNDCLASS

### Community 11 - "make_tray_icon"
Cohesion: 0.40
Nodes (3): icon_pixel(), ICONINFO, make_tray_icon()

### Community 12 - "main"
Cohesion: 0.60
Nodes (5): chunk(), main(), make_ani(), make_cur(), render()

## Knowledge Gaps
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `burst()` connect `burst` to `click-sparks.py`, `gif_preview.py`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Why does `Tray` connect `Tray` to `click-sparks.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Why does `xform()` connect `anim_set` to `lima.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._