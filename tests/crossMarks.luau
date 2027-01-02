-- The ✕ in the builder's checks showed as an empty box in Studio on 2027-01-01. The screens' fonts don't have it or the
-- other heavy crosses, so a cross on a screen is ×, which they do.
local fs = require("@lune/fs")

local MISSING = { "✕", "✖", "✗", "✘", "❌" }

local found: { string } = {}
local function search(dir: string)
	for _, name in fs.readDir(dir) do
		local path = `{dir}/{name}`
		if fs.isDir(path) then
			search(path)
		else
			for number, line in string.split(fs.readFile(path), "\n") do
				for _, mark in MISSING do
					if string.find(line, mark, 1, true) then
						table.insert(found, `{path}:{number} has {mark}`)
					end
				end
			end
		end
	end
end
search("src")
assert(#found == 0, `A screen shows an empty box for this cross:\n{table.concat(found, "\n")}`)

-- A check in the builder that fails still says so with a cross, for who can't tell the colors apart (docs/DESIGN.md).
assert(
	string.find(fs.readFile("src/client/BuilderUi.luau"), 'if check.ok then "✓" else "×"', 1, true),
	"A failed check in the builder has no cross"
)

print("ok: no screen asks for a cross that its font doesn't have")
