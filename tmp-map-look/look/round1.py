import sys, json
from stage import *
from PIL import ImageDraw, ImageFont

F = dict(
    hue=("rose", "tan"),
    dark=(1.0, 0.70),
    salt_share=(0.0, 0.12, 0.25),
    tracks=(0.0, 0.8),
    ripples=(0.0, 0.8),
    pebbles=(0.25, 0.8),
    pal=("now", "terra", "deep"),
    strata=(0.6, 1.3),
    cracks=(0.35, 0.85),
    varnish=(0.0, 0.5),
    foot=(0.0, 0.4),
    relief=(1.0, 2.2),
)
PAL = dict(now=("#d2827c", "#be7070", "#e0a29e"), terra=("#cf7f68", "#b0604f", "#ebbfa2"), deep=("#a8544a", "#7f3d3c", "#dca58c"))
HUE = dict(rose=("#8c595f", "#7f4f57"), tan=("#98694f", "#875a48"))


def look(f):
    d = {k: f[k] for k in ("salt_share", "tracks", "ripples", "pebbles", "strata", "cracks", "varnish", "foot", "relief")}
    g = [hx(h) * f["dark"] for h in HUE[f["hue"]]]
    code = lambda c: "#" + "".join(f"{int(round(x * 255)):02x}" for x in enc(c))
    return dict(d, sand=code(g[0]), sand2=code(g[1]), track=code(g[1] * 0.62), rock=PAL[f["pal"]], rock_grain=0.15)


def design(n, seed):
    best = None
    for t in range(400):
        r = np.random.default_rng(seed * 1000 + t)
        cols = {k: r.permutation(np.resize(np.arange(len(v)), n)) for k, v in F.items()}
        X = np.column_stack([c - c.mean() for c in cols.values()])
        C = np.abs(np.corrcoef(X.T) - np.eye(len(F))).max()
        if best is None or C < best[0]:
            best = (C, cols)
    print("largest overlap of two factors", round(best[0], 2))
    return [{k: F[k][c[i]] for k, c in best[1].items()} for i in range(n)]


def sheets(pics, order, out, task):
    """pics in the places that order gives them, six to a sheet"""
    os.makedirs(out, exist_ok=True)
    f = ImageFont.load_default(size=26)
    for q in range(4):
        p = Image.new("RGB", (1998, 748))
        for j in range(6):
            i = q * 6 + j
            x, y = j % 3 * 666, j // 3 * 374
            p.paste(Image.fromarray(pics[order[i]]).resize((662, 370), Image.LANCZOS), (x + 2, y + 2))
            dr = ImageDraw.Draw(p)
            dr.rectangle((x + 2, y + 2, x + 44, y + 34), fill="black")
            dr.text((x + 8, y + 2), str(i + 1), fill="white", font=f)
        p.save(f"{out}/sheet-{q + 1}.jpg", quality=90)
    open(f"{out}/TASK.md", "w").write(task)
    json.dump([int(o) for o in order], open(f"{out}-order.json", "w"))


TASK = """You see 24 numbered pictures of the same place in a robot battle game, with different looks for its ground and rock. refs.jpg shows six released games as the bar.
Judge only how good the ground and the rock look, and how well they work together: believable material, a clear difference between ground and rock, depth, color. The sky, signs, the green mech and its lift are the same in all and don't count. The place is a dried-out pink sea with salt, and it should stay recognizable as that, not become any brown desert.
Grade each from 1 to 10 in steps of 0.5: 8 = could stand beside refs.jpg, 6 = a clear step below, 4 = a player notices faults at once, 2 = unfinished. Use the whole range and compare the pictures with each other.
Add letters if they apply: B sunlit parts burnt out to white, F bare or smeared surfaces, S stripes or patterns that look painted on, N too noisy, M ground and rock melt together, W doesn't look like a pink dried-out sea. Otherwise a dash.
Answer with 24 lines and then two short lines, nothing else:
1: 5.5 BM
...
best: what the three best have in common
missing: what even the best one lacks most against refs.jpg"""
if __name__ == "__main__":
    import shutil

    q = np.array(json.load(open("fit.json")))
    D = design(22, 1)
    json.dump(D, open("round1.json", "w"))
    for n, sd in (("lift24", 1), ("lift20", 2)):
        v = load("dry_dock", n)
        t = time.time() if "time" in globals() else 0
        pics = [show(v, look(f), q) for f in D] + [np.uint8(v.now * 255 + 0.5), np.uint8(v.painted * 255 + 0.5)]
        o = np.random.default_rng(sd).permutation(24)
        out = f"{WORK}/crit/r1-{n}"
        sheets(pics, o, out, TASK)
        shutil.copy(WORK + "/crit/pair1/refs.jpg", out)
