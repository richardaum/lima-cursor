#!/bin/sh
# Quality gate: lint + cyclomatic complexity (xenon fails if any block is worse than B, module worse than A avg)
set -e
ruff check .
xenon --max-absolute B --max-modules B --max-average A click-effect generator
