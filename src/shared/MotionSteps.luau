--!strict
-- When each step of a shop animation is due: once while a page opens, and then again in every wave. OfferMotion plays it.
local MotionSteps = {}

-- `at` is in seconds after the page opened, or after a wave began.
export type Step = { at: number, run: () -> () }
export type Plan = { opening: { Step }, wave: { Step } }

-- One wave every `WAVE` seconds. The first one starts this long after the page opened.
MotionSteps.WAVE, MotionSteps.WAVE_AT = 4, 2.4

-- The steps from `before` up to, but not at, `now`, both in seconds after the page opened.
function MotionSteps.due(plan: Plan, before: number, now: number): { Step }
	local due: { Step } = {}
	for _, step in plan.opening do
		if step.at >= before and step.at < now then
			table.insert(due, step)
		end
	end
	for _, step in plan.wave do
		local first = MotionSteps.WAVE_AT + step.at
		local waves = math.max(0, math.ceil((before - first) / MotionSteps.WAVE))
		if first + waves * MotionSteps.WAVE < now then
			table.insert(due, step)
		end
	end
	return due
end

-- What share of something can be seen in a window that scrolls. All of it if it fills the window.
function MotionSteps.seen(top: number, height: number, windowTop: number, windowHeight: number): number
	local visible = math.min(top + height, windowTop + windowHeight) - math.max(top, windowTop)
	return math.clamp(visible / math.max(math.min(height, windowHeight), 1), 0, 1)
end

return MotionSteps
