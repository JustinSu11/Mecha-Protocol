"""The look of each grade: the color and the Roblox material of each channel before a player paints it.

Danny's agent gave the colors on 2026-12-19. It also decided that all five paint and hardware channels are Metal at every
grade, and that only Glow is Neon.
"""

#              Primary    Secondary  Accent     Hardware   Detail
COLORS = {
    "Junk": ("#c76732", "#364957", "#eab44b", "#191f26", "#af8162"),
    "Salvage": ("#ce743b", "#405663", "#efb94b", "#212c34", "#9aa4a2"),
    "Street": ("#2c9572", "#364857", "#ffdc55", "#0f1a22", "#99a6a6"),
    "Riot": ("#315f9d", "#879db5", "#e6ebee", "#091321", "#7a95a9"),
    "Military": ("#798549", "#48595b", "#e0c681", "#232d2d", "#a3b2b0"),
    "Siege": ("#e08a3c", "#394653", "#f6d478", "#1f2830", "#a8acad"),
    "Warlord": ("#7947b7", "#31304c", "#eeb651", "#1d192d", "#dcd7e5"),
    "Colossus": ("#bcd9d8", "#176574", "#fe653e", "#1f3345", "#819fa7"),
    "Cataclysm": ("#394859", "#a5abad", "#ffc841", "#27242c", "#a49381"),
    "Extinction": ("#50335b", "#23858b", "#ecd7a8", "#20182f", "#67aeb6"),
    "God": ("#f8f0dd", "#1b304b", "#d8a041", "#152336", "#d8b577"),
    "Forbidden": ("#22222d", "#b12037", "#eac49a", "#413844", "#8b6a7d"),
}


# The small guarded lights of grades 4 to 6. The grades below have none, and from Warlord up every part has a glow of its own.
GLOW = {"Riot": "#4f9dff", "Military": "#ffb347", "Siege": "#ffb347"}


def _look(grade):
    channels = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
    look = {channel: (color, "Metal") for channel, color in zip(channels, COLORS[grade])}
    if grade in GLOW:
        look["Glow"] = (GLOW[grade], "Neon")
    return look


LOOKS = {grade: _look(grade) for grade in COLORS}
