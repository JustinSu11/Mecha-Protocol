"""Writes a Studio plugin that carries the model jobs inside it: python models/kit/plugin.py <jobs folder> <plugin.rbxmx> [batch]

Use it when Studio can't read the jobs from this computer (the assistant's HTTP list is empty). Write the jobs with
studio.py first, then put the .rbxmx into Studio's plugins folder (%LOCALAPPDATA%\\Roblox\\Plugins on Windows). It runs
models/kit/studio.luau on the jobs inside it:

- In the game's Team Create place it uploads every mesh once, from the account that is signed in, and adds nothing to the
  place. It prints `MESH <model>.<channel> <asset ID>` and keeps the IDs in its settings, so a run that stopped goes on.
- In any place, it does nothing else until Workspace gets the attribute BuildKitModels = true. Then it builds the models
  from the kept IDs, as studio.luau says, and clears the attribute. It never replaces a model it didn't build.

Give a batch name when parts that are in the game already get new models. The IDs are then kept under that name, so it
uploads the new meshes instead of taking the old IDs, and it builds these parts again.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
UPLOAD_PLACE = 125952188173765

GATE = """
local RunService = game:GetService("RunService")
if RunService:IsRunning() then
	return
end

task.defer(function()
	if game.PlaceId == %d then
		if not plugin:GetSetting("MechaModelsUploaded") then
			print("Mecha models: uploading the meshes. Nothing in this place changes.")
			if main(true) == 0 then
				plugin:SetSetting("MechaModelsUploaded", true)
				print("Mecha models: every mesh is uploaded.")
			end
		end
	end
	local function check()
		if workspace:GetAttribute("BuildKitModels") == true then
			workspace:SetAttribute("BuildKitModels", nil)
			main(false)
		end
	end
	workspace:GetAttributeChangedSignal("BuildKitModels"):Connect(check)
	check()
end)
""" % UPLOAD_PLACE


def cdata(text):
    assert "]]>" not in text
    return f"<![CDATA[{text}]]>"


def item(cls, name, source=None, children=""):
    props = f'<string name="Name">{name}</string>'
    if source is not None:
        props += f'<ProtectedString name="Source">{cdata(source)}</ProtectedString>'
    return f'<Item class="{cls}"><Properties>{props}</Properties>{children}</Item>'


def main():
    jobs, out = sys.argv[1:3]
    batch = sys.argv[3] if len(sys.argv) > 3 else ""
    with open(os.path.join(HERE, "studio.luau")) as f:
        body = f.read()
    swaps = {
        "local UPLOAD_ONLY = false": "local UPLOAD_ONLY = uploadOnly",
        "local KNOWN: { [string]: number } = {}": (
            "local KNOWN: { [string]: number } = "
            'game:GetService("HttpService"):JSONDecode(plugin:GetSetting("MechaModelAssets") or "{}")'
        ),
        "local AFTER_JOB: (() -> ())? = nil": (
            "local AFTER_JOB: (() -> ())? = function()\n"
            '\tplugin:SetSetting("MechaModelAssets", game:GetService("HttpService"):JSONEncode(KNOWN))\nend'
        ),
        'local synced = ServerStorage:FindFirstChild("ModelJobs")': "local synced = script.Parent:FindFirstChild(\"Jobs\")",
    }
    if batch:
        with open(os.path.join(jobs, "index.json")) as f:
            names = ", ".join(f'"{name}"' for name in json.load(f))
        swaps["local ONLY: { string }? = nil"] = "local ONLY: { string }? = { %s }" % names
    for old, new in swaps.items():
        assert body.count(old) == 1, old
        body = body.replace(old, new)
    source = "local function main(uploadOnly: boolean): number\n%s\nreturn #failed\nend\n%s" % (body, GATE)
    for key in ("MechaModelAssets", "MechaModelsUploaded"):
        source = source.replace(key, key + batch)
    modules = []
    for file in sorted(os.listdir(jobs)):
        if file.endswith(".json"):
            with open(os.path.join(jobs, file)) as f:
                data = f.read()
            assert "]==]" not in data
            module = 'return game:GetService("HttpService"):JSONDecode([==[%s]==])' % data
            modules.append(item("ModuleScript", file[:-5], module))
    tree = item("Folder", "MechaModelUpload", children=item("Script", "Main", source) + item("Folder", "Jobs", children="".join(modules)))
    with open(out, "w") as f:
        f.write(f'<roblox version="4">{tree}</roblox>')
    print(f"wrote {out} with {len(modules)} jobs")


if __name__ == "__main__":
    main()
