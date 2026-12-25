"""The colors of each map. Every map has ONE main color that no other map has, so a glance at the ground tells which map it is.
Real places the colors come from:
 dry_dock    pink salt lakes, white crust on rose ground: https://en.wikipedia.org/wiki/Pink_lake, https://www.nationalgeographic.com/environment/article/western-australia-pink-lakes-travel
 glacier     blue glacier ice, turquoise melt water: https://www.usgs.gov/faqs/why-glacier-ice-blue, https://www.earthobservatory.nasa.gov/images/145055/how-glaciers-turn-lakes-turquoise
 crevasse    copper green mine waste over violet rock: https://www.nationalgeographic.com/magazine/article/see-the-grotesque-beauty-of-mining-waste, https://science.nasa.gov/earth/earth-observatory/red-rocks-and-rainbow-ridges-148234
 fairground  lavender fields between pale limestone: https://www.lonelyplanet.com/articles/lavender-fields-france, https://80.lv/articles/designing-a-stylized-provencal-environment-in-zbrush-substance-ue4
 watch_hill  chalk cliffs under green grass: https://en.wikipedia.org/wiki/Seven_Sisters,_Sussex
 caldera     black lava fields with fresh orange lava: https://science.nasa.gov/image-detail/fagradalsfjall-oli2-2023198-lrg, https://imaggeo.egu.eu/view/17103/
 slag_works  acid green pools on pale mineral ground: https://geology.com/stories/13/dallol, https://en.wikipedia.org/wiki/Dallol_(hydrothermal_system)
Keys: ground (a, b swap in broad patches), patch (darker spots), light (small light spots), rock (dark, light, seam, highlight),
road (a, b, wheel lines), second (kind, a, b, glow) for look == 1 and the height it lies at if it is flat, haze, sun (color, azimuth, height), trees, boulder."""

LOOKS = {
    "dry_dock": dict(
        ground=("#e8a3b0", "#d68998"),
        patch="#b0606f",
        light="#f6cdd0",
        rock=("#7c3b4a", "#c57880", "#4e2432", "#eab7ab"),
        road=("#7d6a70", "#927d80", "#5f5056"),
        second=("salt", "#e4ded2", "#cfc6ba", None),
        haze="#bfdcec",
        sun=("#fff0da", 235, 46),
        trees=None,
        boulder="#b06a72",
    ),
    "glacier": dict(
        ground=("#dfeaf3", "#c6d9e8"),
        patch="#a5c2da",
        light="#f4f9fc",
        rock=("#3f86b8", "#93cbe6", "#285f94", "#dff2fa"),
        road=("#6d8598", "#879dae", "#546b7e"),
        second=("ice", "#4fb6c6", "#2f8fae", None),
        haze="#c4e0f2",
        sun=("#fff6ea", 215, 40),
        trees="snow",
        boulder="#8fbcd6",
    ),
    "crevasse": dict(
        ground=("#4fae95", "#3b927f"),
        patch="#2c7268",
        light="#8fd3ba",
        rock=("#44335f", "#8468ab", "#2c2145", "#b79fd4"),
        road=("#5a625f", "#717a76", "#434a48"),
        second=None,
        haze="#b4dcea",
        sun=("#fff2de", 250, 50),
        trees=None,
        boulder="#74599a",
    ),
    "fairground": dict(
        ground=("#8a6bbb", "#7557a2"),
        patch="#6d8446",
        light="#ad92d6",
        rock=("#8f8471", "#d6c9ae", "#6b604e", "#efe5cd"),
        road=("#b59c74", "#c9b38c", "#8f7850"),
        second=("water", "#3f93b8", "#2c7398", None),
        haze="#bcdcee",
        sun=("#ffe9c4", 225, 38),
        trees="autumn",
        boulder="#b8ab92",
    ),
    "watch_hill": dict(
        ground=("#63ad30", "#4a9228"),
        patch="#357022",
        light="#9cc95a",
        rock=("#a7a08c", "#ddd8c6", "#7f7967", "#f0ecdf"),
        road=("#c4a878", "#d6bd90", "#a08456"),
        second=None,
        haze="#b6daf0",
        sun=("#fff4e0", 240, 48),
        trees="green",
        boulder="#c9c3b0",
    ),
    "caldera": dict(
        ground=("#4a464c", "#3b383e"),
        patch="#2a282d",
        light="#6e6770",
        rock=("#38343c", "#67606b", "#232026", "#8a6d66"),
        road=("#8a5a48", "#9d6c57", "#6b4438"),
        second=("lava", "#2a1c18", "#ff7a1c", "#ff6a14"),
        haze="#b9d2e2",
        sun=("#fff0dc", 230, 46),
        trees="burnt",
        boulder="#4b4346",
    ),
    "slag_works": dict(
        ground=("#a3a5a4", "#8b8f91"),
        patch="#6d7377",
        light="#c3c4be",
        rock=("#4c4f3c", "#93935e", "#2f3128", "#cdbd4c"),
        road=("#55585b", "#6a6d70", "#404346"),
        second=("acid", "#a6d62a", "#7fb51e", "#9be01e"),
        haze="#bcdcec",
        sun=("#fff2de", 245, 50),
        trees=None,
        boulder="#6d7a86",
    ),
}
# The usual color of the ground, the roads and the bare cliffs in the pictures, where noise mixes the colors above. average.py
# measures them. They are what Roblox shows.
GROUND = {
    "dry_dock": dict(ground="#d28f9b", road="#99787e", rock="#b17a79"),
    "glacier": dict(ground="#afbec9", road="#7b8d9b", rock="#8ca7bb"),
    "crevasse": dict(ground="#54a18d", road="#627d74", rock="#8573a4"),
    "fairground": dict(ground="#896faa", road="#b39b8a", rock="#afa1a5"),
    "watch_hill": dict(ground="#67a636", road="#bbae77", rock="#b4bd99"),
    "caldera": dict(ground="#575154", road="#986958", rock="#726162"),
    "slag_works": dict(ground="#8a8d8d", road="#686a69", rock="#888243"),
}
# where the landmark stands: x, y, turn in degrees, height (None = the ground there)
LANDMARK = {
    "dry_dock": (0, 0, -21.7, None),
    "glacier": (130, 60, -50, None),
    "crevasse": (-140, 40, 24, None),
    "fairground": (0, -20, 0, None),
    "watch_hill": (0, 0, 48, None),
    "caldera": (0, 0, 0, -60),
    "slag_works": None,
}

# Where the picture of each map is taken from. No wall stands between this spot and the landmark.
HERO = {
    "dry_dock": (-659, -1515, 48, 13, -7, 262),
    "glacier": (-151, -1264, 48, 130, 57, 469),
    "crevasse": (648, -99, 48, -140, 40, 200),
    "fairground": (122, -1367, 48, -20, -24, 302),
    "watch_hill": (621, -1227, 48, 71, 7, 615),
    "caldera": (-1162, -726, 48, 7, -51, 321),
    "slag_works": (-586, -1198, 48, 89, -29, 416),
}  # (x, y, height, target x, y, z)
# The spots for the loading screen's pictures where HERO doesn't show the landmark from its best side: the wave from its open end,
# and the needle with its tip against the sky. Then how wide the picture is and how far it is tipped up, in degrees.
LOADING = {
    "glacier": (384, -484, 48, 200, -20, 300, 78, 13),
    "caldera": (840, 705, 48, 0, 0, 330, 66, 9),
}


# The bright skies in Roblox make every color a good deal lighter, so a color is this much darker there than in the pictures. The
# first arena's sand gets about (100, 67, 40) after its texture, and shows as (198, 150, 102).
DARKER = 0.55
# The yard's own textures (arena_materials.luau) darken the color that the ground gets, and turn it brown: so much of red, green
# and blue is left in linear light, measured by the first arena's thread in pictures from Roblox (arena_far.py). To see a violet
# rock, it has to get more blue than that. Roblox's own textures, such as snow, aren't measured yet and count as 1.
DIRT, STONE = (0.66, 0.61, 0.56), (0.36, 0.31, 0.23)
LEFT = {"Sand": DIRT, "Ground": DIRT, "Mud": DIRT, "Salt": DIRT, "Rock": STONE, "Slate": STONE, "Basalt": STONE}
# Colors that looked right in Studio. They win over what is worked out below. Glacier Steps on 2026-12-24, seen in the sun:
# snow (221, 227, 233), ground (205, 215, 220), ice (116, 199, 218). The roads, mud and salt, were (174, 193, 209) and
# (155, 178, 201), too close to the snow, so they are a fifth darker since.
MEASURED = {
    "glacier": {
        "Snow": [155, 171, 191],
        "Ground": [144, 174, 227],
        "Mud": [92, 107, 126],
        "Salt": [72, 86, 107],
        "Glacier": [53, 109, 132],
    }
}


def linear(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def coded(v):
    return 255 * min(1, v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)


def seen(material, color):
    """How a color from 0 to 255 looks on this material in Roblox, as the color of plain plastic."""
    return [coded(linear(v) * left) for v, left in zip(color, LEFT.get(material, (1, 1, 1)))]


def rgb(code, material=None):
    """The color from 0 to 255 to give this material in Roblox, so it looks there as the code does in the pictures."""
    return [
        coded(linear(int(code[i : i + 2], 16) * DARKER) / left)
        for i, left in zip((1, 3, 5), LEFT.get(material, (1, 1, 1)))
    ]


def hexed(code, material=None):
    return "#" + "".join(f"{round(v):02x}" for v in rgb(code, material))


def shaded(code, much):
    return "#" + "".join(f"{min(255, round(int(code[i : i + 2], 16) * much)):02x}" for i in (1, 3, 5))


def mixed(a, b, share):
    """The color between two codes."""
    return "#" + "".join(
        f"{round(int(a[i : i + 2], 16) * (1 - share) + int(b[i : i + 2], 16) * share):02x}" for i in (1, 3, 5)
    )


def usual(name):
    """The colors that average.py found, or those of the palette for a map that has no pictures yet."""
    look = LOOKS[name]
    bare = mixed(*look["rock"][:2], 0.7)
    found = GROUND.get(name, dict(ground=look["ground"][0], road=look["road"][0], rock=bare))
    # Half way to the palette, so cliffs stand out from the ground.
    rock = mixed(found["rock"], bare, 0.5)
    # Where a quarry was cut into that rock, it's fresh and pale.
    return found | {"rock": rock, "stone": mixed(rock, "#ffffff", 0.4)}
