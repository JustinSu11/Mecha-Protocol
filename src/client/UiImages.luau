--!strict
-- Every image the screens show, by name, as a Roblox asset id. AGENTS.md "Screens": the art comes out of the design
-- as images, and their ids live only here. An empty id isn't uploaded or approved yet, and the screen shows its plain
-- coded look in its place. The source pictures are in docs/screens/icons.
local UiImages = {}

UiImages.icons = {
	-- The buttons at the left edge of the screen, by the text on them.
	DAILY = "",
	TRAVEL = "",
	ACHIEVEMENTS = "",
	SHOP = "",
	INVENTORY = "",
	INVITE = "",
	["LEAVE MECH (X)"] = "",
} :: { [string]: string }

-- The image of `name`, ready for an ImageLabel, or nothing while it isn't uploaded.
function UiImages.icon(name: string): string?
	local id = UiImages.icons[name]
	return if id and id ~= "" then `rbxassetid://{id}` else nil
end

return UiImages
