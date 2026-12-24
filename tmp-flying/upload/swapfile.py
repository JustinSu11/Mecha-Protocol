"""Builds the swap file from the IDs of the upload: python swapfile.py [ids.txt], in tmp-flying/upload/. It lays out the folders
that make.py wants in a temp folder, runs it as it is, and puts flyingswap.rbxmx and flyingswap.txt next to this file."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ids = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ids.txt")
work = tempfile.mkdtemp()
repo, swap = os.path.join(work, "repo"), os.path.join(work, "swap")
shutil.copytree(os.path.join(ROOT, "models", "kit"), os.path.join(repo, "models", "kit"))
shutil.copy(os.path.join(ROOT, "models", "assets.json"), os.path.join(repo, "models"))
shutil.copytree(os.path.join(HERE, "models", "parts"), os.path.join(swap, "flying", "parts"))
os.makedirs(os.path.join(swap, "ids"))
shutil.copy(ids, os.path.join(swap, "ids", "flying-1.txt"))
shutil.copy(os.path.join(HERE, "make.py"), swap)
names = sorted(f[:-4] for f in os.listdir(os.path.join(swap, "flying", "parts")) if not f.endswith("Full.glb"))
with open(os.path.join(swap, "flying", "passed.txt"), "w") as f:
    f.write("\n".join(names) + "\n")
# The kit only reads where a gun's shots start from a part's script. Rotors and wings have none, so empty scripts do.
os.makedirs(os.path.join(repo, "models", "parts"))
for name in names:
    open(os.path.join(repo, "models", "parts", f"{name.removesuffix('Left')}.py"), "w").close()
subprocess.run([sys.executable, os.path.join(swap, "make.py"), "flyingswap", "flying"], check=True, env=dict(os.environ, REPO=repo))
# Its own start signal, so no other job's loader reacts to it.
built = os.path.join(swap, "out", "flyingswap.rbxmx")
with open(built) as f:
    text = f.read()
with open(built, "w") as f:
    f.write(text.replace("BuildKitModels", "BuildFlyingModels"))
for end in ("rbxmx", "txt"):
    shutil.copy(os.path.join(swap, "out", f"flyingswap.{end}"), HERE)
shutil.rmtree(work)
