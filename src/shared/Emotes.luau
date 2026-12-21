--!strict
-- What a pilot can do on the emote wheel, in the order it starts with. Every player has all of them for free. The
-- moves are the ones Roblox gives every avatar.
local Emotes = {}

export type Emote = {
	id: string,
	label: string,
	-- A few words for the middle of the wheel.
	note: string?,
	-- Roblox's animation. Squad up has none: the pilot raises an arm, see Emotes.RAISE.
	animation: string?,
	-- Goes on until the pilot moves.
	loops: boolean,
}

-- The emote that shows a pilot looks for a squad.
Emotes.SQUAD_UP = "SquadUp"
-- How far its arm swings up from hanging down, out to the side, in radians.
Emotes.RAISE = math.rad(160)

Emotes.list = {
	{ id = "SquadUp", label = "Squad up", note = "Find squadmates", loops = true },
	{ id = "Wave", label = "Wave", animation = "rbxassetid://507770239", loops = false },
	{ id = "Point", label = "Point", animation = "rbxassetid://507770453", loops = false },
	{ id = "Cheer", label = "Cheer", animation = "rbxassetid://507770677", loops = false },
	{ id = "Laugh", label = "Laugh", animation = "rbxassetid://507770818", loops = false },
	{ id = "Dance", label = "Dance", animation = "rbxassetid://507771019", loops = true },
	{ id = "Groove", label = "Groove", animation = "rbxassetid://507776043", loops = true },
	{ id = "Shuffle", label = "Shuffle", animation = "rbxassetid://507777268", loops = true },
} :: { Emote }

return Emotes
