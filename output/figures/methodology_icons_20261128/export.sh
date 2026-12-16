#!/bin/sh
# Export the editable draw.io diagram to PDF, SVG and PNG (diagram XML embedded, so each file reopens in draw.io).
cd "$(dirname "$0")"
D=/Applications/draw.io.app/Contents/MacOS/draw.io
python3 make_drawio.py
$D -x -f pdf --crop -e -b 6 -o methodology-icons.drawio.pdf methodology-icons.drawio
$D -x -f svg -e -b 6 -o methodology-icons.drawio.svg methodology-icons.drawio
$D -x -f png -e -b 6 -s 3 -o methodology-icons.drawio.png methodology-icons.drawio
# clean vector PDF for the paper (no embedded diagram data)
$D -x -f pdf --crop -b 6 -o figure_method_s.pdf methodology-icons.drawio
