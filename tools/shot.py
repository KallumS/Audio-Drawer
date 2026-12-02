"""Screenshots of the window, drawn by the test mock (Liberation Sans for
Arial), for the README and for looking at a change.

    python3 tools/shot.py docs/images
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))
import check as C  # noqa: E402
from check import call  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)


def shot(name, setup, w=1040, h=680, scale=2):
    fx = C.load(host={"files": {}, "track": 0})
    g = fx.gfx
    g.w, g.h = w * scale, h * scale
    fx.vm["ui_text"] = scale
    g.frame(mouse=(0, 0), cap=0)
    setup(fx, fx.vm, g)
    g.save(os.path.join(out, name))
    print(os.path.join(out, name))


def welcome(fx, vm, g):
    g.frame()


def drawing(fx, vm, g):
    g.click("Dismiss")
    g.click("Voice Ah")
    g.click("Brush")
    vm["sel_a"], vm["sel_b"], vm["has_sel"] = 1200, 1700, 1
    x = vm["cvx"] + vm["cvw"] * 0.3
    g.frame(mouse=(x, vm["cvy"] + vm["cvh"] * 0.3), cap=0)


def sounds(fx, vm, g):
    g.click("Dismiss")
    g.click("Sounds")
    g.click("Bell")
    g.click("Select")
    vm["sel_a"], vm["sel_b"], vm["has_sel"] = 0.25 * vm["wlen"], 0.45 * vm["wlen"], 1
    g.frame(mouse=(0, 0), cap=0)


shot("audio-drawer.png", welcome)
shot("audio-drawer-brush.png", drawing)
shot("audio-drawer-sample.png", sounds)
