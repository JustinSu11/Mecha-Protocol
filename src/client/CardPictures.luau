--!strict
-- Builds the 3D pictures of the cards in a scrolling list: a few each frame, and only for the cards in view and one
-- screen further. Building all of them at once froze the game. And every picture downloads its meshes, so with all of a
-- big list on the way at the same time, the cards in view stayed empty for up to 20 seconds. So the next screen's
-- pictures wait until every one in view has its meshes.
local RunService = game:GetService("RunService")
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CardPictures = {}

local PER_FRAME = 8

-- `draw` builds the picture of one card and `isWaiting` says whether it still loads. `read` tells how many cards a line
-- has and how far apart the lines are, or nothing once the list is closed. Call what it returns with the listed cards when
-- the list opens or changes.
function CardPictures.create(
	list: ScrollingFrame,
	draw: (id: string) -> (),
	isWaiting: (id: string) -> boolean,
	read: () -> (number?, number?)
): (ids: { string }) -> ()
	local drawn: { [string]: boolean } = {}
	local ids: { string } = {}
	local loop: thread? = nil
	return function(listed: { string })
		ids = listed
		-- One loop draws them all, so a list that grows each frame doesn't draw twice as many in one.
		if loop and coroutine.status(loop) ~= "dead" then
			return
		end
		loop = task.spawn(function()
			while true do
				local columns, line = read()
				if not columns or not line then
					return
				end
				-- The player may scroll or turn their phone at any time, so each frame looks again for what is in view.
				local first = math.floor(list.CanvasPosition.Y / TvScale.now() / line) * columns
				local inView = (math.ceil(TvScale.size(list).Y / line) + 1) * columns
				local made, waits = 0, false
				for at = first + 1, math.min(#ids, first + 2 * inView) do
					if waits and at > first + inView then
						break
					end
					local id = ids[at]
					if not drawn[id] then
						drawn[id] = true
						draw(id)
						made += 1
					end
					waits = waits or at <= first + inView and isWaiting(id)
					if made == PER_FRAME then
						break
					end
				end
				RunService.Heartbeat:Wait()
			end
		end)
	end
end

return CardPictures
