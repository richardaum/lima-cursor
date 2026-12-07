# Graph Report - lima-cursor  (2026-12-07)

## Corpus Check
- 9 files · ~4,699 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 88 nodes · 159 edges · 8 communities (6 shown, 2 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c6459c2f`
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

## God Nodes (most connected - your core abstractions)
1. `anim_set()` - 11 edges
2. `static_set()` - 9 edges
3. `lima-cursor` - 9 edges
4. `burst()` - 8 edges
5. `main()` - 7 edges
6. `update_button()` - 6 edges
7. `Pt()` - 6 edges
8. `arrow()` - 6 edges
9. `working()` - 6 edges
10. `xform()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `burst()` --calls--> `math`  [EXTRACTED]
  click-effect/click-sparks.py →   _Bridges community 1 → community 4_
- `static_set()` --calls--> `arrow()`  [EXTRACTED]
  generator/lima.py → generator/lima.py  _Bridges community 2 → community 0_

## Import Cycles
- None detected.

## Communities (8 total, 2 thin omitted)

### Community 0 - "lima.py"
Cohesion: 0.19
Nodes (16): chunk(), compute_kfit(), cross(), double_arrow(), draw_op(), extent(), head(), ibeam() (+8 more)

### Community 1 - "click-sparks.py"
Cohesion: 0.18
Nodes (10): burst(), step(), cursor_pos(), cursor_scale(), down(), drag_threshold(), ease(), moved_past_threshold() (+2 more)

### Community 2 - "anim_set"
Cohesion: 0.16
Nodes (16): anim_set(), ar(), arrow(), arrow_hollow(), arrow_pts(), bounce(), busy(), dots() (+8 more)

### Community 3 - "lima-cursor"
Cohesion: 0.20
Nodes (9): Change the pointer size, Click sparks, Get it, Install the cursors, Known limits, lima-cursor, Project layout, Regenerate (+1 more)

### Community 4 - "gif_preview.py"
Cohesion: 0.33
Nodes (3): draw_rays(), ease(), rays()

### Community 5 - "Pt"
Cohesion: 0.38
Nodes (7): _circle_op(), _path_op(), _poly(), _poly_edges(), _poly_op(), Pt(), _ring()

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `burst()` connect `click-sparks.py` to `gif_preview.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Why does `xform()` connect `anim_set` to `lima.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Why does `anim_set()` connect `anim_set` to `lima.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._