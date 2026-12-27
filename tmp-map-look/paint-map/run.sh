# run.sh <colors> <out> <models...>: three at a time
c=$1; o=$2; shift 2; mkdir -p $o; export OMP_NUM_THREADS=2
size() { case $1 in Face*|Fin|Arch|Wall|Butte) echo 2048;; CliffBlock*) echo 512;; *) echo 1024;; esac; }
export -f size; export c o
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'python3 -W ignore paint.py {} $o $(size {}) $c rocks.npz > $o/{}.log 2>&1 || echo {} failed'
