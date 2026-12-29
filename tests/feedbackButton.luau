--!strict
-- Roblox's feedback form opens only when the player presses FEEDBACK, as Justin chose on 2026-12-28. The real
-- src/client/FeedbackButton.luau runs here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local TrackingPlan = require("../src/shared/TrackingPlan")

local onFoot, results, shown = true, false, false
local prompts = 0
local fails = false
local press: () -> () = function() end
local beat: thread? = nil
local tracked: { string } = {}

local modules: { [string]: any } = {
	HangarMenu = {
		edgeButton = function(_, text: string)
			assert(text == "FEEDBACK", "the button has another name")
			return {
				Activated = {
					Connect = function(_, run: () -> ())
						press = run
					end,
				},
			}
		end,
		addEdge = function()
			return function(isWanted: boolean)
				shown = isWanted
			end
		end,
		isOnFoot = function()
			return onFoot
		end,
		showsResults = function()
			return results
		end,
	},
	Track = {
		screen = function(name: string)
			table.insert(tracked, name)
		end,
	},
	TvScale = { fit = function() end },
}
local services: { [string]: any } = {
	Players = { LocalPlayer = {
		WaitForChild = function()
			return {}
		end,
	} },
	SocialService = {
		PromptFeedbackSubmissionAsync = function()
			prompts += 1
			if fails then
				error("not in Studio")
			end
			coroutine.yield()
		end,
	},
}
local FeedbackButton = luau.load(fs.readFile("src/client/FeedbackButton.luau"), {
	debugName = "FeedbackButton",
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			},
		},
		require = function(name: string)
			return modules[name]
		end,
		Instance = {
			new = function()
				return {}
			end,
		},
		task = {
			wait = function()
				beat = coroutine.running()
				coroutine.yield()
			end,
		},
		warn = function() end,
	}, { __index = getfenv() }),
})() :: any

local function resume(run: thread)
	local worked, problem = coroutine.resume(run)
	assert(worked, problem)
end
local function pressed(): thread
	local run = coroutine.create(press)
	resume(run)
	return run
end

resume(coroutine.create(FeedbackButton.start))
assert(shown, "no FEEDBACK button on foot in the hangar")
for _ = 1, 50 do
	resume(assert(beat))
end
assert(prompts == 0, "the form opens by itself")
results = true
resume(assert(beat))
assert(not shown, "FEEDBACK covers the match results")
onFoot, results = false, false
resume(assert(beat))
assert(not shown, "FEEDBACK shows in a mech or a match")

local form = pressed()
assert(prompts == 1, "FEEDBACK doesn't open the form")
pressed()
assert(prompts == 1, "a second press opens a second form over the first")
resume(form)
form = pressed()
assert(prompts == 2, "the form doesn't open again after it closed")
resume(form)
fails = true
pressed()
pressed()
assert(prompts == 4, "FEEDBACK stays dead after Roblox failed to open the form")
for _, name in tracked do
	assert(table.find(TrackingPlan.screens, name), `the server ignores the screen {name}`)
end
assert(#tracked == 4, "the visits aren't counted")
print("ok: the feedback form opens from its button only")
