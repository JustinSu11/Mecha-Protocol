--!strict
-- Every image the screens show, by name, as a Roblox asset id. AGENTS.md "Screens": the art comes out of the design
-- as images, and their ids live only here. An empty id isn't uploaded or approved yet, and the screen shows its plain
-- coded look in its place. The source pictures are in docs/screens/icons.
local UiImages = {}

UiImages.icons = {
	-- The buttons at the left edge of the screen, by the text on them.
	DAILY = "136303997999181",
	TRAVEL = "129564427529022",
	ACHIEVEMENTS = "79890437113676",
	SHOP = "88758369250753",
	INVENTORY = "72521299383507",
	OUTFIT = "133036897366970",
	INVITE = "76454720394100",
	CLAN = "125032994008752",
	LEADERBOARD = "104490457231535",
	["LEAVE MECH (X)"] = "98393607494297",
	SETTINGS = "86646339407904",
	FEEDBACK = "94472237791186",
	-- The slices of the wheel on a pilot nearby, from the wheel-*.png pictures.
	Invite = "129576666509579",
	Stats = "82336272741141",
	Friend = "99314856389532",
	Clan = "80248405064680",
	Block = "112187854252882",
	-- What players earn, in its own colors: Scrap, which also stands in front of a price, a handful and a heap of it for
	-- rewards, and XP. models/icons/icons.py draws them.
	Scrap = "133163246073108",
	ScrapPile = "136739099985334",
	ScrapHeap = "137545903199588",
	Xp = "80367721255022",
	-- The kinds of parts in the builder, white for tinting.
	KindAll = "97800055905516",
	KindWeapons = "122504120882992",
	KindMovement = "74615994593301",
	KindStructure = "95898136438173",
	KindUtility = "96810522309427",
	-- The border of every tenth level, by its grade in Borders.luau, with a dark middle for the number.
	Border1 = "115975713593525",
	Border2 = "94946965012798",
	Border3 = "130898751606543",
	Border4 = "132643545255164",
	Border5 = "110276595915261",
	Border6 = "71881480570079",
	Border7 = "72685948878698",
	Border8 = "83548661535798",
	Border9 = "96151054264481",
	Border10 = "71826577213936",
	Border11 = "73951601766585",
	Border12 = "85108859467254",
	-- One star for each ten levels after 120.
	Star = "94369511766202",
	-- The loading screen's picture of each arena map, by its id in Maps.luau.
	ArenaMechyard = "",
	ArenaDryDock = "82140003870509",
	ArenaGlacier = "",
	ArenaCrevasse = "",
	ArenaFairground = "",
	ArenaWatchHill = "",
	ArenaCaldera = "",
	ArenaSlagWorks = "",
	-- The same for joining the game and for the way back from a match.
	LoadingJoin = "87052544327641",
	LoadingHome = "78316733971931",
	-- White masks for tinting. Use a horizontal slice at x=16..240 and the full 128 height.
	BuyPlate = "113476064234255",
	-- Rays behind a thing for sale. They reach to the edge of the square and fade there.
	OfferRays = "97816051728779",
} :: { [string]: string }

-- The image of `name`, ready for an ImageLabel, or nothing while it isn't uploaded.
function UiImages.icon(name: string): string?
	local id = UiImages.icons[name]
	return if id and id ~= "" then `rbxassetid://{id}` else nil
end

-- A reward of this much Scrap shows a heap instead of a handful.
local HEAP = 800

-- The picture of a reward of `amount` Scrap. More of it looks like more.
function UiImages.scrapReward(amount: number): string?
	return UiImages.icon(if amount >= HEAP then "ScrapHeap" else "ScrapPile")
end

return UiImages
