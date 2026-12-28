#!/bin/sh
# Typeset the test page in every weight with both engines, in parallel. Exits
# non-zero on any LaTeX error, missing glyph, missing text font or missing page.
cd "$(dirname "$0")" || exit 1
export OPENTYPEFONTS="$PWD/../fonts//:" TEXINPUTS="$PWD/../tex//:$PWD:"
rm -rf out
mkdir -p out/lualatex out/xelatex
cat > out/one.sh <<'EOS'
"$1" -interaction=nonstopmode -halt-on-error -output-directory="out/$1" "$2" \
  >"out/$1/$(basename "$2" .tex).stdout" 2>&1 || { echo "FAIL $1 $2"; exit 1; }
EOS
bad=0
# one LuaTeX run first, so parallel runs do not race to create its font caches
sh out/one.sh lualatex t-regular.tex || bad=1
for f in t-*.tex; do for e in lualatex xelatex; do echo "$e $f"; done; done |
  grep -v '^lualatex t-regular.tex$' | xargs -P 4 -L 1 sh out/one.sh || bad=1
if grep -hE '^! |Missing character|Source Sans not found' out/*/*.log | sort | uniq -c | grep .; then bad=1; fi
want=$(($(ls t-*.tex | wc -l) * 2))
got=$(ls out/*/*.pdf 2>/dev/null | wc -l | tr -d ' ')
echo "pages: $got of $want"
[ "$got" -eq "$want" ] || bad=1
exit $bad
