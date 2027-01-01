--!strict
-- The colors of every screen. Justin picked them on 2026-12-24: quiet dark greys, white for what is picked, and one
-- green that only ever means the shop, a deal or buying, so it always stands out. Each color has one job. See "Look of
-- the screens" in docs/DESIGN.md. Written as hex, so a test can check that the text on them can be read.
local ScreenColors = {}

ScreenColors.list = {
	-- The stroke around letters, icons, buttons and cards.
	stroke = "#07080a",
	-- Panels.
	steel = "#24272c",
	-- Cards, rows and strips.
	plate = "#33373e",
	-- The bar across the top of a window.
	base = "#1b1e22",
	-- Behind prices, timers and bars.
	well = "#14161a",
	-- A row or a cell while it is picked. It also gets an edge in `head`.
	picked = "#454a52",
	-- Thin lines, and the lighter ones around buttons.
	line = "#4a4f57",
	raised = "#6d747e",
	-- The top of a card's picture.
	art = "#3a3f47",
	-- A dial that is still filling up, darker than a full one.
	filling = "#949ca7",

	-- Text and icons, and quieter text.
	bone = "#f4f6f8",
	dim = "#c9d0d8",
	-- Headings, timers, counts, and the edge of a picked thing.
	head = "#ffffff",
	-- Text on white and on grade colors, and the edge of letters that float over the world.
	ink = "#10141a",

	-- A picked tab, the main button that costs nothing, and the button the player is on.
	on = "#f4f6f8",
	-- The bars that count up, and good news.
	meter = "#f4f6f8",
	good = "#f4f6f8",
	-- The shop, deals and buying. Nothing else is this green.
	sell = "#3ddc62",
	sellInk = "#08240f",

	-- Warnings. They always come with words.
	warn = "#ffe27a",
	-- Danger, leaving and a failed check, behind white text or as a bar.
	bad = "#e0262b",
	-- Red letters, such as a price the player can't pay yet.
	short = "#ffa3a5",
	scrap = "#ffc93c",
	-- The player's squad and the others, in the table after a match.
	mine = "#2a6594",
	others = "#83303c",
}

local list = ScreenColors.list

-- Each kind of button: its color, its darker bottom edge and its text.
export type Look = { color: string, lip: string, text: string }
local looks: { [string]: Look } = {
	Hot = { color = list.sell, lip = "#14772d", text = list.head },
	Main = { color = list.on, lip = "#aab4bf", text = list.ink },
	-- These three are flat: only a button that does something has the darker edge.
	Picked = { color = list.on, lip = list.on, text = list.ink },
	Plain = { color = "#3d424a", lip = "#3d424a", text = list.bone },
	Off = { color = "#3d424a", lip = "#3d424a", text = "#b4bdc7" },
	Danger = { color = list.bad, lip = "#a3171b", text = list.head },
}
ScreenColors.looks = looks

return ScreenColors
