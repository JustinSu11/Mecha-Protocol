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
        ground=("#d27a8c", "#ba6074"),
        patch="#93485c",
        light="#eaa9b2",
        rock=("#7c3b4a", "#c57880", "#4e2432", "#eab7ab"),
        road=("#7d6a70", "#927d80", "#5f5056"),
        second=("salt", "#e6cacb", "#c4959c", None),  # a pink salt lake: white salt looked like snow
        haze="#bfdcec",
        sun=("#fff0da", 235, 46),
        trees="coral",
        boulder="#b06a72",
    ),
    "glacier": dict(
        ground=("#dfeaf3", "#c6d9e8"),
        patch="#a5c2da",
        light="#f4f9fc",
        rock=("#3f86b8", "#93cbe6", "#285f94", "#dff2fa"),
        road=("#6d8598", "#879dae", "#546b7e"),
        second=("ice", "#5598bc", "#3b7499", None),
        haze="#c4e0f2",
        sun=("#fff6ea", 215, 40),
        trees="snow",
        boulder="#7d9bbf",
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
        trees="crystal",
        boulder="#74599a",
    ),
    "fairground": dict(
        ground=("#8a6bbb", "#7557a2"),
        patch="#6d8446",
        light="#ad92d6",
        rock=("#8f8471", "#d6c9ae", "#6b604e", "#efe5cd"),
        road=("#b59c74", "#c9b38c", "#8f7850"),
        second=("water", "#1f5b5e", "#17474a", None),
        haze="#bcdcee",
        sun=("#ffe9c4", 225, 38),
        trees="autumn",
        boulder="#b8ab92",
    ),
    "watch_hill": dict(
        ground=("#63ad30", "#4a9228"),
        patch="#357022",
        light="#9cc95a",
        rock=("#a8916c", "#cbb893", "#746446", "#e4d6b4"),
        road=("#c4a878", "#d6bd90", "#a08456"),
        second=None,
        haze="#b6daf0",
        sun=("#fff4e0", 240, 48),
        trees="green",
        boulder="#c2ae88",
    ),
    "caldera": dict(
        ground=("#4a464c", "#3b383e"),
        patch="#252427",
        light="#656066",
        rock=("#4a403f", "#816b63", "#372f2f", "#a58477"),
        road=("#86584a", "#99695a", "#66423a"),
        second=("lava", "#4a3b38", "#ff7a1c", "#ff6a14"),
        haze="#b9d2e2",
        sun=("#fff0dc", 230, 46),
        trees="burnt",
        boulder="#54433f",
    ),
    "slag_works": dict(
        ground=("#a3a5a4", "#8b8f91"),
        patch="#6d7377",
        light="#c3c4be",
        rock=("#3f4b58", "#7f8f9d", "#2a333d", "#c2b64e"),
        road=("#55585b", "#6a6d70", "#404346"),
        # The floor under the acid and its wet rim are dark. The acid itself is Neon tiles (ACID in pack.py).
        second=("acid", "#22330c", "#162208", "#22330c"),
        haze="#bcdcec",
        sun=("#fff2de", 245, 50),
        trees="crusted",
        boulder="#6d7a86",
    ),
}
# The color of the ground, the roads and the bare cliffs in the game, where each kind of ground has a single one. A map without its
# own takes them from the palette above. Rock is at least 15 away from the ground (CIEDE2000), or a cliff melts into it.
# Justin approved the look of the seven maps on pictures on 2026-12-25, and one glance has to tell which map it
# is. Critics later asked for calmer colors, and step by step three maps became the same brown desert. So these come from the
# approved pictures: only change one if it moves toward them.
GROUND = {
    "dry_dock": dict(ground="#c28690", road="#a06c70", rock="#c87c76"),  # dusty rose sand under salmon rose rock
    # Snow that mechs packed hard is blue-gray, one hue with the snow beside it. A warm gray road looked cut out of paper.
    "glacier": dict(ground="#cbdae5", road="#869ab4", rock="#8ca7bb"),
    # Calm blue-green moss, dusty olive ways, violet rock.
    "crevasse": dict(ground="#59837b", road="#626f62", rock="#77678e"),
    # Lavender earth between cliffs of cream limestone.
    "fairground": dict(ground="#937ba8", road="#a78f8c", rock="#d3bd9a"),
    # Chalk hills: where people walk, the grass is gone and the pale rock shows, as on the South Downs Way.
    "watch_hill": dict(ground="#64b43a", road="#ac9870", rock="#bba786", loose="#a99877"),
    # The black is a step lighter than fresh lava, and the rock is a warm brown-gray: darker, its walls in the shade were black in
    # Studio, and pale cold rock looked like concrete. The ways are a little darker than the ash, as on the approved picture, and
    # loose rock and boulders are dark too: pale, they looked like loaves of bread.
    "caldera": dict(ground="#514640", road="#514440", rock="#a89084", loose="#8a7469"),
    "slag_works": dict(ground="#7d7d79", road="#494a48", rock="#676748"),  # gray slag, and rock with sulfur in it
}
# How high the second ground of a map reaches, on the map of 6,400 studs: water, acid and lava stand level at this height, and salt
# and ice lie in hollows below it.
LEVEL = {"dry_dock": 15, "glacier": 9, "fairground": -8, "caldera": -70, "slag_works": -11}
# Lifts and the places of wrecks stand at least this high there, or water, lava or acid would lie over them.
DRY = {name: LEVEL[name] + 3 for name in ("fairground", "caldera", "slag_works")}
# The lava fills the crater up to this far from the middle. Further out it runs over the ground in streams.
CRATER = 700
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
    "dry_dock": (-25, -1106, 48, 13, -7, 262),
    "glacier": (558, -1118, 48, 130, 57, 469),
    "crevasse": (648, -99, 48, -140, 40, 200),
    "fairground": (122, -1367, 48, -20, -24, 302),
    "watch_hill": (621, -1227, 48, 71, 7, 615),
    "caldera": (-1162, -726, 48, 7, -51, 321),
    "slag_works": (-586, -1198, 48, 89, -29, 416),
}  # (x, y, height, target x, y, z)
# The spots for the loading screen's pictures where HERO doesn't show the landmark from its best side: the wave from its open
# end, and the needle with its tip against the sky. Then how wide the picture is and how far it is tipped up, in degrees.
LOADING = {
    "glacier": (686, -168, 48, 130, 57, 380, 80, 14),
    "caldera": (840, 705, 48, 0, 0, 330, 66, 9),
}


# What dried up on the ground of each map lies in patches: the map's own color, a little lighter, with so much of another one in it.
CRUST = {
    "dry_dock": ("#f0cfd2", 0.2),
    "glacier": ("#a5c2da", 0.45),
    "crevasse": ("#8a6c35", 0.06),  # dry grass and lichen, close to the moss (ochre() in pack.py)
    # The second lavender, a little darker and bluer: the other violet of its rows (lavender.py).
    "fairground": ("#514274", 0.5),
    "watch_hill": ("#a8a460", 0.2),
    "caldera": ("#74635a", 0.25),
    "slag_works": ("#d9cc7a", 0.16),  # its crust has a color of its own (own_kinds)
}
# What lies on the ledges of the cliffs, where it isn't just paler rock: snow, and sulfur.
LEDGES = {"caldera": "#877874", "glacier": "#e3ecf3", "slag_works": "#847e57"}
# What grows on the open ground: the color of the grass, of the bushes and of dead wood. The bushes are green samphire on the salt
# (https://en.wikipedia.org/wiki/Tecticornia), dwarf birch under rime (https://en.wikipedia.org/wiki/Betula_nana) in the snow, and
# lavender in its fields. On the lava grow only lichens, as in Timanfaya
# (https://www.miteco.gob.es/en/parques-nacionales-oapn/red-parques-nacionales/parques-nacionales/timanfaya/valores-naturales/ecosistemas-terrestres.html).
# How large trees stand on the map next to how flora.py draws them. A big tree is 12 to 14 meters high, so it reaches a mech's knee.
# Crystals and coral get a little higher, since they say which map this is.
GROWN = {"crystal": 0.32, "coral": 0.34, "green": 0.27}
PLANTS = {
    "dry_dock": ("#d8ae8a", "#94685c", "#705048"),  # dry bushes: a dark foot, pale tips
    "glacier": ("#d6cdb4", "#929bab", "#6f6a6c"),
    "crevasse": ("#c4ad52", "#47806f", "#d0c4b4"),
    "fairground": ("#d6c069", "#6e5890", "#7a6853"),
    "watch_hill": ("#b9a862", "#40662a", "#7a6853"),
    "caldera": ("#5f4c39", "#554c3d", "#6e625c"),
    "slag_works": ("#c8b545", "#7d5a35", "#8f877e"),
}


# Roblox's sun makes the ground this much lighter than its color (measured on the first arena on 2026-12-25), so a color has to
# be that much darker than in the pictures.
DARKER = 1 / 2.8
# How much light the texture of a material leaves. The first arena's pictures (ground_textures.py) are nearly gray, and Roblox
# draws fabric about as dark. Its own textures, such as grass, aren't measured yet, except for snow, and count as 1.
PICTURES = ("Sand", "Ground", "Mud", "Salt", "Rock", "Slate", "Basalt", "Sandstone", "Cobblestone")
LEFT = dict.fromkeys((*PICTURES, "Fabric", "Limestone", "Pavement", "Asphalt"), 0.6) | {"Snow": 0.8}
# Colors that looked right in Studio. They win over what is worked out below. Glacier Steps in the sun on 2026-12-26: the snow
# at (217, 221, 227) to (230, 234, 241) had no shade left, and ice at (112, 212, 234) looked like a swimming pool, so both got
# darker, and the ice less green.
# Later that day the whole map was still one pale cyan, so the three stand apart now: snow that is warm in the sun, cliffs that are
# deeper and grayer blue with darker feet and snow on their ledges, and a lake darker than both. The ways lie between.
# Old Fairground: the gravel at the cliffs showed as pink patches, and then as brown stains, so it's earth near the sand.
# Rock, its dark layer (Slate), its pale one (Limestone) and its ledges (Basalt) come from the approved pictures, measured against
# those from Roblox on 2026-12-26: there every cliff was a single color, darker and colder than approved.
MEASURED = {
    "dry_dock": {
        # One family of warm salmon rose, as on the approved picture: sunlit about (215, 135, 130) in Roblox, shade about half
        # as bright. At [142, 90, 80] the cliffs came out maroon (104, 60, 59) and nearly black in the shade.
        "Rock": [210, 130, 124],
        # Slightly darker red layers and pale rosy tops, close enough to the rock that they are no stripes of paint.
        "Slate": [190, 112, 112],
        "Limestone": [220, 148, 140],
        "Basalt": [224, 162, 158],
        # The ground, neighbors within a tenth of each other: dusty rose on open ground, a little darker in the old channels,
        # a darker worn way, pale dry sand in the loose places, coarse red scree below the cliffs.
        "Sand": [140, 89, 95],
        "Ground": [133, 83, 88],
        "Mud": [122, 76, 78],
        "Salt": [130, 82, 84],
        "Sandstone": [152, 102, 102],
        "Cobblestone": [134, 72, 68],
        # The salt crust, only a step paler than the dry sand around it, or it is a blob of white paint.
        "Snow": [160, 124, 123],
    },
    "crevasse": {
        # Keep the rock cooler and less pink than the crystal. Compare critic/SOURCES.txt
        # cx-09.jpg and wot-07.jpg (luma interquartile ranges 106 and 58 at 60-75% height).
        # At lift 12 the range was 57. Preserve separation without making the ledges white.
        "Rock": [86, 76, 104],
        "Slate": [68, 59, 84],
        "Limestone": [107, 96, 123],
        "Basalt": [62, 112, 98],
    },
    "caldera": {
        # Warm gray-brown as on the approved picture, and near each other: with a wider spread every cliff had a tan stripe,
        # and the darkest was a black slab in the shade.
        "Rock": [143, 119, 105],
        "Slate": [136, 113, 101],
        "Limestone": [148, 123, 108],
        "Basalt": [141, 119, 107],
    },
    "slag_works": {
        # Round 8, lifts 0/4/12: median luma at 60-75% of frame height was 150-159.
        # Compare critic/SOURCES.txt (cx-09.jpg, wot-07.jpg, wf-04.jpg): 90, 69, 79.
        # Keep slag lighter than those scenes, with a gradual shoulder either side of the wheel marks.
        "Sand": [98, 98, 95],
        "Ground": [91, 91, 88],
        # A cool worn lane through warm ash. Keep the darker contact shadows below both tracks.
        "Salt": [76, 78, 78],
        "Mud": [65, 67, 68],
        "Cobblestone": [85, 84, 80],
        # Lift 20 showed bright yellow rectangles on vertical faces. Keep sulfur at the rim
        # and use the map team's tested limestone range on exposed strata.
        "Rock": [99, 99, 79],
        "Slate": [76, 78, 69],
        "Limestone": [124, 120, 78],
        "Basalt": [108, 104, 80],
    },
    "glacier": {
        "Snow": [155, 162, 176],
        # Patches stay near the snow, or the map looks like camouflage. The ways are what stands out.
        "Ground": [137, 151, 174],  # wind crust on what faces the wind
        "Salt": [108, 120, 144],
        "Mud": [98, 110, 134],
        "Rock": [130, 154, 178],
        # The layers and ledges of the cliffs stay near the rock: much darker and paler ones broke the walls into zigzag stripes.
        "Slate": [122, 145, 171],
        "Limestone": [137, 162, 183],
        "Basalt": [149, 166, 186],
        "Cobblestone": [134, 142, 156],
        "Glacier": [20, 62, 82],  # the frozen lakes: darker and greener than any shade on snow
        # Rime around the lake and in its cracks, between the snow and the ice.
        "Sandstone": [141, 160, 183],
    },
    # Old Fairground: lavender earth on the whole map, deeper and bluer where the flowers stand, and dusty where people walk.
    "fairground": {
        # The meadow is clearly darker and more purple than the ways, or a pilot sees one pink fog (measured on 2026-12-26).
        # Heather and field soil stay close to the value of the mauve earth: much darker, they were holes of violet paint.
        "LeafyGrass": [102, 76, 112],
        "Grass": [98, 74, 104],
        "Ground": [107, 83, 92],
        "Salt": [123, 99, 91],
        "Mud": [118, 94, 88],
        "Cobblestone": [110, 89, 93],
        "Rock": [166, 137, 105],
        "Slate": [150, 124, 95],
        "Limestone": [177, 150, 116],
        "Basalt": [115, 88, 122],  # the heather on hilltops and mesa tops (arena_ground.luau)
    },
    # Watch Hill: Roblox's grass shows much lighter and more lime than leafy grass of the same color. [61, 80, 33] still came
    # out as (115, 158, 51) beside (108, 142, 84) on 2026-12-26. [55, 68, 40] was (100, 135, 61)
    # there. The meadow is now the fresh green of the approved picture, so the dried grass is a light olive beside it.
    "watch_hill": {
        # Four kinds of meadow, near each other in value: short bright grass, long dark grass with clover, straw and bare earth.
        "LeafyGrass": [64, 80, 40],
        "Grass": [47, 63, 35],
        "Sand": [138, 126, 76],
        "Ground": [128, 112, 82],
        "Rock": [160, 146, 120],
        "Slate": [164, 149, 122],  # the rock among the cliff pieces: darker, it lay on them as olive-black blotches
        "Limestone": [170, 156, 129],
        "Basalt": [82, 116, 52],
    },
}
# On these the ground's own green or purple grows over the ledges and tops of the rock, as on the approved pictures.
CAPPED = ("crevasse", "fairground", "watch_hill")


def linear(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def coded(v):
    return 255 * min(1, v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)


def seen(material, color):
    """How a color from 0 to 255 looks on this material in Roblox, as the color of plain plastic."""
    return [coded(linear(v) * LEFT.get(material, 1)) for v in color]


def shown_as(material, other, color):
    """The color from 0 to 255 that makes the material `other` look like `material` in this color."""
    return [coded(linear(v) * LEFT.get(material, 1) / LEFT.get(other, 1)) for v in color]


def shown(code, material=None):
    """How a color that Roblox gets looks in the pictures: the other way around from rgb()."""
    return "#" + "".join(
        f"{round(coded(linear(int(code[i : i + 2], 16)) * LEFT.get(material, 1) / DARKER)):02x}" for i in (1, 3, 5)
    )


def rgb(code, material=None):
    """The color from 0 to 255 to give this material in Roblox, so it looks there as the code does in the pictures."""
    return [coded(linear(int(code[i : i + 2], 16)) * DARKER / LEFT.get(material, 1)) for i in (1, 3, 5)]


def hexed(code, material=None):
    return "#" + "".join(f"{round(v):02x}" for v in rgb(code, material))


def shaded(code, much):
    return "#" + "".join(f"{min(255, round(int(code[i : i + 2], 16) * much)):02x}" for i in (1, 3, 5))


def mixed(a, b, share):
    """The color between two codes."""
    return "#" + "".join(
        f"{round(int(a[i : i + 2], 16) * (1 - share) + int(b[i : i + 2], 16) * share):02x}" for i in (1, 3, 5)
    )


# The layers in the cliffs that have another color than the rock, as the orange ones of the first map, so a map isn't two colors.
# usual() brings them half way to the rock, or every cliff looks like a cake with the same two layers.
BANDS = {
    "dry_dock": "#d89690",
    "glacier": "#96b9f0",
    "crevasse": "#857788",
    "fairground": "#d8b083",
    "watch_hill": "#ae945f",
    "caldera": "#a48c80",
    "slag_works": "#867f56",
}

# The maps whose ground is grass.
MEADOW = ("fairground", "watch_hill")


def usual(name):
    """The colors of the ground, the roads, the rock, cut stone and blown dust of a map."""
    look = LOOKS[name]
    bare = mixed(*look["rock"][:2], 0.7)
    found = GROUND.get(name, dict(ground=look["ground"][0], road=look["road"][0], rock=bare))
    # Half way to the palette, so cliffs stand out from the ground.
    rock = mixed(found["rock"], bare, 0.5)
    # A road has the color of the ground, a good fifth darker, with a third of its own: Roblox draws a hard border between the two.
    # On black lava it's lighter and a little rusty, and through grass goes bare earth.
    # In The Crevasse they are dry dust, warm and paler than the moss around them.
    road = mixed(
        shaded(found["ground"], {"caldera": 1.3}.get(name, 0.78)),
        found["road"],
        0.85 if name in MEADOW or name == "crevasse" else 0.65 if name == "caldera" else 0.35,
    )
    # Where a quarry was cut into that rock, it's fresh and pale. Loose rocks and those in the cliffs have the color of the cliffs.
    # Wind blows snow and salt around, and elsewhere the bare earth of the roads.
    dust = found["ground"] if name in ("glacier", "dry_dock") else road
    more = {
        "band": mixed(rock, BANDS[name], 0.5),
        # Cut stone as pale as elsewhere showed on The Caldera's cliffs as a white slab.
        "stone": mixed(rock, "#ffffff", {"caldera": 0.15, "crevasse": 0.1}.get(name, 0.4)),
        "loose": found.get("loose", rock),
    }
    return found | more | {"rock": rock, "road": road, "dust": dust}


def own_kinds(name):
    """The kinds of ground that a map colors by its own rule, by their number in pack.py."""
    if name == "crevasse":
        found = usual(name)
        ground, road, rock = found["ground"], found["road"], found["rock"]
        return {
            # Patches that stay near the moss, or it looks like camouflage. Only the roads stand out.
            1: ("Ground", mixed(ground, CRUST[name][0], 0.04)),  # also the ragged rim of the dry drifts
            # Dry fines collect on the two shoulders of the compacted Mud lanes in ways.py. At lift 20
            # the old Salt (70% road) disappeared into the lane. Keep its edges lighter than the moss.
            # critic/SOURCES.txt, robocraft/rc08.jpg: path and verge luma 117 and 139 at (206,165)
            # and (193,165) on a 570 x 320 frame. Keep that dark path but give the dust a teal cast.
            3: ("Salt", "#82928a"),
            6: ("Basalt", shaded(rock, 1.05)),  # any paler, and the ledges looked like shelves
            # Soil and rubble at the foot of the cliffs, a little darker than the moss.
            9: ("Cobblestone", shaded(mixed(ground, rock, 0.2), 0.94)),
        }
    if name == "glacier":
        return {
            # The beds of the cliffs in clear bands: deep blue ice, white firn and cyan ice, as on the face of a glacier. At their
            # foot and on the floor, dark frozen bedrock and gravel.
            5: ("Slate", "#3f6292"),
            6: ("Basalt", "#cfe0ee"),
            9: ("Cobblestone", "#646f82"),
            10: ("Limestone", "#64aac6"),
        }
    if name == "slag_works":
        ground = usual(name)["ground"]
        oily = "#565b60"
        return {
            1: ("Ground", mixed(ground, oily, 0.08)),
            # The layers of the cliffs: slag gray, and sulfur on the ledges and tops.
            5: ("Slate", "#5e6361"),
            6: ("Basalt", "#9d9556"),
            # Sulfur dried along the acid and in the cracks of the ground, as at Dallol.
            8: ("Sandstone", mixed(ground, "#c4a63e", 0.35)),
            # Pure oil in patches on the pale ash looked like the coat of a cow.
            9: ("Cobblestone", mixed(ground, oily, 0.06)),
        }
    if name == "caldera":
        # Ash is the ground (kind 0). Black ropy lava, brown ways and rusty red cinder, all close in value (ash() in lava.py).
        return {
            1: ("Ground", "#433b3c"),
            2: ("Mud", "#75635a"),
            3: ("Salt", "#64544d"),
            8: ("Sandstone", "#60392b"),
            9: ("Cobblestone", "#55423a"),
        }
    if name == "dry_dock":
        found = usual(name)
        ground, rock = found["ground"], found["rock"]
        return {
            # The damp sand of the old channels (pack.py) stays near the sand, or the floor looks like camouflage.
            1: ("Ground", mixed(shaded(ground, 0.95), "#8a5560", 0.06)),
            # Packed earth of the haul roads and the yards, about 30 % darker than the sand, so a pilot sees where they go.
            2: ("Mud", mixed(found["road"], ground, 0.12)),
            3: ("Salt", found["road"]),
            # Coarse gravel of dead coral.
            9: ("Cobblestone", mixed(mixed(ground, rock, 0.4), "#c98c8e", 0.2)),
        }
    if name not in MEADOW:
        return {}
    found = usual(name)
    ground, road, rock = found["ground"], found["road"], found["rock"]
    if name == "fairground":
        return {
            1: ("Ground", mixed(ground, road, 0.9)),
            3: ("Salt", mixed(ground, road, 0.97)),
            # The pale layers of the cliffs hardly differ from the rock. Lighter ones were a khaki stripe and mauve patches.
            6: ("Basalt", shaded(rock, 1.13)),
            10: ("Limestone", shaded(rock, 1.07)),
        }
    return {
        # Trodden and dried grass stays near the meadow, or it lies on the hills in brown blotches.
        # Bare earth and gravel along the ways and at the feet of the cliffs.
        1: ("Ground", mixed(ground, road, 0.75)),
        # The layers of a chalk cliff, as at the Seven Sisters and in the Burren: cream chalk, pale ledges and a warm ochre bed.
        5: ("Slate", mixed(shaded(rock, 0.95), "#5f6a34", 0.06)),
        6: ("Basalt", shaded(rock, 1.07)),
        10: ("Limestone", mixed(shaded(rock, 0.9), "#a88a52", 0.3)),
        # Long grass and clover in the hollows and on the slopes away from the sun.
        7: ("Grass", mixed(shaded(ground, 0.9), "#3f6b34", 0.2)),
        # Grass dried to straw on the dry edges.
        8: ("Sand", mixed(ground, "#c4ac5c", 0.7)),
        9: ("Ground", mixed(ground, road, 0.75)),
    }
