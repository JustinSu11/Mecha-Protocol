--!strict
-- What the Mechs page of the parts window says about each saved mech, and how big its cards are. Built to frame 06,
-- with a locked card for every slot the player could still buy. See docs/screens/ten/mechs.jpg.
local BuildRules = require("./BuildRules")
local BuildSummary = require("./BuildSummary")
local GridFit = require("./GridFit")
local MechLayout = require("./MechLayout")
local UiText = require("./UiText")

local MechCards = {}

export type Card = {
	power: number,
	-- Its main way to move and its main weapon, then how many parts it has.
	parts: string,
	-- Why it can't fight, or nothing if it can.
	problem: string?,
	-- Whether there is a picture of it: its parts have to hang together.
	canDraw: boolean,
}
export type Fit = {
	small: boolean,
	-- The line above the cards, and the room around them.
	line: number,
	edge: number,
	gap: number,
	-- How many cards stand on one line.
	columns: number,
	card: { w: number, h: number },
}

-- What a locked card says, and what it says when the player hovers or selects it.
MechCards.LOCKED = "LOCKED"
MechCards.LOCKED_HINT = "Buy more slots in the shop"
MechCards.LOCKED_BUTTON = "GO TO THE SHOP"
-- What the shop opens on from a locked card.
MechCards.SHOP = { tab = "Extras", item = "MechSlot" }

-- A window lower than this below its heading gets a phone's sizes, and so does a narrow one.
local SHORT, NARROW = 450, 700
type Sizes = { line: number, edge: number, gap: number, narrowest: number, widest: number, low: number, tall: number }
local BIG: Sizes = { line = 40, edge = 16, gap = 14, narrowest = 230, widest = 300, low = 340, tall = 390 }
local SMALL: Sizes = { line = 30, edge = 8, gap = 6, narrowest = 160, widest = 210, low = 160, tall = 300 }
-- Room for the scroll bar beside the cards.
local BAR = 8

-- "MachineGun" reads as two words.
local function words(job: string): string
	return (string.gsub(job, "(%l)(%u)", "%1 %2"))
end

-- `build` is nothing if this server or device can't read it.
function MechCards.of(build: BuildRules.Build?, owned: { [string]: number }): Card
	if not build or #build == 0 then
		return { power = 0, parts = "No parts", problem = "No parts on it yet", canDraw = false }
	end
	local main: { string } = {}
	for _, kind in { "Movement" :: "Movement", "Weapon" :: "Weapon" } do
		local job = BuildSummary.main(build, kind)
		if job then
			table.insert(main, words(job))
		end
	end
	local count = `{UiText.number(#build)} {if #build == 1 then "part" else "parts"}`
	local loose = MechLayout.problems(build)
	local problem = BuildRules.problems(build, owned)[1] or loose[1]
	return {
		power = BuildRules.power(build),
		parts = if #main > 0 then `{table.concat(main, ", ")}\n{count}` else count,
		problem = problem,
		canDraw = #loose == 0,
	}
end

-- How many locked cards go after the mechs when `across` cards fit on a line: at least one, and enough to fill the
-- last line.
function MechCards.locked(across: number, mechs: number): number
	return across - mechs % across
end

-- `width` and `height` are the room below the window's heading.
function MechCards.fit(width: number, height: number): Fit
	local small = height < SHORT or width < NARROW
	local sizes = if small then SMALL else BIG
	local room = width - 2 * sizes.edge - BAR
	local columns = GridFit.columns(room, sizes.narrowest, sizes.gap)
	return {
		small = small,
		line = sizes.line,
		edge = sizes.edge,
		gap = sizes.gap,
		columns = columns,
		card = {
			w = math.min(GridFit.cell(room, columns, sizes.gap), sizes.widest),
			h = math.clamp(height - sizes.line - 2 * sizes.edge, sizes.low, sizes.tall),
		},
	}
end

return MechCards
