"""Makes the one plugin that swaps the remade parts of all groups: python make.py NAME [group ...]
Or only the parts in a list with one "group ID" on each line: python make.py NAME first.txt

Reads <group>/passed.txt (one part ID on each line), <group>/parts/<ID>.glb and, from tier 7 on, <ID>Full.glb, and the IDs in ids/*.txt (lines
"MESH <model>.<channel> <ID>", the newest file of a group wins). Writes out/NAME.rbxmx and out/NAME.txt. It stops if a mesh has no
ID, so the swap never uploads anything."""
import glob, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO", "/home/user/mp943")
LOW = ("Junk", "Salvage", "Street", "Riot", "Military", "Siege")
name, groups = sys.argv[1], sys.argv[2:] or ["movement", "guns", "specials", "defense"]
work = f"/tmp/swap-{name}"
shutil.rmtree(work, ignore_errors=True)
os.makedirs(f"{work}/in/parts")
shutil.copytree(f"{REPO}/models/kit", f"{work}/models/kit")
shutil.copytree(f"{REPO}/models/parts", f"{work}/models/parts")
ids = json.load(open(f"{REPO}/models/assets.json"))
number = lambda path: int(re.search(r"(\d+)\.txt$", path).group(1))
parts = []
wanted = []
for group in groups:
    if group.endswith(".txt"):
        wanted += [line.split() for line in open(f"{HERE}/{group}").read().splitlines() if line.strip()]
        continue
    path = f"{HERE}/{group}/passed.txt"
    wanted += [(group, part) for part in open(path).read().split()] if os.path.exists(path) else []
# A remade part only takes IDs from the lists in ids/. An ID in assets.json could still be the old model. The ten parts of the
# scratch group are the exception: their new IDs are in assets.json.
fresh = {part + end for group, part in wanted if group != "scratch" for end in ("", "Full", "Left", "LeftFull")}
ids = {mesh: asset for mesh, asset in ids.items() if mesh.split(".")[0] not in fresh}
for path in sorted(glob.glob(f"{HERE}/ids/*.txt"), key=number):
    for model, asset in re.findall(r"^MESH (\S+) (\d+)", open(path).read(), re.M):
        ids[model] = int(asset)
json.dump(ids, open(f"{work}/models/assets.json", "w"))
for group, part in wanted:
    shutil.copy(f"{HERE}/{group}/parts/{part}.glb", f"{work}/in/parts/")
    # Tiers 1 to 6 have no effects, so they have no Full model. An old one that still lies in the folder is left out.
    if not part.startswith(LOW):
        shutil.copy(f"{HERE}/{group}/parts/{part}Full.glb", f"{work}/in/parts/")
    # A punching arm also has its mirror image for the left side of a mech.
    for model in (part + "Left", part + "LeftFull"):
        if model.endswith("Full") and part.startswith(LOW):
            continue
        if part.endswith("Fist") and os.path.exists(f"{HERE}/{group}/parts/{model}.glb"):
            shutil.copy(f"{HERE}/{group}/parts/{model}.glb", f"{work}/in/parts/")
    script = f"{HERE}/{group}/parts/{part}.py"
    if os.path.exists(script):
        shutil.copy(script, f"{work}/models/parts/")
    parts.append((group, part))
# Extra models that a group's effects use, such as a flag. They have no Full model.
extras = [path for group in sorted({group for group, _ in parts}) for path in glob.glob(f"{HERE}/{group}/effects/*.glb")]
if extras:
    os.makedirs(f"{work}/in/effects")
for path in extras:
    shutil.copy(path, f"{work}/in/effects/")
kit = f"{work}/models/kit"
subprocess.run([sys.executable, f"{kit}/studio.py", f"{work}/in", f"{work}/jobs"], check=True)
missing, count = [], 0
for path in glob.glob(f"{work}/jobs/*.json"):
    job = json.load(open(path))
    for mesh in job["part"]["meshes"] if isinstance(job, dict) and "part" in job else []:
        count += 1
        if not mesh.get("asset"):
            missing.append(f"{job['part']['name']}.{mesh['c']}")
if missing:
    raise SystemExit("no ID yet: " + " ".join(sorted(missing)))
os.makedirs(f"{HERE}/out", exist_ok=True)
subprocess.run([sys.executable, f"{kit}/plugin.py", f"{work}/jobs", f"{HERE}/out/{name}.rbxmx", name], check=True)
with open(f"{HERE}/out/{name}.txt", "w") as f:
    f.write(f"{len(parts)} parts, {len(glob.glob(f'{work}/in/*/*.glb'))} models, {count} meshes\n" + "".join(f"{g} {p}\n" for g, p in parts))
    # Ready to paste into swap.luau, with the extra models: they move away too if the place has them.
    names = [part for _, part in parts] + [os.path.basename(path)[:-4] for path in extras]
    f.write("NAMES = { " + ", ".join(f'"{each}"' for each in names) + " }\n")
print(open(f"{HERE}/out/{name}.txt").read().split("\n")[0])
