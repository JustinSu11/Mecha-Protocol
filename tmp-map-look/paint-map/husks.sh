cd /tmp/lab/paint/map
printf '%s\n' 1 2 3 4 5 | xargs -P 2 -I{} sh -c 'python3 -W ignore prop.py LostMech{} props 2048 looks/props.json own/dry_dock.npz > props/log{} 2>&1'
echo done > props/husks.done
