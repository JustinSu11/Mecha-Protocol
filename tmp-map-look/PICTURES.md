# Take the eleven pictures of a map in Studio, before anything gets uploaded

About 8 minutes for each map, plus 5 for the start. A plugin builds the map in the memory of Studio, so nothing is uploaded, and it is gone when the window closes.
Never do this in the shared place (125952188173765), never publish and never save the file. It needs about 17 GB of free memory for several maps in one
window.

1. **Pack the map** after `pack.py` and `pieces.py`, from the root of the repo, with `ARENAS_OUT` set as for those:
   `python3 -W ignore tmp-map-look/kit.py <map> tmp-map-look/first.json.zst MapLook_<map>.rbxmx`, then try it without Studio:
   `lune run tmp-map-look/try.luau MapLook_<map>.rbxmx`. It has to end with `OK`.
2. **A place to build in.** A local copy (`.rbxl`) of a place that has the new arena in it, with `workspace.SoloYard.Arena`. That is the shared place once The
   Mechyard is saved there, downloaded as a copy. Never press Play in it.
3. Put `MapLook_shared.rbxmx` and `MapLook_<map>.rbxmx` into the folder for local plugins and open the copy. Set the attribute `ArenaTrial` of Workspace to true if the
   Output doesn't say `MAPLOOK <name> is there and waits` for both. Set `settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`, and switch "Show Hover
   Over" off.
4. `workspace:SetAttribute("MapLook", "shared build")`, once in each window. Wait for `MAPLOOK OK shared build`, 1 to 5 minutes.
5. `workspace:SetAttribute("MapLook", "<map> build")`. Wait for `MAPLOOK OK` or `MAPLOOK WRONG`, up to 12 minutes. A `WRONG` names what is missing. Fix that and pack again.
6. For each of `air`, `hero`, `place`, `lift0`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for
   `MAPLOOK OK`, one more second, then a picture of the view alone, 1600 x 900, called `<map>-<name>.jpg`. No panels, no selection, no grid. Don't move a camera to
   make a picture prettier.
7. Look at each picture large before a critic does: anything white, black, floating, a checkerboard, a missing piece, a mech in the ground.
8. Close the window without saving, take the plugins out again and put the settings back.

A color can be tried without packing again: `<map> tint <material or piece> <#color>`, such as `dry_dock tint Concrete #a8a297`. `<map> colors` puts them back. The other
commands are at the top of `main.luau`.
