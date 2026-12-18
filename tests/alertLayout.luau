--!strict
local AlertLayout = require("../src/shared/AlertLayout")

-- An upright phone leaves room for the menu, and never shows big text that breaks words.
local upright = AlertLayout.of(374, 666, true)
assert(upright.width == 194 and upright.textSize == 18 and not upright.fills)

-- A phone on its side has little height, so alerts use the width.
local sideways = AlertLayout.of(666, 374, true)
assert(sideways.width == 600 and sideways.textSize == 20 and sideways.fills)
assert(AlertLayout.of(666, 374, false).textSize == 18)

local desktop = AlertLayout.of(1920, 1080, true)
assert(desktop.width == 600 and desktop.textSize == 28 and not desktop.fills)
assert(AlertLayout.of(1920, 1080, false).textSize == 18)
assert(AlertLayout.of(0, 0, true).width == 0, "A screen without a size yet gave a negative width")
print("ok: alerts on upright phones, phones on their side and big screens")
