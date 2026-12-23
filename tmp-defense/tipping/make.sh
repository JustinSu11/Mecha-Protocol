# make.sh <package number>: fetches it, builds its place from the newest src on the job's branch
set -e; export PATH="$HOME/.rokit/bin:$PATH"; D=/c/Users/justi/Documents/MechaProtocol-playtest/defense-20261222; W=$(cygpath -m $D); N=$1
cd /d/projects/mp-defense-src; git fetch -q origin tmp/defense-test; git checkout -q --detach FETCH_HEAD; git log --oneline -1
mkdir -p $D/pkg$N; cp tmp-defense/$N/* $D/pkg$N/; ls $D/pkg$N; P=$(basename $D/pkg$N/*.rbxmx)
rm -f $D/code-t.rbxl $D/clean-t.rbxl; rojo build -o "$(cygpath -w $D/code-t.rbxl)" | tail -1
lune run $W/place.luau $W/defense-test.rbxl $W/code-t.rbxl $W/clean-t.rbxl | tail -1; lune run $W/verify.luau $W/code-t.rbxl $W/clean-t.rbxl | grep -E "^scripts|DIFF|MISSING"
lune run $W/mk2.luau $W/clean-t.rbxl $W/pkg$N $W/p$N${2:-}.rbxl $W/loads$N.txt $P
