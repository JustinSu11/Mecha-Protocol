--!strict
-- When the airlock windows may clear on a player's device after the arena changed.
local Thaw = {}

-- The new arena counts as there once no piece of it has arrived for this long, in seconds.
Thaw.QUIET = 0.5
-- A slow connection never keeps the windows frosted for longer than this, in seconds.
Thaw.LONGEST = 3

-- `waited` is the time since the server cleared the windows, and `quiet` the time since the last piece arrived.
function Thaw.isOver(waited: number, quiet: number): boolean
	return quiet >= Thaw.QUIET or waited >= Thaw.LONGEST
end

return Thaw
