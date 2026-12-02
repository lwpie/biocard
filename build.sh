#!/usr/bin/env bash
# Builds the card into out/: a print-ready PDF and PNG with 3 mm bleed
# (69 x 94 mm) and the trimmed 63 x 88 mm card as a PNG, all at 600 dpi.
#   ./build.sh
# Needs xelatex (TikZ, fontspec) and poppler-utils. The type is Martian Mono,
# loaded from fonts/: three static cuts (SemiCondensed ExtraBold, Bold and
# Medium) of the variable font MartianMono[wdth,wght].ttf (its own version
# string is 1.000; upstream it is the file in fonts/variable/ at tag v1.1.0 of
# github.com/evilmartians/mono), made with fontTools varLib.instancer at
# wdth=87.5 and wght=800, 700, 500 (only the name records were rewritten);
# licence in fonts/OFL-MartianMono.txt.
# The photo layer eyes.jpg is made beforehand by make-eyes.py and kept here.
# A rebuild gives the same PNGs bit for bit; the PDF differs each time in its
# date, in the tags of its font subsets and in its file ID.
set -euo pipefail
cd "$(dirname "$0")"

name=lwpie-gaze
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
# Two passes: TikZ needs the second one to anchor the picture to the page.
for pass in 1 2; do
  xelatex -interaction=nonstopmode -halt-on-error -output-directory="$tmp" \
    -jobname=card gaze.tex >"$tmp/xelatex.log" \
    || { tail -n 40 "$tmp/xelatex.log"; exit 1; }
done
mkdir -p out
cp "$tmp/card.pdf" "out/$name-print.pdf"
# 69 x 94 mm with bleed, then the trimmed card (3 mm = 71 px at 600 dpi)
pdftoppm -r 600 -png -singlefile "out/$name-print.pdf" "out/$name-print"
pdftoppm -r 600 -x 71 -y 71 -W 1488 -H 2079 -png -singlefile "out/$name-print.pdf" "out/$name"
echo "built out/$name"
