-- The one check command: `lune run check`. CI runs exactly this.
local fs = require("@lune/fs")
local net = require("@lune/net")
local process = require("@lune/process")

local remoteBoundary = require("./remoteBoundary")

-- Keep this tag equal to the luau-lsp version in rokit.toml.
local TYPES_VERSION = "1.71.0"
local TYPES_PATH = `.cache/globalTypes-{TYPES_VERSION}.d.luau`
local TYPES_URL =
	`https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/{TYPES_VERSION}/scripts/globalTypes.None.d.luau`

local function run(name: string, program: string, args: { string })
	print(`\n== {name}`)
	local result = process.exec(program, args, { stdio = "inherit" })
	if not result.ok then
		print(`\nFAILED: {name}`)
		process.exit(1)
	end
end

local function ensureDir(path: string)
	if not fs.isDir(path) then
		fs.writeDir(path)
	end
end

local function luauFiles(dir: string, found: { string }): { string }
	for _, name in fs.readDir(dir) do
		local path = `{dir}/{name}`
		if fs.isDir(path) then
			luauFiles(path, found)
		elseif string.match(name, "%.luau?$") then
			table.insert(found, path)
		end
	end
	return found
end

ensureDir(".cache")
ensureDir("build")
ensureDir("proof")

if not fs.isFile(TYPES_PATH) then
	local response = net.request(TYPES_URL)
	assert(response.ok, `Could not download Roblox types: HTTP {response.statusCode}`)
	fs.writeFile(TYPES_PATH, response.body)
end

run("Sourcemap", "rojo", { "sourcemap", "default.project.json", "--output", "sourcemap.json" })
run("Type check", "luau-lsp", {
	"analyze",
	"--platform=roblox",
	"--sourcemap=sourcemap.json",
	`--definitions:@roblox={TYPES_PATH}`,
	"src",
})
run("Format", "stylua", { "--check", "src", "tests", ".lune" })
run("Lint", "selene", { "src" })

print("\n== Remote boundary")
local violations = {}
for _, path in luauFiles("src", {}) do
	for _, violation in remoteBoundary.findViolations(path, fs.readFile(path)) do
		table.insert(violations, violation)
	end
end
if #violations > 0 then
	print(table.concat(violations, "\n"))
	print("\nFAILED: Remote boundary")
	process.exit(1)
end

run("Handoff", "lune", { "run", "handoff" })
run("Build", "rojo", { "build", "default.project.json", "--output", "build/Mecha-Protocol.rbxl" })
for _, path in luauFiles("tests", {}) do
	run(`Test {path}`, "lune", { "run", path })
end

print("\nAll checks passed.")
