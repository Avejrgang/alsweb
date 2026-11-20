#!/bin/bash
# Apply content/posts/<id>.html to the local site, switch posts off Elementor and
# set a featured image (first image in the post) where none exists.
cd "$(dirname "$0")/.." || exit 1
for f in content/posts/*.html; do
	id=$(basename "$f" .html)
	./bin/wp post update "$id" "$f" --user=1 >/dev/null 2>&1 || echo "failed: $id"
	./bin/wp post meta delete "$id" _elementor_edit_mode >/dev/null 2>&1
	./bin/wp post meta delete "$id" _wp_page_template >/dev/null 2>&1
done
while IFS=$'\t' read -r id img; do
	[ -z "$id" ] && continue
	if [ -z "$(./bin/wp post meta get "$id" _thumbnail_id 2>/dev/null)" ]; then
		./bin/wp post meta update "$id" _thumbnail_id "$img" >/dev/null 2>&1 && echo "featured image set: $id -> $img"
	fi
done < content/posts/featured.tsv
