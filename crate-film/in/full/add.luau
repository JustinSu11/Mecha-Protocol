-- lune run add.luau <play.rbxl> <KingpinTest.rbxm> <new file.rbxl> : puts the film into ReplicatedStorage of a local copy
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local place, film, out = table.unpack(process.args)
assert(not fs.isFile(out), "there already: " .. out)
local game_ = roblox.deserializePlace(fs.readFile(place))
local storage = game_:GetService("ReplicatedStorage")
local old = storage:FindFirstChild("KingpinTest")
if old then old:Destroy() end
roblox.deserializeModel(fs.readFile(film))[1].Parent = storage
fs.writeFile(out, roblox.serializePlace(game_))
print("wrote", out, #storage.KingpinTest.Data:GetChildren(), "texts")
