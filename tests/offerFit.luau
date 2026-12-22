--!strict
-- The starter pack shows its counts and its price without scrolling on a phone on its side. On a Galaxy A16, 685 by 338, the
-- counts were cut off (Danny's agent, D223).
local OfferFit = require("../src/shared/OfferFit")

-- Measured on Danny's agent's picture of that phone: the list is 202 pixels high, and the card starts 44 below its top.
local width, height = OfferFit.wide({ width = 575, height = 202 })
assert(width == 575, "the card isn't as wide as the list")
assert(44 + height <= 202, `the card ends {44 + height - 202} pixels below the list`)
-- On a PC it keeps the shape of the design, 1010 by 440, up to 900 pixels wide.
local wide, high = OfferFit.wide({ width = 1100, height = 560 })
assert(wide == 900 and math.abs(high / wide - 0.42) < 0.01, `{wide} by {high} on a PC`)
-- Never so flat that the items can't be recognized.
local _, least = OfferFit.wide({ width = 600, height = 60 })
assert(least >= 150, `only {least} pixels high`)
print("ok: the wide offer on a phone and a PC")
