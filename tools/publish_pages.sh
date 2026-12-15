#!/bin/zsh
# Publish the local site to GitHub: push main and rebuild the GitHub Pages preview.
#
#   tools/publish_pages.sh
#
# 1. Refuses to run with uncommitted changes (commit first).
# 2. Exports the running LocalWP site to _site/ (tools/export_static.mjs).
# 3. Commits _site/ as a new commit on gh-pages (history kept, no checkout needed).
# 4. Pushes main and gh-pages to origin. Pages is live 1–3 minutes later.
set -euo pipefail
cd "${0:A:h}/.."

if [[ -n "$(git status --porcelain)" ]]; then
	echo "Uncommitted changes – commit them first." >&2
	exit 1
fi
if ! curl -s -m 10 -o /dev/null http://alsbylocal.local/; then
	echo "LocalWP site is not running – start it in Local first." >&2
	exit 1
fi

node tools/export_static.mjs

index="$PWD/.git/pages-index"
rm -f "$index"
GIT_INDEX_FILE="$index" git --work-tree=_site add -A .
tree=$(GIT_INDEX_FILE="$index" git write-tree)
rm -f "$index"

parent=$(git rev-parse -q --verify gh-pages || true)
if [[ -n "$parent" && "$(git rev-parse "$parent^{tree}")" == "$tree" ]]; then
	echo "Preview unchanged."
else
	msg="GitHub Pages preview from $(git rev-parse --short main)"
	parents=(); [[ -n "$parent" ]] && parents=(-p "$parent")
	commit=$(git commit-tree "$tree" "${parents[@]}" -m "$msg")
	git branch -f gh-pages "$commit"
	echo "gh-pages -> $(git rev-parse --short gh-pages)"
fi

GIT_TERMINAL_PROMPT=0 git push origin main gh-pages
echo "Done: https://avejrgang.github.io/alsweb/"
