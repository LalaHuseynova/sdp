#!/bin/zsh
# usage: render.sh <build-tag>   -> builds/<tag>/fig2_playful.{svg,html,pdf,png}
# Never deletes anything; refuses to reuse a tag.
set -e
HERE=${0:A:h}
out=$(python3 $HERE/make_fig.py $1)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cd $out
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=$out/fig2_playful.pdf file://$out/fig2_playful.html 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1600,457 --screenshot=$out/fig2_playful.png file://$out/fig2_playful.html 2>/dev/null
pdfinfo fig2_playful.pdf | grep -E "Pages|Page size"
pdffonts fig2_playful.pdf | tail -n +3
echo $out
