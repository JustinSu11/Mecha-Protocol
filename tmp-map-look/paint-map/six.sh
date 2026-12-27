cd /tmp/lab/paint/map
size() { case $1 in Face*|Fin|Arch|Wall|Butte) echo 1024;; CliffBlock*) echo 512;; *) echo 1024;; esac; }; export -f size; export OMP_NUM_THREADS=2
for m in glacier crevasse fairground watch_hill caldera slag_works; do mkdir -p t_$m; for n in FaceTall FaceWide Stack Boulder1; do echo $m $n; done; done | xargs -P 3 -L 1 bash -c 'python3 -W ignore paint.py $1 t_$0 $(size $1) looks/$0.json rocks.npz > t_$0/$1.log 2>&1 || echo $0 $1 failed'
