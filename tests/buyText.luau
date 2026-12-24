--!strict
-- Checks how buy buttons read their price. The saving comes from the approved crate offers: 59 for one, 149 for three
-- and 449 for ten, which say SAVE 16% and SAVE 24%.
local BuyText = require("../src/shared/BuyText")

local function check(text: string, words: string, price: string, currency: string)
	local offer = BuyText.read(text)
	assert(offer, `"{text}" has a price`)
	local got = `{offer.words}|{offer.price}|{offer.currency}`
	assert(got == `{words}|{price}|{currency}`, `"{text}" reads as {got}`)
end
check("BUY FOR 1,600 SCRAP", "BUY", "1,600", "Scrap")
check("BUY 10 FOR 449 ROBUX", "BUY 10", "449", "Robux")
check("Buy Mk 2 Cannon for 12,000 Scrap", "Buy Mk 2 Cannon", "12,000", "Scrap")
check("+5 levels  99 Robux", "+5 levels", "99", "Robux")
check(`START CLAN  {BuyText.ROBUX} 400`, "START CLAN", "400", "Robux")
for _, text in { "COMING SOON", "SEE CRATES", "+5 LEVELS", "" } do
	assert(BuyText.read(text) == nil, `"{text}" has no price`)
end

-- After a try to buy a crate, its page says that it was bought, or why not.
assert(BuyText.crateBought("Rustbox", true, 0) == "You bought a Rustbox.")
-- The Scrap is gone after a purchase, so being short then doesn't make it a failure.
assert(BuyText.crateBought("Rustbox", true, 1600) == "You bought a Rustbox.")
assert(BuyText.crateBought("Warden Crate", false, 1200) == "Not bought. You need 1,200 more Scrap.")
assert(BuyText.crateBought("Rustbox", false, -400) == "Not bought. Try again in a moment.")

assert(BuyText.saving(3, 149, 59) == 16)
assert(BuyText.saving(10, 449, 59) == 24)
assert(BuyText.saving(1, 59, 59) == 0)
assert(BuyText.saving(3, 200, 59) == 0, "A bundle that costs more never claims a saving")

-- Where Roblox restricts paid random items, a crate shows no price, also when it sells for Robux only, like Doomsday.
assert(BuyText.crate(nil, 29, false) == "NOT FOR SALE", "A restricted player sees a Robux price")
assert(BuyText.crate(1600, nil, false) == "NOT FOR SALE")
assert(BuyText.crate(nil, 29, true) == "29 ROBUX" and BuyText.crate(1600, nil, true) == "1,600 SCRAP")
assert(BuyText.crate(nil, nil, true) == "COMING SOON")
-- While Roblox hasn't answered yet, it is neither for sale nor refused.
assert(BuyText.crate(1600, 29, nil) == "CHECKING", "A player still being checked is told the crate isn't for sale")
-- A crate sold both ways shows both prices, as in the approved picture: 1,600 Scrap for a Rustbox and its Robux price.
local both = string.gsub(BuyText.crate(1600, 9, true), "<[^>]*>", "")
assert(both == `1,600 SCRAP  {BuyText.ROBUX} 9`, `A Rustbox's card says "{both}"`)
assert(BuyText.crate(1600, 9, false) == "NOT FOR SALE", "A restricted player sees a price")
-- Too little Scrap colors the Scrap price and leaves the Robux price alone.
local short = BuyText.crate(19200, 19, true, "ff0000", "ffffff")
assert(string.find(short, '<font color="#ff0000">19,200', 1, true), "The Scrap price isn't marked as too high")
assert(string.find(short, `<font color="#ffffff">{BuyText.ROBUX} 19`, 1, true), "The Robux price is marked too")
print("ok: buy buttons show the right price and saving")
