"""The window, against the mocked gfx: Apple's HIG rules checked on every
state, then every tool, menu item, key, the library, drag and drop,
Insert in Project, capture, the keyboard and the text size.

    python3 tests/test_ui.py
"""

import math

import check as C
from check import call, wave, set_wave
from gfx_mock import contrast, hexc, pick, menu_items
from eel import char_value


def ord(c):
    """A key as gfx_getchar gives it: 'a', or several characters as 'del'."""
    return int(char_value(c))

PALETTE = {
    "#FFF200", "#FFF42E", "#D1C600",          # accent, hover, held
    "#A9AFBA", "#C0C6CF", "#8F96A2",          # controls
    "#23272E", "#1A1D23", "#3A404A", "#14171C",
    "#DDE1E7", "#B0B6C0", "#8A919C",
    "#111419", "#1E2228", "#2A2F37", "#1B1F25", "#F2F4F7",
    "#FF9E96", "#6D7581",
}
DISABLED = (0x8A, 0x91, 0x9C)
CTRL = 1          # shift for the Ctrl/Cmd bit in mouse_cap
CMD, SHIFT, ALT = 4, 8, 16


def fresh(w=1040, h=680, mac=False):
    files = {}
    if mac:
        files["/System/Library/CoreServices/SystemVersion.plist"] = dict(nch=0, srate=0, data=[])
    fx = C.load(host={"files": files, "track": 3})
    g = fx.gfx
    g.w, g.h = w, h
    fx.vm["slider6"] = 1     # the fades have a suite of their own (test_look.py)
    g.frame(mouse=(0, 0), cap=0)
    return fx, fx.vm, g


def controls(vm):
    base = int(vm["CTL"])
    out = []
    for i in range(int(vm["ctl_n"])):
        e = [vm.mem[base + 6 * i + k] for k in range(6)]
        out.append(dict(id=int(e[0]), x=e[1], y=e[2], w=e[3], h=e[4], kind=int(e[5])))
    return out


def ctl(vm, cid):
    for c in controls(vm):
        if c["id"] == cid:
            return c
    raise AssertionError(f"control {cid} is not on screen")


def press(g, vm, cid):
    c = ctl(vm, cid)
    g.click((c["x"] + c["w"] / 2, c["y"] + c["h"] / 2))


def hig(fx, what):
    """Apple's HIG, as the family's windows keep it, on the frame just drawn."""
    vm, g = fx.vm, fx.gfx
    S = vm["S"]
    bad = []
    for op in g.ops:
        col = op[-1][:3]
        if hexc(col) not in PALETTE:
            bad.append(hexc(col))
    C.ok(not bad, f"{what}: every colour is the house scheme's {sorted(set(bad))[:5]}")
    low = []
    disabled = [c for c in controls(vm) if c["kind"] == 0]
    for t in g.texts:
        if not t["text"].strip():
            continue
        if t["bg"] is None:
            low.append((t["text"], "off screen"))
            continue
        # Apple exempts disabled text - only a disabled control's label
        if tuple(t["color"]) == DISABLED and any(
                c["x"] - 0.5 <= t["x"] and t["x"] + t["w"] <= c["x"] + c["w"] + 0.5 and
                c["y"] - 0.5 <= t["y"] and t["y"] + t["h"] <= c["y"] + c["h"] + 0.5 for c in disabled):
            continue
        r = contrast(t["color"], t["bg"])
        if r < 7:
            low.append((t["text"][:30], round(r, 2), hexc(t["color"]), hexc(t["bg"])))
    C.ok(not low, f"{what}: every line of text 7:1 on its ground {low[:3]}")
    out = [t["text"][:30] for t in g.texts
           if t["x"] < -0.5 or t["y"] < -0.5 or t["x"] + t["w"] > g.w + 0.5 or t["y"] + t["h"] > g.h + 0.5]
    C.ok(not out, f"{what}: no text runs off the window {out[:3]}")
    cs = controls(vm)
    tall = round(28 * S)
    short = [c["id"] for c in cs if c["h"] < tall - 0.5]
    C.ok(not short, f"{what}: every control {tall} px tall (28 points) {short[:5]}")
    off = [c["id"] for c in cs if c["x"] < 0 or c["y"] < 0 or c["x"] + c["w"] > g.w + 0.5 or c["y"] + c["h"] > g.h + 0.5]
    C.ok(not off, f"{what}: every control inside the window {off[:5]}")
    over = []
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if a["x"] < b["x"] + b["w"] - 0.5 and b["x"] < a["x"] + a["w"] - 0.5 and \
               a["y"] < b["y"] + b["h"] - 0.5 and b["y"] < a["y"] + a["h"] - 0.5:
                over.append((a["id"], b["id"]))
    C.ok(not over, f"{what}: no control overlaps another {over[:3]}")
    # a button's label fits inside it
    narrow = []
    for c in cs:
        if c["kind"] in (1, 2, 0) and c["id"] < 1000:
            inside = [t for t in g.texts if c["x"] - 0.5 <= t["x"] and t["x"] + t["w"] <= c["x"] + c["w"] + 0.5
                      and c["y"] - 0.5 <= t["y"] and t["y"] + t["h"] <= c["y"] + c["h"] + 0.5]
            if not inside:
                narrow.append(c["id"])
    C.ok(not narrow, f"{what}: every button wide enough for its label {narrow[:5]}")
    # no line under a chosen button: the accent says it
    lined = []
    for c in cs:
        if c["kind"] == 2 and c["id"] < 400:
            bars = [op for op in g.ops if op[0] == "rect" and op[-1][:3] == (0x14, 0x17, 0x1C) and op[5]
                    and c["x"] <= op[1] and op[1] + op[3] <= c["x"] + c["w"] and c["y"] + c["h"] / 2 < op[2] < c["y"] + c["h"]]
            if bars:
                lined.append(c["id"])
    C.ok(not lined, f"{what}: no line under a chosen button {lined[:5]}")


# --------------------------------------------------------------------------
# HIG on every state

fx, vm, g = fresh()
hig(fx, "First open, with the welcome")
C.ok(g.has("Dismiss"), "The welcome sits at the top with Dismiss")
C.ok(g.texts[0]["y"] < 80 and g.texts[0]["text"].startswith("Draw on the wave"), "The message is at the top")
g.click("Dismiss")
g.frame()
C.ok(not any(t["text"].startswith("Draw on the wave") for t in g.texts), "Dismiss hides it")
hig(fx, "No message")

for tab in ("Sounds", "Mine", "Shapes"):
    g.click(tab)
    g.frame()
    hig(fx, f"Library: {tab}")

g.click("Sample")
g.frame()
hig(fx, "Sample mode")
C.ok(g.has("Root C4") and g.has("Loop"), "Sample mode shows its root note and Loop")
g.click("Cycle")
g.frame()
C.ok(not g.has("Loop"), "Cycle mode hides them")

names = [vm.getstr(int(vm["S_TOOL"]) + k) for k in range(14)]
for k, name in enumerate(names):
    g.click(name)
    g.frame(mouse=(vm["cvx"] + 200, vm["cvy"] + 100))
    C.eq(int(vm["tool"]), k, f"Clicking {name} chooses it")
    hig(fx, f"Tool {name}")

g.click("Select")
call(fx, "do_action", vm["A_SELECT_ALL"])
vm["sel_a"], vm["sel_b"] = 300, 900
g.frame(mouse=(vm["cvx"] + 200, vm["cvy"] + 100))
hig(fx, "A selection with handles")

for size, label in ((1.25, "125%"), (1.5, "150%"), (2, "200%")):
    fx, vm, g = fresh()
    vm["ui_text"] = size
    g.frame()
    hig(fx, f"Text size {label}")
    C.eq(round(ctl(vm, 600)["h"]), round(28 * size), f"At {label} the buttons grow with the text")

for w, h in ((700, 480), (560, 420)):
    for size in (1, 2):
        fx, vm, g = fresh(w, h)
        vm["ui_text"] = size
        g.frame()
        hig(fx, f"A small window {w}x{h} at {int(size * 100)}%")
fx, vm, g = fresh(700, 480)
C.ok(not g.has("Library"), "A narrow window puts the library away")

fx, vm, g = fresh()
call(fx, "say", '"Something went wrong. Try again."', 1)
g.frame()
hig(fx, "A warning")
C.eq(tuple(g.find("Something went wrong. Try again.")[0]["color"]), (0xFF, 0x9E, 0x96), "A warning's text is the light red")

fx, vm, g = fresh()
vm["voices_on"] = 1
g.frame()
hig(fx, "Playing")
C.ok(g.has("Stop") and ctl(vm, 710)["y"] == 0, "While anything plays, a Stop in the menu bar")
C.ok(ctl(vm, 600) and any(t["text"] == "Stop" for t in g.texts if t["y"] > 30), "and Play turns into Stop")
vm["voices_on"] = 0

# tooltips: after a moment, wrapped, inside the window
fx, vm, g = fresh()
c = ctl(vm, 100 + 8)
for _ in range(20):
    g.frame(mouse=(c["x"] + 5, c["y"] + 5), cap=0)
C.ok(any(t["text"].startswith("Smudge (Shift+R)") for t in g.texts), "Hovering a tool shows its tooltip")
hig(fx, "A tooltip")
tips = [t for t in g.texts if t["y"] > c["y"] + c["h"]]
C.ok(all(t["w"] <= 420 for t in tips), "A tooltip wraps")
fx, vm, g = fresh()
lib = ctl(vm, 400 + 1)
for _ in range(20):
    g.frame(mouse=(lib["x"] + lib["w"] - 2, lib["y"] + 3), cap=0)
hig(fx, "A tooltip at the window's right edge")

# --------------------------------------------------------------------------
# Tools on the canvas


def canvas(vm):
    return vm["cvx"], vm["cvy"], vm["cvw"], vm["cvh"]


def at(vm, s, v):
    """The screen point for sample s at height v."""
    return (vm["cvx"] + (s - vm["view_a"]) / vm["view_spp"], vm["cvy"] + vm["cvh"] / 2 - v * vm["cv_amp"])


fx, vm, g = fresh()
g.click("Dismiss")
set_wave(fx, [0.0] * 2048, 0)
call(fx, "hist_reset", '"Open"')
g.frame()
g.click("Pencil")
g.drag(at(vm, 200, 0.5), at(vm, 1200, -0.5), steps=12)
w = wave(fx)
C.near(w[700], 0.0, 0.03, "Pencil drawn across: the middle of the stroke")
C.near(w[300], 0.4, 0.03, "Pencil: under the pointer's path")
C.eq(w[100], 0.0, "Pencil: nothing before the stroke")
C.eq(vm.getstr(call(fx, "undo_name")), "Pencil", "A stroke is one step: Pencil")
C.eq(int(vm["hist_n"]), 2, "one step for the whole stroke")

g.frame(keys=[26], cap=CMD)
g.frame(cap=0)
C.eq(max(abs(v) for v in wave(fx)), 0.0, f"{'Ctrl'}+Z undoes the stroke")
g.frame(keys=[26], cap=CMD | SHIFT)
g.frame(cap=0)
C.ok(max(abs(v) for v in wave(fx)) > 0.3, "Ctrl+Shift+Z redoes it")
g.frame(keys=[26], cap=CMD)
g.frame(keys=[25], cap=CMD)
g.frame(cap=0)
C.ok(max(abs(v) for v in wave(fx)) > 0.3, "Ctrl+Y redoes too")

set_wave(fx, [0.0] * 2048, 0)
g.click("Line")
g.drag(at(vm, 400, -0.6), at(vm, 1400, 0.6), steps=5)
w = wave(fx)
C.near(w[900], 0.0, 0.02, "Line: straight through the middle")
C.near(w[650], -0.3, 0.02, "Line: a quarter of the way")
C.eq(vm.getstr(call(fx, "undo_name")), "Line", "Line is one step")

set_wave(fx, [0.0] * 2048, 0)
g.click("Brush")
vm["bstrength"] = 100
g.drag(at(vm, 800, 0.7), at(vm, 1000, 0.7), steps=10)
w = wave(fx)
C.ok(w[900] > 0.6, "Brush paints toward the pointer")
C.eq(w[100], 0.0, "Brush: nothing far from it")

set_wave(fx, [0.6] * 2048, 0)
g.click("Eraser")
g.drag(at(vm, 800, 0), at(vm, 1000, 0), steps=10)
w = wave(fx)
C.ok(abs(w[900]) < 0.1 and w[100] == 0.6, "Eraser paints toward silence where it goes")

for name, test in (("Louder", lambda a, b: a > b), ("Quieter", lambda a, b: a < b)):
    set_wave(fx, [0.4] * 2048, 0)
    g.click(name)
    g.drag(at(vm, 900, 0), at(vm, 950, 0), steps=6)
    C.ok(test(wave(fx)[920], 0.4) and wave(fx)[100] == 0.4, f"{name} under the brush")

noisy = [0.5 * ((-1) ** i) for i in range(2048)]
set_wave(fx, noisy, 0)
g.click("Smooth")
g.drag(at(vm, 900, 0), at(vm, 1000, 0), steps=8)
C.ok(abs(wave(fx)[950]) < 0.3, "Smooth calms the wave under the brush")

set_wave(fx, [0.0] * 2048, 0)
g.click("Smudge")
g.drag(at(vm, 1000, 0), at(vm, 1000, 0.5), steps=8)
C.ok(wave(fx)[1000] > 0.2, "Smudge drags the wave up with the pointer")

src = [0.8 * math.sin(2 * math.pi * 8 * i / 2048) for i in range(2048)]
set_wave(fx, [0.0] * 1024 + src[1024:], 0)
g.click("Clone")
g.click(at(vm, 300, 0))
C.ok(any("Choose where to clone from first" in t["text"] for t in g.texts) or
     "Choose where" in vm.getstr(vm.named_id("#msg")), "Clone without a source says to set one")
g.click(at(vm, 1500, 0), mods=ALT)
C.near(vm["clone_src"], 1500, 4, "Alt-click sets the clone source")
vm["bstrength"] = 100
g.drag(at(vm, 300, 0), at(vm, 302, 0), steps=2)
C.near(wave(fx)[300], src[1500], 0.15, "Clone paints the source in")

# Select, its handles, and Move
fx, vm, g = fresh()
g.click("Dismiss")
call(fx, "lib_load", 2)
call(fx, "hist_reset", '"Open"')
g.click("Select")
g.drag(at(vm, 500, 0), at(vm, 1000, 0), steps=5)
C.ok(vm["has_sel"] == 1 and abs(vm["sel_a"] - 500) < 3 and abs(vm["sel_b"] - 1000) < 3, "Select: drag across to choose a range")
g.frame()
hx, hy = vm["h_rx"], vm["h_ry"]
g.drag((hx, hy), (hx + (vm["cvw"] / 2048) * 300, hy), steps=6)
C.near(vm["wlen"], 2048 + 300, 6, "The right handle stretches the selection: the cycle gets longer")
C.near(vm["sel_b"] - vm["sel_a"], 800, 6, "and the selection with it")
C.eq(vm.getstr(call(fx, "undo_name")), "Stretch", "one step: Stretch")
g.frame()
tx, ty = vm["h_tx"], vm["h_ty"]
peak = vm["h_peak"]
g.drag((tx, ty), (tx, ty + (vm["cv_amp"] * peak) * 0.5), steps=4)
call(fx, "range_minmax", vm["sel_a"], vm["sel_b"])
C.ok(max(abs(vm["rmin"]), abs(vm["rmax"])) < peak, "Dragging the top handle down makes it quieter")
g.frame(keys=[26], cap=CMD)
g.frame(keys=[26], cap=CMD)
g.frame(cap=0)
C.eq(int(vm["wlen"]), 2048, "Undo twice: back to the saw")
g.click(at(vm, 100, 0.9))
C.eq(int(vm["has_sel"]), 0, "A click without a drag clears the selection")

g.click("Move")
before = wave(fx)
g.drag(at(vm, 1000, 0), at(vm, 1512, 0), steps=5)
C.near(wave(fx)[1512], before[1000], 0.02, "Move with nothing selected turns the cycle round")
g.frame(keys=[26], cap=CMD)
vm["sel_a"], vm["sel_b"], vm["has_sel"] = 200, 400, 1
g.drag(at(vm, 300, 0), at(vm, 600, 0), steps=5)
C.near(vm["sel_a"], 500, 4, "Move drags the selection along")
C.ok(abs(wave(fx)[250]) < 1e-9, "leaving silence behind")

# Hand, Zoom, the wheel
fx, vm, g = fresh()
g.click("Dismiss")
spp = vm["view_spp"]
g.click("Zoom")
g.click(at(vm, 1024, 0))
C.near(vm["view_spp"], spp / 2, 1e-9, "Zoom: a click zooms in")
g.click(at(vm, 1024, 0), mods=ALT)
C.near(vm["view_spp"], spp, 1e-9, "Alt-click zooms out")
g.frame(mouse=at(vm, 1024, 0), wheel=120)
C.ok(vm["view_spp"] < spp, "The wheel zooms in")
g.click("Hand")
a0 = vm["view_a"]
g.drag(at(vm, 1024, 0), (at(vm, 1024, 0)[0] - 100, at(vm, 1024, 0)[1]), steps=4)
C.ok(vm["view_a"] > a0, "Hand: dragging moves along")
p = at(vm, 1000, 0)
g.frame(mouse=p, cap=0); g.frame(mouse=p, cap=1); g.frame(mouse=p, cap=0); g.frame(mouse=p, cap=1); g.frame(mouse=p, cap=0)
C.ok(vm["view_fitted"] == 1, "Hand: a double-click shows the whole sound")
g.frame(keys=[ord("=")])
C.ok(vm["view_fitted"] == 0, "= zooms in")
g.frame(keys=[ord("f")])
C.ok(vm["view_fitted"] == 1, "F shows it all")

# Esc during a stroke puts it back
fx, vm, g = fresh()
set_wave(fx, [0.0] * 2048, 0)
call(fx, "hist_reset", '"Open"')
g.frame()
g.click("Pencil")
p0, p1 = at(vm, 200, 0.5), at(vm, 800, 0.5)
g.frame(mouse=p0, cap=0)
g.frame(mouse=p0, cap=1)
g.frame(mouse=p1, cap=1)
g.frame(mouse=p1, cap=1, keys=[27])
g.frame(mouse=p1, cap=0)
C.eq(max(abs(v) for v in wave(fx)), 0.0, "Esc during a stroke puts the wave back")

# --------------------------------------------------------------------------
# Keys

fx, vm, g = fresh()
for key, want in (("v", 0), ("m", 1), ("n", 2), ("b", 3), ("u", 4), ("e", 5), ("r", 6),
                  ("o", 9), ("s", 11), ("h", 12), ("z", 13)):
    g.frame(keys=[ord(key)])
    C.eq(int(vm["tool"]), want, f"Key {key.upper()} chooses {names[want]}")
g.frame(keys=[ord("r"), ord("R")])
C.eq(int(vm["tool"]), 7, "Shift+R: Smooth to Sharpen")
g.frame(keys=[ord("R")])
C.eq(int(vm["tool"]), 8, "Shift+R again: Smudge")
g.frame(keys=[ord("R")])
C.eq(int(vm["tool"]), 6, "and round to Smooth")
g.frame(keys=[ord("o"), ord("O")])
C.eq(int(vm["tool"]), 10, "Shift+O: Quieter")
g.frame(keys=[ord("b"), ord("B")])
C.eq(int(vm["tool"]), 2, "Shift+B: Pencil")
vm["bsize"] = 40
g.frame(keys=[ord("]")])
C.eq(vm["bsize"], 50.0, "] makes the brush bigger")
g.frame(keys=[ord("["), ord("[")])
C.eq(vm["bsize"], 32.0, "[ smaller")
g.frame(keys=[ord("3")])
C.eq(vm["bstrength"], 30.0, "3: strength 30%")
g.frame(keys=[ord("0")])
C.eq(vm["bstrength"], 100.0, "0: strength 100%")

# Cmd/Ctrl with Tab's code (9) is Upside Down; Tab alone moves the focus
call(fx, "lib_load", 2)
before = wave(fx)
g.frame(keys=[9], cap=CMD)
g.frame(cap=0)
C.ok(wave(fx)[100] == -before[100], "Ctrl+I turns it upside down")
C.ok(vm["nav_on"] == 0, "and does not move the focus")
g.frame(keys=[1], cap=CMD)
C.eq((int(vm["has_sel"]), vm["sel_b"]), (1, vm["wlen"]), "Ctrl+A selects everything")
g.frame(keys=[4], cap=CMD)
C.eq(int(vm["has_sel"]), 0, "Ctrl+D deselects")
vm["sel_a"], vm["sel_b"], vm["has_sel"] = 100, 300, 1
g.frame(keys=[3], cap=CMD)
C.eq(int(vm["clen"]), 200, "Ctrl+C copies the selection")
g.frame(keys=[24], cap=CMD)
C.eq(int(vm["wlen"]), 2048 - 200, "Ctrl+X cuts it out")
vm["caret"] = 0
g.frame(keys=[22], cap=CMD)
C.eq(int(vm["wlen"]), 2048, "Ctrl+V pastes it back in")
vm["sel_a"], vm["sel_b"], vm["has_sel"] = 100, 300, 1
g.frame(keys=[10], cap=CMD)
C.eq(int(vm["wlen"]), 2248, "Ctrl+J duplicates")
vm["sel_a"], vm["sel_b"], vm["has_sel"] = 100, 300, 1
g.frame(keys=[ord("del")], cap=0)
C.ok(all(v == 0 for v in wave(fx)[100:300]), "Delete clears the selection to silence")
g.frame(keys=[ord("del")], cap=SHIFT)
C.eq(int(vm["wlen"]), 2048, "Shift+Delete takes the time out")
g.frame(cap=0)

# Esc: the focus first, then the selection, then the message
fx, vm, g = fresh()
vm["sel_a"], vm["sel_b"], vm["has_sel"] = 100, 300, 1
g.frame(keys=[9])
C.ok(vm["ui_focus"] >= 0 and vm["nav_on"] == 1, "Tab puts the focus on a control")
g.frame(keys=[27])
C.ok(vm["ui_focus"] < 0 and vm["has_sel"] == 1, "Esc lets go of the focus first")
g.frame(keys=[27])
C.eq(int(vm["has_sel"]), 0, "then of the selection")
g.frame(keys=[27])
C.eq(int(vm["msg_on"]), 0, "then the message")

# keyboard navigation: Tab round every control, Return presses
fx, vm, g = fresh()
order = [c["id"] for c in controls(vm)]
seen = []
for _ in range(len(order)):
    g.frame(keys=[9])
    seen.append(int(vm["ui_focus"]))
C.eq(sorted(set(seen)), sorted(set(order)), "Tab reaches every control")
ring = [op for op in g.ops if op[0] == "rect" and op[-1][:3] == (0xF2, 0xF4, 0xF7) and not op[5]]
C.ok(len(ring) >= 2, "The focused control has the near-white ring")
g.frame(keys=[9 for _ in range(1)], cap=SHIFT)
C.eq(int(vm["ui_focus"]), seen[-2], "Shift+Tab goes back")
while int(vm["ui_focus"]) != 100 + 5:
    g.frame(keys=[9])
g.frame(keys=[13])
C.eq(int(vm["tool"]), 5, "Return presses the focused button (Eraser)")
while int(vm["ui_focus"]) != 200:
    g.frame(keys=[9])
b0 = vm["bsize"]
g.frame(keys=[ord("rght")])
C.ok(vm["bsize"] > b0, "Right arrow moves the focused slider")
g.frame(keys=[ord("left")])
g.frame(keys=[ord("left")])
C.ok(vm["bsize"] < b0, "Left arrow moves it back")
while int(vm["ui_focus"]) != 400 + 2:
    g.frame(keys=[9])
g.frame(keys=[ord(" ")])
C.eq(int(vm["lib_last"]), 2, "Space presses the focused card: the saw loads")
C.eq(int(vm["aud_req"]), 0, "and does not play")
g.frame(keys=[27])
g.frame(keys=[ord(" ")])
C.eq(int(vm["aud_req"]), 1, "With no focus, Space plays")

# text size from the keys
fx, vm, g = fresh()
g.frame(keys=[ord("=")], cap=CMD)
C.eq(vm["ui_text"], 1.25, "Ctrl+= makes the text bigger")
g.frame(keys=[ord("=")], cap=CMD)
g.frame(keys=[ord("=")], cap=CMD)
g.frame(keys=[ord("=")], cap=CMD)
C.eq(vm["ui_text"], 2.0, "up to 200%")
g.frame(keys=[ord("-")], cap=CMD)
C.eq(vm["ui_text"], 1.5, "Ctrl+- smaller")
g.frame(keys=[ord("0")], cap=CMD)
C.eq(vm["ui_text"], 1.0, "Ctrl+0 back to 100%")
g.frame(cap=0)

# --------------------------------------------------------------------------
# Menus: every item there is, and what it does


def menu(g, vm, title, label):
    g.menu_answer = pick(label)
    g.click(title)
    g.menu_answer = None
    g.frame(cap=0)


fx, vm, g = fresh()
g.click("Dismiss")
for title in ("File", "Edit", "Transform", "Filter", "View"):
    g.menu_answer = lambda s: 0
    g.click(title)
    C.ok(len(g.menus) == 1, f"{title} opens its menu")
    C.ok(g.menus and g.menus[0][2] == round(28 * vm["S"]), f"{title}'s menu opens under the bar")
    g.menu_answer = None
fx, vm, g = fresh()
shown = {}
for title in ("File", "Edit", "Transform", "Filter", "View"):
    g.menu_answer = lambda s: 0
    g.click(title)
    shown[title] = menu_items(g.menus[0][0])
    g.menu_answer = None
C.ok(all("Undo" not in lab or greyed for n, lab, greyed, _ in shown["Edit"]), "Undo is greyed with nothing to undo")
C.ok([lab for n, lab, gr, ch in shown["View"] if ch] == ["100%", "Midnight Yellow"], "View: the text size and the theme in use are ticked (Fades isn’t: it’s off in this suite)")
C.ok(any(lab == "Paste" and gr for n, lab, gr, ch in shown["Edit"]), "Paste is greyed with nothing copied")


def menu_does(label, title, setup, test, what):
    fx, vm, g = fresh()
    g.click("Dismiss")
    setup(fx, vm)
    call(fx, "hist_reset", '"Open"')
    g.frame()
    before = wave(fx)
    menu(g, vm, title, label)
    C.ok(test(fx, vm, before, wave(fx)), f"{title} > {label}: {what}")
    return fx, vm, g


def saw(fx, vm):
    call(fx, "lib_load", 2)


def saw_sel(fx, vm):
    call(fx, "lib_load", 2)
    vm["lib_last"] = 2
    vm["sel_a"], vm["sel_b"], vm["has_sel"] = 512, 1536, 1


def eqw(a, b, tol=1e-9):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


menu_does("Reverse (Flip Horizontal)", "Transform", saw, lambda fx, vm, b, a: eqw(a, b[::-1]), "the saw backwards")
menu_does("Reverse (Flip Horizontal)", "Transform", saw_sel,
          lambda fx, vm, b, a: eqw(a[512:1536], b[512:1536][::-1]) and a[:512] == b[:512], "only the selection")
menu_does("Upside Down (Flip Vertical)", "Transform", saw, lambda fx, vm, b, a: eqw(a, [-x for x in b]), "negated")
menu_does("Stretch to Twice as Long", "Transform", saw_sel, lambda fx, vm, b, a: len(a) == 3072, "the selection twice as long")
menu_does("Squeeze to Half as Long", "Transform", saw, lambda fx, vm, b, a: len(a) == 1024, "half as long")
menu_does("Louder (Twice as High)", "Transform", saw, lambda fx, vm, b, a: abs(a[700]) > abs(b[700]) * 1.5 or abs(a[700]) == 1, "louder")
menu_does("Quieter (Half as High)", "Transform", saw, lambda fx, vm, b, a: eqw(a, [x / 2 for x in b]), "half as high")
menu_does("Full Height (Normalize)", "Transform", lambda fx, vm: set_wave(fx, [0.2 * math.sin(i / 50) for i in range(2048)], 0),
          lambda fx, vm, b, a: abs(max(abs(x) for x in a) - 1) < 1e-9, "at full height")
menu_does("Shift Phase a Quarter (Rotate)", "Transform", saw, lambda fx, vm, b, a: a[0] == b[512], "a quarter turn")
menu_does("Mirror", "Transform", saw, lambda fx, vm, b, a: abs(a[2047] + a[0]) < 1e-9, "symmetrical")
menu_does("Center on the Middle Line", "Transform", lambda fx, vm: set_wave(fx, [0.5] * 100 + [0.0] * 100, 0),
          lambda fx, vm, b, a: abs(sum(a)) < 1e-9, "the average at zero")
menu_does("Smooth (Blur)", "Filter", lambda fx, vm: call(fx, "lib_load", 3),
          lambda fx, vm, b, a: abs(a[1024]) < 0.9 and abs(b[1024]) == 1, "the square's edge softened")
for label, test in (
                    ("Sharpen", lambda fx, vm, b, a: a != b),
                    ("Add Noise", lambda fx, vm, b, a: a != b),
                    ("Saturate (Spherize)", lambda fx, vm, b, a: abs(a[300]) > abs(b[300])),
                    ("Pinch", lambda fx, vm, b, a: abs(a[300]) < abs(b[300])),
                    ("Clip (Threshold)", lambda fx, vm, b, a: sum(1 for x in a if abs(x) >= 0.999) > 400),
                    ("Fold", lambda fx, vm, b, a: max(abs(x) for x in a) <= 1 and a != b),
                    ("Rectify", lambda fx, vm, b, a: min(a) >= 0),
                    ("Posterize (Fewer Levels)", lambda fx, vm, b, a: len(set(round(x, 6) for x in a)) <= 17),
                    ("Mosaic (Lower Sample Rate)", lambda fx, vm, b, a: a[1] == a[0]),
                    ("Ripple", lambda fx, vm, b, a: a != b),
                    ("Fade In", lambda fx, vm, b, a: a[0] == 0),
                    ("Fade Out", lambda fx, vm, b, a: a[-1] == 0),
                    ("Make Seamless", lambda fx, vm, b, a: abs(a[-1] - a[0]) < 1e-9)):
    menu_does(label, "Filter", saw, test, "changes the wave as it says")

fx, vm, g = menu_does("Clear to Silence", "Edit", saw_sel, lambda fx, vm, b, a: all(x == 0 for x in a[512:1536]), "silence")
fx, vm, g = menu_does("Delete Time", "Edit", saw_sel, lambda fx, vm, b, a: len(a) == 1024, "the selection taken out")
fx, vm, g = menu_does("Crop to Selection", "Edit", saw_sel, lambda fx, vm, b, a: len(a) == 1024 and a[0] == b[512], "only the selection kept")
fx, vm, g = menu_does("Duplicate", "Edit", saw_sel, lambda fx, vm, b, a: len(a) == 3072 and a[1536:2560] == b[512:1536], "the selection twice")
fx, vm, g = menu_does("Select All", "Edit", saw, lambda fx, vm, b, a: vm["has_sel"] == 1 and vm["sel_b"] == 2048, "everything selected")
fx, vm, g = menu_does("With 4 Turns of the Chosen Shape", "Edit", saw_sel,
                      lambda fx, vm, b, a: abs(a[512] - (-1)) < 1e-9 and abs(a[768] - (-1)) < 1e-9, "four saws in the selection")
fx, vm, g = menu_does("With Noise", "Edit", saw_sel, lambda fx, vm, b, a: a[512:1536] != b[512:1536], "noise")
fx, vm, g = menu_does("Copy", "Edit", saw_sel, lambda fx, vm, b, a: vm["clen"] == 1024, "the selection on the clipboard")
menu(g, vm, "Edit", "Paste Into")
C.eq(int(vm["wlen"]), 2048, "Edit > Paste Into: keeps the length")
menu(g, vm, "Edit", "Paste")
C.eq(int(vm["wlen"]), 2048, "Edit > Paste over the selection: replaces it")
vm["has_sel"] = 0
vm["caret"] = 0
menu(g, vm, "Edit", "Paste")
C.eq(int(vm["wlen"]), 3072, "Edit > Paste with no selection: in at the caret")
menu(g, vm, "Edit", "Undo Paste")
C.eq(int(vm["wlen"]), 2048, "Edit > Undo Paste names the step and undoes it")
menu(g, vm, "Edit", "Redo Paste")
C.eq(int(vm["wlen"]), 3072, "Edit > Redo Paste")
fx, vm, g = menu_does("Cut", "Edit", saw_sel, lambda fx, vm, b, a: len(a) == 1024 and vm["clen"] == 1024, "the selection out and on the clipboard")

fx, vm, g = menu_does("New Cycle", "File", lambda fx, vm: call(fx, "lib_load", 16),
                      lambda fx, vm, b, a: len(a) == 2048 and vm["wmode"] == 0 and max(map(abs, a)) == 0, "a silent cycle to draw on")
fx, vm, g = menu_does("New Sample (2 Seconds)", "File", saw,
                      lambda fx, vm, b, a: len(a) == 2 * vm["srate"] and vm["wmode"] == 1, "two silent seconds")
for label, size in (("125%", 1.25), ("150%", 1.5), ("200%", 2.0), ("100%", 1.0)):
    menu(g, vm, "View", label)
    C.eq(vm["ui_text"], size, f"View > Text Size > {label}")
menu(g, vm, "View", "Zoom In")
C.eq(int(vm["view_fitted"]), 0, "View > Zoom In")
menu(g, vm, "View", "Show the Whole Sound")
C.eq(int(vm["view_fitted"]), 1, "View > Show the Whole Sound")

# Insert in Project
fx, vm, g = fresh()
menu(g, vm, "File", "Insert in Project")
C.eq(len(fx.exports), 1, "File > Insert in Project puts the sound in the project")
e = fx.exports[0]
C.eq((e["n"], e["nch"], e["track"]), (2 * vm["srate"], 1, 3), "a cycle as two seconds, mono, on this FX's track")
f0 = 440 * 2 ** ((60 - 69) / 12)
zc = sum(1 for i in range(1, len(e["data"])) if e["data"][i - 1] < 0 <= e["data"][i])
C.near(zc / 2, f0, 2, "at middle C")
C.ok(abs(e["data"][0]) < 1e-9 and abs(e["data"][-1]) < 1e-3, "faded in and out, no clicks")
call(fx, "lib_load", 16)
g.click("Insert in Project")
e = fx.exports[1]
C.eq(e["n"], vm["wlen"], "A sample goes in as it is")
fx.host["track"] = -1
g.click("Insert in Project")
C.eq(len(fx.exports), 2, "On the master nothing is inserted")
C.ok(vm.getstr(vm.named_id("#msg")).startswith("Insert works when Audio Drawer is on a track"), "and the message says why and what to do")

# Capture from the File menu
fx, vm, g = fresh()
menu(g, vm, "File", "Capture from Track…")
C.eq(int(vm["cap_state"]), 1, "File > Capture from Track arms the capture")
C.ok(g.has("Cancel Capture"), "with a Cancel Capture in the message")
hig(fx, "Waiting to capture")
g.click("Cancel Capture")
C.eq(int(vm["cap_state"]), 0, "Cancel Capture stops waiting")
vm["cap_state"], vm["cap_pos"] = 3, 0
g.frame()
C.ok("Nothing was captured" in vm.getstr(vm.named_id("#msg")), "Nothing played: the message says so")

# --------------------------------------------------------------------------
# The library

fx, vm, g = fresh()
g.click("Dismiss")
for k in range(16):
    name = vm.getstr(int(vm["S_LIBNAME"]) + k)
    g.click(name)
    C.eq((int(vm["lib_last"]), int(vm["wmode"])), (k, 0), f"Shapes > {name} loads it as a cycle")
g.click("Sounds")
for k in range(16, 26):
    name = vm.getstr(int(vm["S_LIBNAME"]) + k)
    g.click(name)
    C.eq((int(vm["lib_last"]), int(vm["wmode"])), (k, 1), f"Sounds > {name} loads it as a sample")
    if k in (16, 21):
        hig(fx, f"{name} loaded")
C.eq(vm.getstr(call(fx, "undo_name")), "Load Tom", "Loading is a step: Load Tom")
g.click("Mine")
C.ok(not g.find("Keep Current Wave") or ctl(vm, 310)["kind"] == 0, "A sample cannot be kept")
g.click("Cycle")
g.click("Shapes")
g.click("FM")
g.click("Mine")
g.click("Keep Current Wave")
C.eq(vm.mem[int(vm["USERUSED"])], 1.0, "Keep Current Wave fills the first slot")
g.frame()
C.ok(g.has("Wave 1"), "and it shows as Wave 1")
g.click("Shapes"); g.click("Saw"); g.click("Mine")
g.click("Wave 1")
C.ok(eqw(wave(fx), list(vm.mem[int(vm["USER"]):int(vm["USER"]) + 2048])), "Choosing Wave 1 loads it back")
for k in range(7):
    g.click("Keep Current Wave")
C.ok(all(vm.mem[int(vm["USERUSED"]) + k] == 1 for k in range(8)), "Eight slots")
g.click("Keep Current Wave")
C.ok("library is full" in vm.getstr(vm.named_id("#msg")), "A full library says how to make room")
g.menu_answer = pick("Remove from Library")
g.click("Wave 3", right=True)
g.menu_answer = None
C.eq(vm.mem[int(vm["USERUSED"]) + 2], 0.0, "Right-click > Remove from Library empties the slot")
hig(fx, "Mine with an empty slot")

# --------------------------------------------------------------------------
# Drag and drop

def audio_file(nch, sr, frames):
    data = []
    for i in range(frames):
        for c in range(nch):
            data.append(0.5 * math.sin(i / 10) if c == 0 else 0.1)
    return dict(nch=nch, srate=sr, data=data)


fx, vm, g = fresh()
fx.host["files"]["/music/take 1.wav"] = audio_file(2, 48000, 5000)
g.frame(drops=["/music/take 1.wav"])
C.eq((int(vm["wlen"]), int(vm["wmode"])), (5000, 1), "A dropped stereo file comes in as a sample")
C.near(wave(fx)[100], (0.5 * math.sin(10) + 0.1) / 2, 1e-12, "mixed to mono")
C.ok("Imported “take 1.wav”" in vm.getstr(vm.named_id("#msg")), "and the message names it")
C.eq(vm.getstr(call(fx, "undo_name")), "Import", "Import is a step")
C.eq(fx.gfx.drops, [], "and the drop is cleared")
hig(fx, "After an import")

fx, vm, g = fresh()
g.frame(drops=["/nowhere/missing.wav"])
C.ok(vm.getstr(vm.named_id("#msg")).startswith("Couldn’t open “missing.wav”"), "A file that will not open: the message says what to drop")
C.eq(int(vm["msg_warn"]), 1, "as a warning")
fx.host["files"]["C:\\docs\\notes.txt"] = dict(nch=0, srate=0, data=[])
g.frame(drops=["C:\\docs\\notes.txt"])
C.ok("“notes.txt” isn’t audio" in vm.getstr(vm.named_id("#msg")), "Not audio: said so, the name read from a Windows path")
C.eq(int(vm["wlen"]), 2048, "and the sound is left alone")

fx, vm, g = fresh()
big = int(vm["MAXLEN"]) + 1000
fx.host["files"]["/long.wav"] = dict(nch=1, srate=48000, data=[0.25] * big)
g.frame(drops=["/long.wav"])
C.eq(int(vm["wlen"]), int(vm["MAXLEN"]), "A long file: as much as the canvas holds")
C.ok("Imported the first 10.9 seconds" in vm.getstr(vm.named_id("#msg")), "and the message says how much")

# --------------------------------------------------------------------------
# The buttons over the canvas

fx, vm, g = fresh()
g.click("Play")
C.eq(int(vm["aud_req"]), 1, "Play asks the voices to play")
g.click("Sample")
C.eq(int(vm["wmode"]), 1, "Sample plays it as a sample")
C.eq(vm.getstr(call(fx, "undo_name")), "Play as Sample", "a step")
press(g, vm, 604)
C.eq(int(vm["wroot"]), 61, "+ raises the root note")
press(g, vm, 603)
press(g, vm, 603)
C.eq(int(vm["wroot"]), 59, "− lowers it")
g.frame()
C.ok(g.has("Root B3"), "and shows its name")
g.click("Loop")
C.eq(vm["slider4"], 1.0, "Loop turns the slider on")
c = ctl(vm, 210)
g.drag((c["x"] + c["w"] * 0.9, c["y"] + c["h"] / 2), (c["x"] + c["w"] * 0.5, c["y"] + c["h"] / 2), steps=3)
C.near(vm["slider1"], -24, 1, "The Volume slider sets REAPER's slider")

# Mac and Windows say their own keys
fx, vm, g = fresh(mac=True)
g.menu_answer = lambda s: 0
g.click("Edit")
C.ok("Cut\tCmd+X" in g.menus[0][0], "On a Mac, menus say Cmd")
fx, vm, g = fresh()
g.menu_answer = lambda s: 0
g.click("Edit")
C.ok("Cut\tCtrl+X" in g.menus[0][0], "On Windows, Ctrl")
C.ok("Alt-click" in vm.getstr(int(vm["S_TOOLHINT"]) + 11), "and Alt-click")

C.done()
