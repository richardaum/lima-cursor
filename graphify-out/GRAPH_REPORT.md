# Graph Report - lima-cursor  (2026-12-07)

## Corpus Check
- 7 files · ~4,229 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 77 nodes · 139 edges · 7 communities (6 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `21cabc1a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- lima.py
- click-sparks.py
- anim_set
- lima-cursor
- gif_preview.py
- draw_op
- CLAUDE.md

## God Nodes (most connected - your core abstractions)
1. `anim_set()` - 11 edges
2. `static_set()` - 9 edges
3. `lima-cursor` - 9 edges
4. `burst()` - 8 edges
5. `main()` - 7 edges
6. `arrow()` - 6 edges
7. `working()` - 6 edges
8. `poll()` - 5 edges
9. `draw_op()` - 5 edges
10. `compute_kfit()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `burst()` --calls--> `math`  [EXTRACTED]
  click-effect/click-sparks.py →   _Bridges community 1 → community 4_
- `render()` --calls--> `draw_op()`  [EXTRACTED]
  generator/lima.py → generator/lima.py  _Bridges community 5 → community 0_
- `static_set()` --calls--> `arrow()`  [EXTRACTED]
  generator/lima.py → generator/lima.py  _Bridges community 2 → community 0_

## Import Cycles
- None detected.

## Communities (7 total, 1 thin omitted)

### Community 0 - "lima.py"
Cohesion: 0.21
Nodes (15): chunk(), compute_kfit(), cross(), double_arrow(), extent(), head(), hot_arrow(), ibeam() (+7 more)

### Community 1 - "click-sparks.py"
Cohesion: 0.18
Nodes (8): burst(), step(), cursor_pos(), cursor_scale(), down(), drag_threshold(), ease(), poll()

### Community 2 - "anim_set"
Cohesion: 0.19
Nodes (12): anim_set(), arrow(), arrow_hollow(), arrow_pts(), bounce(), busy(), dots(), pencil() (+4 more)

### Community 3 - "lima-cursor"
Cohesion: 0.20
Nodes (9): Change the pointer size, Click sparks, Get it, Install the cursors, Known limits, lima-cursor, Project layout, Regenerate (+1 more)

### Community 4 - "gif_preview.py"
Cohesion: 0.33
Nodes (3): draw_rays(), ease(), rays()

### Community 5 - "draw_op"
Cohesion: 0.50
Nodes (4): draw_op(), passes(), _poly(), Pt()

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `burst()` connect `click-sparks.py` to `gif_preview.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Why does `anim_set()` connect `anim_set` to `lima.py`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._