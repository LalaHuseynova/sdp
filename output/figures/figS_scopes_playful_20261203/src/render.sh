#!/bin/zsh
# usage: render.sh <build-tag>   -> builds/<tag>/figS_scopes.{svg,html,pdf,png}
# Never deletes anything; refuses to reuse a tag.
set -e
HERE=${0:A:h}
out=$(python3 $HERE/make_fig.py $1)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cd $out
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=$out/figS_scopes.pdf file://$out/figS_scopes.html 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1600,300 --screenshot=$out/figS_scopes.png file://$out/figS_scopes.html 2>/dev/null
pdfinfo figS_scopes.pdf | grep -E "Pages|Page size"
pdffonts figS_scopes.pdf | tail -n +3
echo $out
