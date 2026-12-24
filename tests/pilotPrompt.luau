-- Walking up to another pilot in the hangar shows INTERACT on them, however their body got to this device. With
-- streaming on, a far body's parts come late, leave and come back. Runs the real src/client/PlayerMenu.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local function signal()
	local list = {}
	return {
		Connect = function(_, run)
			table.insert(list, run)
			return { Disconnect = function() end }
		end,
		fire = function(...)
			for _, run in table.clone(list) do
				coroutine.wrap(run)(...)
			end
		end,
	}
end

-- A body as this device sees it: its root is nil while that part isn't streamed in.
local function makeBody(): any
	local body: any = {}
	function body.FindFirstChild(_, name: string)
		return if name == "HumanoidRootPart" then body.root else nil
	end
	-- The part isn't there, so the wait runs out.
	body.WaitForChild = body.FindFirstChild
	return body
end
local function makeRoot(): any
	return {
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
	}
end

local function makePlayer(userId: number, body: any): any
	return {
		UserId = userId,
		DisplayName = `Pilot {userId}`,
		Parent = true,
		Character = body,
		CharacterAdded = signal(),
		IsFriendsWithAsync = function()
			return false
		end,
		GetAttribute = function() end,
	}
end

local me = makePlayer(1, makeBody())
me.Character.root = makeRoot()
-- Already in the server, at a dock so far away that nothing of their body is here.
local far = makePlayer(2, makeBody())
local all = { me, far }
local Players = {
	LocalPlayer = me,
	PlayerAdded = signal(),
	PlayerRemoving = signal(),
	GetPlayers = function()
		return table.clone(all)
	end,
}
local anything = {
	InputBegan = signal(),
	WaitForChild = function()
		return {}
	end,
}

local prompts: { any } = {}
local modules: { [string]: any } = {
	StatsLink = { canOpen = true },
	Tablet = {
		isOpen = function()
			return false
		end,
	},
	HangarMenu = {
		isOpen = function()
			return false
		end,
	},
	Wheel = {
		create = function()
			return { hide = function() end }
		end,
	},
}
local PlayerMenu = luau.load(fs.readFile("src/client/PlayerMenu.luau"), {
	debugName = "PlayerMenu",
	environment = {
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			},
		},
		require = function(name: string)
			return modules[name] or {}
		end,
		game = {
			GetService = function(_, name: string)
				return if name == "Players" then Players else anything
			end,
		},
		Enum = setmetatable({}, {
			__index = function()
				return setmetatable({}, {
					__index = function(_, name)
						return { Name = name }
					end,
				})
			end,
		}),
		Instance = {
			new = function()
				local prompt: any = { PromptShown = signal(), PromptHidden = signal(), Triggered = signal() }
				function prompt.Destroy()
					prompt.gone, prompt.Parent = true, nil
				end
				table.insert(prompts, prompt)
				return prompt
			end,
		},
		task = {
			spawn = function(run, ...)
				coroutine.wrap(run)(...)
			end,
			wait = function()
				coroutine.yield()
			end,
		},
	},
})()

local menu = coroutine.create(PlayerMenu.start)
-- A minute of the menu's looks, five in each second.
local function play()
	for _ = 1, 300 do
		local ok, problem = coroutine.resume(menu)
		assert(ok, problem)
	end
end

-- The prompts a player walking up to this body would get.
local function on(body: any): number
	local count = 0
	for _, prompt in prompts do
		if body.root and prompt.Parent == body.root and prompt.Enabled then
			count += 1
		end
	end
	return count
end

play()
far.Character.root = makeRoot()
play()
assert(on(far.Character) == 1, "no INTERACT on a pilot whose body streamed in after half a minute")

-- They walk away until their body streams out, and come back with the same parts or with new ones.
local root = far.Character.root
far.Character.root = nil
play()
far.Character.root = root
play()
assert(on(far.Character) == 1, "no INTERACT, or two, on a body that streamed out and back")
far.Character.root = makeRoot()
play()
assert(on(far.Character) == 1, "no INTERACT on a body that came back as a new part")

-- They respawn far away, and their new body arrives much later.
far.Character = makeBody()
far.CharacterAdded.fire(far.Character)
play()
far.Character.root = makeRoot()
play()
assert(on(far.Character) == 1, "no INTERACT on a pilot who respawned far away")

-- Someone joins, then leaves.
local late = makePlayer(3, nil)
table.insert(all, late)
Players.PlayerAdded.fire(late)
play()
late.Character = makeBody()
late.CharacterAdded.fire(late.Character)
late.Character.root = makeRoot()
play()
assert(on(late.Character) == 1, "no INTERACT on a player who joined")
table.remove(all)
late.Parent = nil
Players.PlayerRemoving.fire(late)
play()
assert(on(late.Character) == 0, "INTERACT stays on a player who left")

assert(on(me.Character) == 0, "a player can interact with themselves")

print("ok: INTERACT on every pilot whose body is here")
