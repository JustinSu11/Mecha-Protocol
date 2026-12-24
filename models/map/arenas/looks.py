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
        road=("#a08a86", "#bba7a0", "#7d6866"),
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
        road=("#93a9ba", "#afc1ce", "#73899c"),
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
        road=("#6f8f8c", "#8dabA5", "#54716f"),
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
        road=("#a68d63", "#bda67a", "#82693f"),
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
        rock=("#2f2c33", "#57525c", "#1d1b20", "#7d6a68"),
        road=("#6c625f", "#847873", "#524a48"),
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
        rock=("#3f4b58", "#7f8f9d", "#2a333d", "#c2b64e"),
        road=("#7b7d7e", "#96989a", "#5e6063"),
        second=("acid", "#a6d62a", "#7fb51e", "#9be01e"),
        haze="#bcdcec",
        sun=("#fff2de", 245, 50),
        trees=None,
        boulder="#6d7a86",
    ),
}
# where the landmark stands: x, y, turn in degrees, height (None = the ground there)
LANDMARK = {
    "dry_dock": (0, 0, -21.7, None),
    "glacier": (130, 60, 0, None),
    "crevasse": (-140, 40, 24, None),
    "fairground": (0, -20, 0, None),
    "watch_hill": (0, 0, 0, None),
    "caldera": (0, 0, 0, -60),
    "slag_works": None,
}


# The bright skies in Roblox make every color a good deal lighter, so all colors are this much darker there than in the pictures.
# It is what the first arena needed: its sand is (120, 85, 55) in the game and (201, 138, 85) in its pictures.
DARKER = 0.6


def rgb(code, much=DARKER):
    """The color for Roblox, from 0 to 255."""
    return [int(code[i : i + 2], 16) * much for i in (1, 3, 5)]


def hexed(code):
    return "#" + "".join(f"{round(v):02x}" for v in rgb(code))
