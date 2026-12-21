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

-- The player attribute with the order of their wheel, as ids with a comma between them.
Emotes.ORDER = "EmoteOrder"

-- The emotes in the player's own order, clockwise from the top. An id that no longer exists is left out, and an emote
-- the order doesn't name comes last.
function Emotes.sorted(ids: { string }): { Emote }
	local sorted: { Emote } = {}
	local function add(emote: Emote)
		if not table.find(sorted, emote) then
			table.insert(sorted, emote)
		end
	end
	for _, id in ids do
		for _, emote in Emotes.list do
			if emote.id == id then
				add(emote)
			end
		end
	end
	for _, emote in Emotes.list do
		add(emote)
	end
	return sorted
end

-- The ids with this emote moved to a place on the wheel. The one that was there takes the place it left.
function Emotes.moved(ids: { string }, id: string, place: number): { string }
	local moved: { string } = {}
	for index, emote in Emotes.sorted(ids) do
		moved[index] = emote.id
	end
	local from = table.find(moved, id)
	if from and moved[place] then
		moved[from], moved[place] = moved[place], id
	end
	return moved
end

-- Reads an order a client sent. Nothing unless it names every emote once.
function Emotes.readOrder(raw: unknown): { string }?
	if type(raw) ~= "table" then
		return nil
	end
	local sent = raw :: { [unknown]: unknown }
	local ids: { string } = {}
	for place = 1, #Emotes.list do
		local id = sent[place]
		if type(id) ~= "string" or table.find(ids, id) then
			return nil
		end
		local isKnown = false
		for _, emote in Emotes.list do
			isKnown = isKnown or emote.id == id
		end
		if not isKnown then
			return nil
		end
		ids[place] = id
	end
	return ids
end

return Emotes
