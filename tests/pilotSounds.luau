--!strict
-- What only the pilot hears about their own mech in a fight. The game's own code runs here on stand-ins for Roblox's
-- objects, with its real trigger, crosshair and weapon energy.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GameSound = require("../src/shared/GameSound")

local function nothing() end
-- Anything that only has to take what the code does with it.
local silent: any
silent = setmetatable({}, {
	__index = function()
		return silent
	end,
	__call = function()
		return silent
	end,
})
local function signal(): any
	local runs: { [any]: true } = {}
	return {
		Connect = function(_, run)
			runs[run] = true
			return {
				Disconnect = function()
					runs[run] = nil
				end,
			}
		end,
		fire = function(...)
			for run in table.clone(runs) do
				run(...)
			end
		end,
	}
end

local now = 1000
local workspace: any = {}
local mechs: { [string]: any } = {}
local function block(id: string, index: number): any
	return {
		Name = id,
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
		GetAttribute = function(_, key: string)
			return if key == "Index" then index else nil
		end,
	}
end
local function newMech(name: string, parts: { string }, attributes: { [string]: any }): any
	local mech: any = {
		Name = name,
		Parent = workspace,
		blocks = {},
		values = attributes,
		ChildAdded = signal(),
		ChildRemoved = signal(),
		AncestryChanged = signal(),
	}
	function mech.IsA(_, class: string)
		return class == "Model"
	end
	function mech.GetChildren()
		return table.clone(mech.blocks)
	end
	function mech.GetAttribute(_, key: string)
		return mech.values[key]
	end
	function mech.GetAttributeChangedSignal()
		return signal()
	end
	for index, id in parts do
		table.insert(mech.blocks, block(id, index))
	end
	mechs[name] = mech
	return mech
end
-- Takes a part off a mech. It lies loose in the world unless it went with its mech.
local function takeOff(mech: any, id: string, parent: any)
	for index, part in mech.blocks do
		if part.Name == id then
			table.remove(mech.blocks, index)
			part.Parent = parent
			mech.ChildRemoved.fire(part)
			return
		end
	end
	error(`{id} isn't on the mech`)
end
workspace.FindFirstChild = nothing
workspace.WaitForChild = function()
	return {
		FindFirstChild = function(_, name: string)
			return mechs[name]
		end,
	}
end
workspace.GetServerTimeNow = function()
	return now
end

local heard: { string } = {}
local frame, tags = signal(), signal()
local press: (string, any) -> () = nothing
local remote = {
	IsA = function()
		return true
	end,
	FireServer = nothing,
	OnClientEvent = tags,
}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 7 } },
	RunService = { PreRender = frame },
}
local loaded: { [string]: any } = {
	["src/client/GameSounds"] = {
		play = function(name: string)
			assert(GameSound.list[name] and not GameSound.list[name].farthest, `{name} isn't only for this player`)
			table.insert(heard, name)
			return true
		end,
	},
	["src/client/TouchButtons"] = {
		bind = function(_, _, _, run)
			press = run
		end,
		unbind = nothing,
	},
}
-- The real modules this is about. The rest of the client's are stand-ins.
local REAL = { PilotSounds = true, Trigger = true, Crosshair = true, Carried = true, WorkingParts = true }
local function folder(path: string): any
	return {
		WaitForChild = function(_, name: string)
			if name == "Shared" then
				return folder("src/shared")
			end
			return if path == "" then remote else { path = `{path}/{name}`, name = name }
		end,
	}
end
services.ReplicatedStorage = folder("")
local function load(path: string, name: string): any
	if loaded[path] == nil and string.find(path, "src/client", 1, true) and not REAL[name] then
		loaded[path] = silent
	end
	if loaded[path] == nil then
		local environment: { [string]: any } = {
			game = {
				GetService = function(_, service: string)
					return services[service] or silent
				end,
			},
			script = { Parent = folder("src/client") },
			workspace = workspace,
			require = function(module: any)
				local id = if type(module) == "string" then string.sub(module, 3) else module.name
				return load(if type(module) == "string" then `src/shared/{id}` else module.path, id)
			end,
			-- What waits goes on only when the test says so, which is never.
			task = { spawn = nothing, wait = nothing },
		}
		for _, class in { "Vector3", "Vector2", "Color3", "UDim2", "UDim", "Enum", "CFrame" } do
			environment[class] = (roblox :: any)[class]
		end
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end

load("src/client/PilotSounds", "PilotSounds").start()
local Trigger = load("src/client/Trigger", "Trigger")
-- What is heard in the next pictures, in order.
local function hear(pictures: number?): string
	for _ = 1, pictures or 1 do
		now += 1 / 60
		frame.fire(1 / 60)
	end
	local all = table.concat(heard, " ")
	table.clear(heard)
	return all
end
local function expect(wanted: string, why: string, pictures: number?)
	local got = hear(pictures)
	assert(got == wanted, `{why}: heard "{got}" instead of "{wanted}"`)
end

-- Nothing is heard before the fight, or from what already was when the mech joins it.
local own = newMech("7", { "JunkCannon", "JunkMachineGun", "JunkBlink", "JunkFrame", "JunkFrame", "JunkFrame" }, {
	Hits = 3,
	BoostLeft = 0,
	AbilityReadyAt = now - 1,
})
expect("", "A mech in the hangar")
own.values.Hits = 4
own.values.Armed = true
expect("", "A mech that joins the fight", 5)
own.values.BoostLeft = 1

-- Every hit counts, also one that breaks nothing or that the shield takes. The gap in GameSound keeps it at 6 a second.
own.values.Hits += 1
expect("HitSelf", "A hit", 3)
own.values.Hits += 5
expect("HitSelf", "Five hits in one picture", 3)
local gap = GameSound.list.HitSelf.gap
assert(gap and gap > 0.15 and 1 / gap < 6.5, "The hits on the own mech are heard more than 6 times a second")

-- A part that breaks off is heard once, and one that went with its mech isn't.
takeOff(own, "JunkFrame", workspace)
expect("PartLost", "A part that broke off", 3)
takeOff(own, "JunkFrame", nil)
expect("", "A part that is gone")
-- Someone else's mech is their own business.
local other = newMech("8", { "JunkFrame" }, { Armed = true, Hits = 0 })
hear()
other.values.Hits = 1
takeOff(other, "JunkFrame", workspace)
expect("", "Another mech")

-- The boost runs out once, however long the key is held after that. Then it fills and can run out again.
for _, left in { 0.5, 0.01 } do
	own.values.BoostLeft = left
	expect("", "Some boost is left")
end
own.values.BoostLeft = 0
expect("BoostEmpty", "The boost ran out", 60)
own.values.BoostLeft = 0.2
expect("", "The boost fills")
own.values.BoostLeft = 0
expect("BoostEmpty", "The boost ran out again")
own.values.BoostLeft = 1

-- The ability is ready again once its time is over.
own.values.AbilityReadyAt = now + 2
expect("", "The ability was just used", 60)
expect("AbilityReady", "The ability came back", 120)
expect("", "The ability has been ready for a while", 60)

-- Holding the trigger clicks while the pool can't pay for one shot of the guns that fire now.
Trigger.arm(own)
local function hold(isHeld: boolean)
	press("Fire", if isHeld then roblox.Enum.UserInputState.Begin else roblox.Enum.UserInputState.End)
end
own.values.Kinds, own.values.Weapon = "Cannon MachineGun", "Cannon"
hold(true)
expect("", "The trigger is held with a full pool")
own.values.EnergyLeft, own.values.EnergySpentAt = 5, now
assert(string.find(hear(), "EnergyEmpty"), "No click with too little for a cannon's shot")
own.values.Weapon = "MachineGun"
expect("", "The same is enough for a machine gun")
own.values.Weapon = "Cannon"
own.values.JammedUntil = now + 1
expect("", "Jammed guns don't fire for another reason", 10)
own.values.JammedUntil = nil
press("Fire", roblox.Enum.UserInputState.Change)
assert(string.find(hear(), "EnergyEmpty"), "A finger that moves a little still holds the button")
hold(false)
expect("", "The trigger was let go")
now += 5
hold(true)
expect("", "The pool filled again")
own.values.EnergyLeft, own.values.EnergySpentAt = 0, now
takeOff(own, "JunkCannon", nil)
takeOff(own, "JunkMachineGun", nil)
expect("", "A mech without a gun")
hold(false)
local click = GameSound.list.EnergyEmpty
assert(click.gap == 0.5 and click.most == 1, "The click comes at most twice a second")

-- The squad spotted an enemy: once, until it was forgotten. Friends always have a tag.
local function tell(ids: { [string]: boolean })
	local list = {}
	for id, isFriend in ids do
		table.insert(list, { id = id, isFriend = isFriend })
	end
	tags.fire(list)
end
tell({ Ally = true })
expect("", "A friend's tag")
tell({ Ally = true, Foe = false })
expect("Spotted", "The first enemy")
tell({ Foe = false })
expect("", "An enemy that is still spotted")
tell({ Foe = false, Other = false, Third = false })
expect("Spotted", "Two more at once")
tell({})
tell({ Foe = false })
expect("Spotted", "An enemy that is spotted again")

-- The end of the mech has sounds of its own, so what happened to it last isn't heard on top.
own.values.AbilityReadyAt, own.values.BoostLeft = now + 1, 0.5
hear()
own.values.Hits += 1
takeOff(own, "JunkFrame", workspace)
mechs["7"] = nil
expect("", "The mech exploded", 90)
tell({ Foe = false, Late = false })
expect("", "Whoever watches the fight from a seat")

-- The next mech starts fresh. Without its ability's part, nothing gets ready.
own = newMech("7", { "JunkCannon", "JunkBlink" }, { Armed = true, AbilityReadyAt = now + 1 })
expect("", "The next mech")
takeOff(own, "JunkBlink", workspace)
expect("PartLost", "It lost its blink", 90)
print("ok: the pilot hears hits, lost parts, empty pools, a ready ability and spotted enemies, each once")
