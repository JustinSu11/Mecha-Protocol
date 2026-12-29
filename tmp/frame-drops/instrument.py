"""Copies src into <out> with every client event, render step and waiting loop timed by module. A test copy only.
usage: python3 instrument.py <repo>/src <out>/src"""
import pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).parent
src, out = map(pathlib.Path, sys.argv[1:3])
shutil.copytree(src, out, dirs_exist_ok=True)
shutil.copy(HERE / "FrameLog.luau", out / "shared/FrameLog.luau")
SKIP = re.compile(r'--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`', re.S)


def blank(text):
    return SKIP.sub(lambda m: re.sub(r"[^\n]", "~", m.group()), text)


def last_argument(code, start):
    """From just inside a call: where its last argument starts, and where the call closes."""
    depth, first, at = 0, start, start
    while True:
        c = code[at]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                return first, at
            depth -= 1
        at += 1


def third(code, start, end):
    depth, commas = 0, 0
    for at in range(start, end):
        c = code[at]
        depth += (c in "([{") - (c in ")]}")
        if c == "," and depth == 0:
            commas += 1
            if commas == 2:
                return at + 1
    raise ValueError("BindToRenderStep without a function")


count = 0
for file in sorted((out / "client").rglob("*.luau")):
    text = file.read_text()
    code, name, edits = blank(text), file.stem.split(".")[0], []
    for call in re.finditer(r":(Connect|BindToRenderStep)\(", code):
        start, end = last_argument(code, call.end())
        if call[1] == "BindToRenderStep":
            start = third(code, start, end)
        # Before an argument's own newline, or a trailing comma.
        while code[end - 1] in " \t\n,":
            end -= 1
        edits += [(start, f'_G.FrameLog.wrap("{name}", '), (end, ")")]
    for wait in re.finditer(r"\btask\.wait\(", code):
        edits.append((wait.start(), None))
    for at, new in sorted(edits, key=lambda e: e[0], reverse=True):
        if new is None:
            rest = text[at + len("task.wait("):]
            text = text[:at] + f'_G.FrameLog.wait("{name}"' + ("" if rest.startswith(")") else ", ") + rest
        else:
            text = text[:at] + new + text[at:]
        count += 1
    if edits:
        head = 'if not _G.FrameLog then _G.FrameLog = (require :: any)(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("FrameLog")) end '
        first = text.index("\n") + 1 if text.startswith("--!") else 0
        text = text[:first] + head + text[first:]
    file.write_text(text)


def patch(file, old, new):
    text = (out / file).read_text()
    assert text.count(old) == 1, f"{file} has this {text.count(old)} times: {old}"
    (out / file).write_text(text.replace(old, new))


# The test walks the mech, and nobody can hurt it.
patch("client/Pilot.luau", "MechDrive.step(mech, direction, seconds, aimed,", "MechDrive.step(mech, _G.FrameLog.way(direction), seconds, _G.FrameLog.way(aimed),")
head = "function MechHealth.mayHurt(attacker: Model, victim: Model): boolean\n"
patch("server/MechHealth.luau", head, head + '\tif game:GetService("Players"):GetPlayerByUserId(tonumber(victim.Name) or 0) then\n\t\treturn false\n\tend\n')
cover = out / "client/GroundCover.luau"
text = cover.read_text()
assert text.count("Rules.AT_ONCE") == 3 and text.count("os.clock() + LOOK_TIME") == 1
text = text.replace("Rules.AT_ONCE", "_G.FrameLog.atOnce(Rules.AT_ONCE)").replace("os.clock() + LOOK_TIME", "os.clock() + _G.FrameLog.lookTime(LOOK_TIME)")
cover.write_text(text)
print(count, "places timed")
