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
	LEADERBOARD = "",
	["LEAVE MECH (X)"] = "98393607494297",
	SETTINGS = "",
	-- The slices of the wheel on a pilot nearby, from the wheel-*.png pictures.
	Invite = "129576666509579",
	Stats = "82336272741141",
	Friend = "99314856389532",
	Clan = "80248405064680",
	Block = "112187854252882",
	-- The gear in front of a price in Scrap, in its own colors.
	Scrap = "",
	-- The kinds of parts in the builder, white for tinting.
	KindAll = "",
	KindWeapons = "",
	KindMovement = "",
	KindStructure = "",
	KindUtility = "",
	-- The border of every tenth level, by its grade in Borders.luau, with a dark middle for the number.
	Border1 = "",
	Border2 = "",
	Border3 = "",
	Border4 = "",
	Border5 = "",
	Border6 = "",
	Border7 = "",
	Border8 = "",
	Border9 = "",
	Border10 = "",
	Border11 = "",
	Border12 = "",
	-- The loading screen's picture of each arena map, by its id in Maps.luau.
	ArenaMechyard = "",
	ArenaDryDock = "",
	ArenaGlacier = "",
	ArenaCrevasse = "",
	ArenaFairground = "",
	ArenaWatchHill = "",
	ArenaCaldera = "",
	ArenaSlagWorks = "",
	-- White masks for tinting. Use a horizontal slice at x=16..240 and the full 128 height.
	BuyPlate = "113476064234255",
} :: { [string]: string }

-- The image of `name`, ready for an ImageLabel, or nothing while it isn't uploaded.
function UiImages.icon(name: string): string?
	local id = UiImages.icons[name]
	return if id and id ~= "" then `rbxassetid://{id}` else nil
end

return UiImages
