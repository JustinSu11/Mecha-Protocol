# Lists every picture and sound that the code names, as a Studio script that says which ones don't load.
# python3 -I make-loads.py <repo> <out.luau>
import re, sys, pathlib
repo, out = pathlib.Path(sys.argv[1]), sys.argv[2]
SOUNDS = {"SoundFiles.luau", "UiSound.luau"}
USED = SOUNDS | {"FxImages.luau", "UiImages.luau", "PartAuras.luau", "Emotes.luau", "FxMeshes.luau"}
rows, seen = [], set()
for path in sorted((repo / "src").rglob("*.luau")):
    key = ""
    for number, line in enumerate(path.read_text().splitlines(), 1):
        code = line.split("--")[0]
        name = re.match(r"\s*(\w+)\s*=", code)
        if name:
            key = name[1]
        for asset in re.findall(r"(?<!\d)(\d{9,16})(?!\d)", code):
            if asset in seen or path.name not in USED:
                continue
            seen.add(asset)
            kind = "Mesh" if path.name == "FxMeshes.luau" else "Animation" if path.name == "Emotes.luau" else "Sound" if path.name in SOUNDS else "Image"
            rows.append((kind, f"{path.stem}.{key}", asset))
body = "\n".join(f'\t{{ "{k}", "{n}", "{a}" }},' for k, n, a in rows)
pathlib.Path(out).write_text(f'''-- Made by make-loads.py. Asks Roblox for every picture, sound and animation that the code names and prints LOADS lines.
-- Run it in Edit, in the place where the game is. It changes nothing.
local ContentProvider = game:GetService("ContentProvider")
local LIST = {{
{body}
}}
local items: {{ Instance }} = {{}}
local names: {{ [string]: string }} = {{}}
for _, one in LIST do
	local id = "rbxassetid://" .. one[3]
	names[id] = one[1] .. " " .. one[2]
	if one[1] == "Sound" then
		local sound = Instance.new("Sound")
		sound.SoundId = id
		table.insert(items, sound)
	elseif one[1] == "Animation" then
		local animation = Instance.new("Animation")
		animation.AnimationId = id
		table.insert(items, animation)
	elseif one[1] == "Image" then
		local decal = Instance.new("Decal")
		decal.Texture = id
		table.insert(items, decal)
	end
end
local good, heard = 0, {{}}
-- An effect's mesh becomes a part the way the game does it.
for _, one in LIST do
	if one[1] == "Mesh" then
		local id = "rbxassetid://" .. one[3]
		heard[id] = true
		local isThere, made = pcall(function()
			return game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(id))
		end)
		if isThere then
			good += 1
			made:Destroy()
		else
			warn("LOADS NOT", names[id], id, made)
		end
	end
end
ContentProvider:PreloadAsync(items, function(id: string, status: Enum.AssetFetchStatus)
	heard[id] = true
	if status == Enum.AssetFetchStatus.Success then
		good += 1
	else
		warn("LOADS NOT", names[id] or "?", id, status.Name)
	end
end)
for id, name in names do
	if not heard[id] then
		warn("LOADS SILENT", name, id)
	end
end
print("LOADS", good, "of", #LIST, "load in", game.Name)
for _, item in items do
	item:Destroy()
end
''')
print(len(rows), {k: sum(r[0] == k for r in rows) for k in ("Image", "Sound", "Animation", "Mesh")})
