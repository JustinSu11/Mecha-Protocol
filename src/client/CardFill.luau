--!strict
-- Makes the cards of a scrolling list: a first screen of them at once and then a few each frame, and none while the list
-- is closed. Someone who has every part has hundreds of cards, and making them all in one frame stopped the game for a
-- third of a second whenever the builder opened (seen in Studio on 2026-12-24). CardPictures draws what is in them.
local RunService = game:GetService("RunService")

local CardFill = {}

-- About as many as a big screen shows at once.
local FIRST = 30
local PER_FRAME = 12

-- `show` puts the card of `id` on place `at` and says whether it had to be made. `changed` hears after each step how many
-- of the list are there. Call what it returns with the whole list when it opens or changes.
function CardFill.create(
	show: (id: string, at: number) -> boolean,
	isOpen: () -> boolean,
	changed: (count: number) -> ()
): (ids: { string }) -> ()
	local round = 0
	return function(ids: { string })
		round += 1
		local this = round
		local at = 0
		local function step(most: number)
			local made = 0
			while at < #ids and made < most do
				at += 1
				if show(ids[at], at) then
					made += 1
				end
			end
			changed(at)
		end
		if not isOpen() then
			return
		end
		step(FIRST)
		if at == #ids then
			return
		end
		task.spawn(function()
			while at < #ids do
				RunService.Heartbeat:Wait()
				-- A newer list takes over.
				if this ~= round or not isOpen() then
					return
				end
				step(PER_FRAME)
			end
		end)
	end
end

return CardFill
