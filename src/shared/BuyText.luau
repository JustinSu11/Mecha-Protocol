--!strict
-- The words on a buy button, taken apart so the price can be the biggest thing on it, and the saving on a bundle.
local UiText = require("./UiText")

local BuyText = {}

export type Currency = "Robux" | "Scrap"
-- Such as "BUY", "1,600" and Scrap.
export type Offer = { words: string, price: string, currency: Currency }

-- The small word after a crate's price in Scrap, where its price in Robux follows.
BuyText.SMALL_SCRAP = ' <font size="11">SCRAP</font>'
-- Roblox's own letter for the Robux icon.
BuyText.ROBUX = utf8.char(0xE002)

-- Takes apart a text such as "BUY FOR 1,600 SCRAP". Nothing if it has no price in it, such as "COMING SOON".
function BuyText.read(text: string): Offer?
	local hasIcon = string.find(text, BuyText.ROBUX, 1, true) ~= nil
	local plain = if hasIcon then string.gsub(text, BuyText.ROBUX, "") else text
	-- The price is the last number: a part's name or a count can have one too.
	local from, to = 0, 0
	local at = 1
	while at <= #plain do
		local first, last = string.find(plain, "%d[%d,]*", at)
		if not first or not last then
			break
		end
		from, to = first, last
		at = last + 1
	end
	if to == 0 then
		return nil
	end
	local unit = string.upper(string.sub(plain, to + 1))
	local currency: Currency
	if hasIcon or string.find(unit, "ROBUX", 1, true) then
		currency = "Robux"
	elseif string.find(unit, "SCRAP", 1, true) then
		currency = "Scrap"
	else
		return nil
	end
	local words = string.gsub(string.sub(plain, 1, from - 1), "%s+$", "")
	words = string.gsub(words, "%s+[Ff][Oo][Rr]$", "")
	return { words = words, price = string.sub(plain, from, to), currency = currency }
end

-- What a crate's card says it costs, and whether that is a price. `canBuy` is false where Roblox restricts paid random
-- items, and nothing while Roblox hasn't answered. Those players never see a price, because the shop would refuse them.
-- A crate that sells both ways says both, so a player who doesn't pay sees what it costs in Scrap. The two hex colors
-- are for that case, where one color for the whole line can't say that only the Scrap is too little.
function BuyText.crate(
	scrap: number?,
	robux: number?,
	canBuy: boolean?,
	scrapHex: string?,
	robuxHex: string?
): (string, boolean)
	if canBuy == nil then
		return "CHECKING", false
	elseif not canBuy then
		return "NOT FOR SALE", false
	elseif scrap and robux then
		-- The word is small so both fit on a phone's card.
		local first = UiText.number(scrap) .. BuyText.SMALL_SCRAP
		local second = `{BuyText.ROBUX} {UiText.number(robux)}`
		first = if scrapHex then UiText.colored(first, scrapHex) else first
		second = if robuxHex then UiText.colored(second, robuxHex) else second
		return `{first}  {second}`, true
	elseif robux then
		return `{UiText.number(robux)} ROBUX`, true
	elseif scrap then
		return `{UiText.number(scrap)} SCRAP`, true
	end
	return "COMING SOON", false
end

-- What a crate's page says after a try to buy it for Scrap. `short` is how much Scrap was missing, or 0 or less.
function BuyText.crateBought(name: string, bought: boolean, short: number): string
	if bought then
		return `You bought a {name}.`
	elseif short > 0 then
		return `Not bought. You need {UiText.number(short)} more Scrap.`
	end
	return "Not bought. Try again in a moment."
end

-- What a crate's page says when crates arrive that were paid for in Roblox's own window.
function BuyText.cratesCame(name: string, count: number): string
	return if count == 1 then BuyText.crateBought(name, true, 0) else `You bought {count} crates.`
end

-- How much cheaper each one is in a bundle than alone, in whole percent. 0 if it saves nothing.
function BuyText.saving(count: number, price: number, single: number): number
	if count < 1 or single <= 0 then
		return 0
	end
	return math.max(math.round((1 - price / (count * single)) * 100), 0)
end

return BuyText
