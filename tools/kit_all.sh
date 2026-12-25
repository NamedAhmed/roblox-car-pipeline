#!/bin/sh
# sh tools/kit_all.sh car car ...   lightens, skins and exports cars made with car_kit.py, one after another. Progress in art/_out.log
cd "$(dirname "$0")/.."; : > art/_out.log
for c in "$@"; do rm -f art/$c/base.glb art/$c/base.json; { FLAT=1 sh tools/bl.sh tools/kit_out.py -- $c; sh tools/bl.sh tools/kit_skin.py -- $c; } 2>&1 | grep -a --line-buffered -E '^>|Error|Traceback|line ' | grep -a -v --line-buffered WARNING >> art/_out.log; done; echo ALLDONE >> art/_out.log
