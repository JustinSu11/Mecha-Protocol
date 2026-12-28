#!/bin/bash
# Builds and tries CodeSwap.rbxm for an update of the shared place, in the cloud: bash pack.sh <repo> <old commit> <new commit>
set -euo pipefail
repo=$1 old=$2 new=$3
here=$(cd "$(dirname "$0")/../../.." && pwd)
work=$(mktemp -d)
for c in "$old" "$new"; do
	mkdir "$work/$c"
	git -C "$repo" archive "$c" | tar -x -C "$work/$c"
	(cd "$work/$c" && rojo build default.project.json -o "$work/$c.rbxl" >/dev/null) &
done
wait
cd "$here"
lune run tmp/everything-round/code/make.luau "$work/$old.rbxl" "$work/$new.rbxl" "$new" tmp/everything-round/code/CodeSwap.rbxm
lune run tmp/everything-round/code/try.luau tmp/everything-round/code/CodeSwap.rbxm "$work/$old.rbxl" "$work/try.rbxl"
git -C "$repo" diff --stat "$old" "$new" -- src default.project.json | cat
rm -rf "$work"
