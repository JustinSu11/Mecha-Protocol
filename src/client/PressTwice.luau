--!strict
-- Something that can't be undone, such as selling a part, asks for a second press on the same button. No window opens.
local PressTwice = {}

-- How long the button waits for the second press, in seconds. A press that comes sooner than QUICKEST is the same
-- impatient tap, not an answer.
PressTwice.SECONDS = 4
local QUICKEST = 0.35

export type Ask = {
	-- Whether the button waits for its second press about this thing.
	isAsked: (about: string?) -> boolean,
	-- Call on every press. Returns true on the second one.
	press: (about: string) -> boolean,
}

function PressTwice.create(): Ask
	local asked: string? = nil
	local since = 0
	local function isAsked(about: string?): boolean
		return about ~= nil and asked == about and os.clock() - since < PressTwice.SECONDS
	end
	return {
		isAsked = isAsked,
		press = function(about: string): boolean
			if not isAsked(about) then
				asked, since = about, os.clock()
				return false
			elseif os.clock() - since < QUICKEST then
				return false
			end
			asked = nil
			return true
		end,
	}
end

return PressTwice
