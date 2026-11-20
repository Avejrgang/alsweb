#!/bin/bash
# Apply content/pages/<id>-<slug>.html to the local site and switch the page off Elementor.
# Backups of the Elementor data must exist first (see backups/). Usage: tools/apply_pages.sh [id ...]
cd "$(dirname "$0")/.." || exit 1
for f in content/pages/*.html; do
	id=$(basename "$f" | cut -d- -f1)
	if [ $# -gt 0 ] && [[ ! " $* " =~ " $id " ]]; then continue; fi
	# --user=1 (administrator) keeps <script> embeds that the kses filter would strip.
	./bin/wp post update "$id" "$f" --user=1 2>&1 | tail -1
	./bin/wp post meta delete "$id" _elementor_edit_mode >/dev/null 2>&1
	./bin/wp post meta delete "$id" _wp_page_template >/dev/null 2>&1
done
