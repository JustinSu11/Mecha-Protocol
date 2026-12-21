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

assert(BuyText.saving(3, 149, 59) == 16)
assert(BuyText.saving(10, 449, 59) == 24)
assert(BuyText.saving(1, 59, 59) == 0)
assert(BuyText.saving(3, 200, 59) == 0, "A bundle that costs more never claims a saving")
print("ok: buy buttons show the right price and saving")
