#!/bin/sh
# sh tools/kit_ship.sh car ...   textures up and bodies into Studio for finished exports, one after another. Progress in art/_ship.log
cd "$(dirname "$0")/.."; : > art/_ship.log
for c in "$@"; do
  until grep -a -q "^> $c [0-9]* tris" art/_out.log || grep -q ALLDONE art/_out.log; do sleep 5; done; sleep 2
  python tools/kit_in.py up $c 2>&1 | tail -1 >> art/_ship.log; python tools/kit_in.py bring $c 2>&1 | tail -3 | cut -c1-400 >> art/_ship.log; echo "SHIPPED $c" >> art/_ship.log
done; echo ALLSHIPPED >> art/_ship.log
