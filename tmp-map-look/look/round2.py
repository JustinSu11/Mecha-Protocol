import sys, json, shutil
import round1
from round1 import *
from concurrent.futures import ThreadPoolExecutor

round1.F = F = dict(
    sandc=("rose", "pink", "mauve"),
    dark=(1.0, 0.8),
    salt_share=(0.18, 0.32),
    crust=(0.6, 1.3),
    wet=(0.0, 0.9),
    scree=(0.35, 1.0),
    contact=(0.1, 0.5),
    ledge=(0.4, 1.2),
    patches=(0.0, 0.7),
    pal=("terra", "deep", "salmon"),
    relief=(1.8, 3.0),
    relief_g=(1.8, 3.0),
    fade=(0.2, 0.75),
    varnish=(0.15, 0.6),
    grain=(0.12, 0.26),
)
SAND = dict(rose=("#8c595f", "#7a4a53"), pink=("#a05c68", "#8c4a58"), mauve=("#7f5762", "#6b4654"), approved=("#c06a80", "#a95a72"))
# The deep one for Roblox: its cream layers burnt out to white in the sun there.
PAL["deep8"] = ("#a8503f", "#7f3a37", "#cf917a")
PAL["salmon"] = ("#dd9480", "#c4705f", "#f2cdb4")


def look2(f):
    d = {k: f[k] for k in ("salt_share", "crust", "wet", "scree", "contact", "ledge", "patches", "relief", "relief_g", "fade", "varnish")}
    code = lambda c: "#" + "".join(f"{int(round(x * 255)):02x}" for x in enc(c))
    a, b = (hx(h) * f["dark"] for h in SAND[f["sandc"]])
    return dict(
        d,
        sand=code(a),
        sand2=code(b),
        track=code(b * 0.6),
        dry=code(a * 1.45 + 0.03),
        salt="#e8d6cf",
        tracks=0.6,
        ripples=0.5,
        pebbles=1.0,
        cracks=0.8,
        foot=f.get("foot", 0.2),
        skirt=0.8,
        strata=f.get("strata", 1.1),
        rock=PAL[f["pal"]],
        rock_grain=f["grain"],
    )


if __name__ == "__main__":
    q = np.array(json.load(open("fit.json")))
    D = design(23, 2)
    json.dump(D, open("round2.json", "w"))
    for n, sd in (("lift24", 11), ("lift12", 12)):
        v = load("dry_dock", n)
        show(v, look2(D[0]), q)
        with ThreadPoolExecutor(3) as ex:
            pics = list(ex.map(lambda f: show(v, look2(f), q), D))
        pics.append(np.uint8(v.now * 255 + 0.5))
        o = np.random.default_rng(sd).permutation(24)
        out = f"{WORK}/crit/r2-{n}"
        sheets(pics, o, out, TASK)
        shutil.copy(WORK + "/crit/pair1/refs.jpg", out)
