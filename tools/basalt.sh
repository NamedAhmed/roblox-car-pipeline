#!/bin/sh
# builds Basalt and makes art/basalt/sheet.png
cd "$(dirname "$0")/.." && sh tools/bl.sh tools/basalt_model.py -- "$(cygpath -m "$PWD")/art/basalt" 2>&1 | grep -E '^>|Error|Traceback|File ' 
cd art/basalt && ffmpeg -v error -y -i front34.png -i rear34.png -i side.png -i front.png -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack" sheet.png
