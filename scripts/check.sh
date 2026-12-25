#!/bin/bash
# Green gate for blushlab-rest — run before every commit. Exit 0 = green.
#   scripts/check.sh              # sources + tests + build (into a temp copy) + sitemap + geo checks
#   scripts/check.sh --all-langs  # additionally require every language in LANGS for every post
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 0/5 kit"; python3 scripts/kit_lock.py check
echo "== 1/5 sources"; python3 scripts/build_site.py --check ${1:+--require-all}
echo "== 2/5 unit tests"; python3 -m unittest discover -s tests -q
echo "== 3/5 build is up to date"
tmp="$(mktemp -d)"; site="$(mktemp -d)"; trap 'rm -rf "$tmp" "$site"' EXIT
rsync -a --exclude='.git' ./ "$tmp/"
python3 scripts/build_site.py --root "$tmp" >/dev/null
if ! diff -r -q --exclude='.git' --exclude='__pycache__' --exclude='scripts' --exclude='tests' --exclude='vendor' --exclude='docs' --exclude='ops' --exclude='.github' \
   --exclude='content' --exclude='assets' --exclude='*.md' --exclude='*.txt' --exclude='CNAME' --exclude='.nojekyll' . "$tmp" >/dev/null 2>&1; then
  echo "generated files are stale — run: python3 scripts/build_site.py"; exit 1
fi
for f in llms.txt robots.txt; do cmp -s "$f" "$tmp/$f" || { echo "$f is stale — run: python3 scripts/build_site.py"; exit 1; }; done
echo "== 4/5 sitemap"; python3 scripts/check_sitemap.py
echo "== 5/5 geo checks"
# Run the kit's geocheck (GEO/SEO rules) over exactly what we publish: the same "repo root minus sources"
# assembly the deploy workflow uploads, so build-time sources (content/, scripts/, assets/og-source.html, *.md)
# are not judged as pages. Reuse $site from step 3 (one temp dir, cleaned by the EXIT trap).
rsync -a --exclude='.git' --exclude='.github' --exclude='.gitignore' --exclude='content' --exclude='scripts' \
  --exclude='tests' --exclude='docs' --exclude='ops' --exclude='vendor' --exclude='*.md' --exclude='/assets/og-source.html' \
  ./ "$site/"
PYTHONPATH="$PWD/vendor${PYTHONPATH:+:$PYTHONPATH}" python3 -m ipe_web_kit.geocheck "$site" --host blushlab.ipe.rest
echo "GREEN"
