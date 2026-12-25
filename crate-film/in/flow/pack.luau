-- lune run pack.luau <repo> <old data folder> <out.rbxm> : the game's own film with a test kit around it
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local repo, old, out = table.unpack(process.args)
local top = roblox.Instance.new("Folder")
top.Name = "KingpinTest"
local function folder(name, parent)
	local it = roblox.Instance.new("Folder")
	it.Name, it.Parent = name, parent
	return it
end
local data = folder("Data", top)
local LONG = 190000
local function text(name, value)
	local home, index = folder(name, data), 0
	for at = 1, #value, LONG do
		index += 1
		local piece = roblox.Instance.new("StringValue")
		piece.Name, piece.Value, piece.Parent = tostring(index), value:sub(at, at + LONG - 1), home
	end
end
for _, file in fs.readDir(old) do
	local name = file:gsub("%.txt$", "")
	if name == "meshes" or name == "list" or name:find("_") then text(name, fs.readFile(`{old}/{file}`)) end
end
local texts = repo .. "/src/shared/KingpinFilm/"
for _, name in { "Pieces", "Plates", "Heads", "Digits" } do text(name, fs.readFile(`{texts}{name}.txt`)) end
text("Tracks", fs.readFile(texts .. "Tracks1.txt") .. fs.readFile(texts .. "Tracks2.txt"))
local function module(name, parent, source)
	local it = roblox.Instance.new("ModuleScript")
	it.Name, it.Source, it.Parent = name, source, parent
end
local shared, client = folder("Shared", top), folder("Client", top)
for _, name in { "FilmTracks", "FilmPlace", "IndoorLight", "TextPx", "TvFit" } do module(name, shared, fs.readFile(`{repo}/src/shared/{name}.luau`)) end
local count = 0
for _, file in fs.readDir(repo .. "/src/client") do
	local name = file:match("^(Film%w+)%.luau$") or file:match("^(Kingpin%w+)%.luau$") or file:match("^(TvScale)%.luau$")
	if name and name ~= "KingpinKit" then
		local source = fs.readFile(`{repo}/src/client/{file}`):gsub('ReplicatedStorage:WaitForChild%("Shared"%)', 'script.Parent.Parent:WaitForChild("Shared")')
		module(name, client, source)
		count += 1
	end
end
for _, name in { "make", "study", "run" } do module(name, top, fs.readFile(name .. ".luau")) end
fs.writeFile(out, roblox.serializeModel({ top }))
print("wrote", out, count, "modules of the game")
