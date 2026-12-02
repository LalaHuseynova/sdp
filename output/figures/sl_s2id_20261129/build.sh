#!/bin/zsh
# usage: build.sh <figure.tex in src/> <width, e.g. 6.75in> <build-tag>
# Renders into a NEW folder builds/<tag>/ (never deletes anything).
set -e
HERE=${0:A:h}
name=${1:r}; width=$2; tag=$3
out=$HERE/builds/$tag
if [[ -e $out ]]; then echo "exists: $out (use a new tag)"; exit 1; fi
mkdir -p $out
cat > $out/$name.tex <<TEX
\documentclass{article}
\usepackage[T1]{fontenc}
\usepackage{times}
\usepackage{tikz}
\usetikzlibrary{positioning,fit,backgrounds,arrows.meta,calc}
\usepackage[active,tightpage]{preview}
\setlength\PreviewBorder{0pt}
\newcommand{\extstyle}{/Users/zahrashahbazli/Developer/sdp-1/output/figures/sl_s2id_20261129/src/ext_style}
\begin{document}
\begin{preview}
\resizebox{$width}{!}{\input{$HERE/src/$1}}
\end{preview}
\end{document}
TEX
cd $out && tectonic -X compile --keep-logs $name.tex >/dev/null 2>$name.err || { tail -30 $name.err; grep -n "^!" -A5 $name.log | head -40; exit 1; }
pdftoppm -r 300 -png -singlefile $name.pdf $name
pdfinfo $name.pdf | grep "Page size"
grep -c "Overfull\|Underfull" $name.log || true
echo $out/$name.png
