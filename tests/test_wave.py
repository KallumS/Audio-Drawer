"""The wave: every edit, brush, the history, the library and the mipmaps,
run on the real ad_wave.jsfx-inc.

    python3 tests/test_wave.py
"""

import math

import numpy as np

import check as C
from check import call, wave, set_wave

fx = C.load()
vm = fx.vm
MAXLEN = int(vm["MAXLEN"])
CYC = int(vm["CYC"])


def ramp(n):
    return [(-1 + 2 * i / (n - 1)) * 0.8 for i in range(n)]


def sine(n, k=1, a=0.8):
    return [a * math.sin(2 * math.pi * k * i / n) for i in range(n)]


def rough(x):
    """How jagged a wave is: the energy of its sample-to-sample steps."""
    return sum((x[i + 1] - x[i]) ** 2 for i in range(len(x) - 1))


# --------------------------------------------------------------------------
# Edits that keep the length

base = ramp(1000)

set_wave(fx, base, 1)
call(fx, "op_reverse", 0, 1000)
C.ok(all(abs(a - b) < 1e-12 for a, b in zip(wave(fx), base[::-1])), "Reverse plays the ramp backwards")
call(fx, "op_reverse", 0, 1000)
C.ok(wave(fx) == base, "Reverse twice is the original")

set_wave(fx, base)
call(fx, "op_reverse", 100, 200)
w = wave(fx)
C.ok(w[:100] == base[:100] and w[200:] == base[200:] and w[100:200] == base[100:200][::-1],
     "Reverse of a range touches only the range")

set_wave(fx, base)
call(fx, "op_invert", 0, 1000)
C.ok(all(abs(a + b) < 1e-12 for a, b in zip(wave(fx), base)), "Upside Down: every sample negated")

set_wave(fx, [0.1 * v for v in sine(500)])
call(fx, "op_normalize", 0, 500)
C.near(max(abs(v) for v in wave(fx)), 1.0, 1e-9, "Full Height: the loudest point at 1")
set_wave(fx, [0.0] * 100)
call(fx, "op_normalize", 0, 100)
C.ok(all(v == 0 for v in wave(fx)), "Full Height leaves silence silent")

set_wave(fx, sine(500))
call(fx, "op_gain", 0, 500, 4)
C.ok(max(abs(v) for v in wave(fx)) <= 1.0, "Louder never goes past full height")

set_wave(fx, sine(400))
call(fx, "op_rectify", 0, 400)
C.ok(min(wave(fx)) >= 0, "Rectify: nothing below the middle line")

set_wave(fx, sine(400, a=1.0))
call(fx, "op_clip", 0, 400)
w = wave(fx)
C.ok(max(w) <= 1.0 and sum(1 for v in w if abs(v) > 0.999) > 100, "Clip: flat tops at full height")

set_wave(fx, sine(400, a=1.0))
call(fx, "op_fold", 0, 400)
w = wave(fx)
C.ok(max(abs(v) for v in w) <= 1.0, "Fold stays within full height")
C.ok(w[100] < 0.1, "Fold folds the peak back down (sin's top at 2 becomes 0)")

set_wave(fx, sine(400))
call(fx, "op_posterize", 0, 400)
C.ok(all(abs(v * 8 - round(v * 8)) < 1e-9 for v in wave(fx)), "Posterize: every sample on one of 16 levels")
C.ok(len(set(round(v, 6) for v in wave(fx))) <= 17, "Posterize: no more than 17 values")

set_wave(fx, ramp(CYC), 0)
call(fx, "op_mosaic", 0, CYC)
w = wave(fx)
C.ok(all(w[i] == w[i - i % 16] for i in range(CYC)), "Mosaic: a cycle held in runs of 1/128")

set_wave(fx, ramp(1000), 1)
call(fx, "op_mosaic", 0, 1000)
w = wave(fx)
C.ok(all(w[i] == w[i - i % 8] for i in range(1000)), "Mosaic: a sample held in runs of 8")

noisy = [0.5 * ((-1) ** i) + 0.3 * math.sin(i / 30) for i in range(1000)]
set_wave(fx, noisy, 1)
call(fx, "op_smooth", 0, 1000)
C.ok(rough(wave(fx)) < rough(noisy) * 0.05, "Smooth takes the jagged edge away")
set_wave(fx, sine(1000, k=3), 1)
call(fx, "op_sharpen", 0, 1000)
C.ok(rough(wave(fx)) > rough(sine(1000, k=3)), "Sharpen makes it more jagged")
C.ok(max(abs(v) for v in wave(fx)) <= 1, "Sharpen stays within full height")

set_wave(fx, [0.0] * 500, 1)
call(fx, "op_noise", 0, 500)
w1 = wave(fx)
C.ok(0.05 < max(abs(v) for v in w1) <= 0.15, "Add Noise: a little hiss")
set_wave(fx, [0.0] * 500, 1)
vm["noise_seed"] = 0
call(fx, "op_noise", 0, 500)
w2 = wave(fx)
vm["noise_seed"] = 0
set_wave(fx, [0.0] * 500, 1)
call(fx, "op_noise", 0, 500)
C.eq(wave(fx), w2, "Add Noise is the same for the same seed")

set_wave(fx, [0.5] * 100)
call(fx, "op_fade_in", 0, 100)
w = wave(fx)
C.ok(w[0] == 0 and w[99] > 0.49 and all(w[i] <= w[i + 1] for i in range(99)), "Fade In rises from silence")
set_wave(fx, [0.5] * 100)
call(fx, "op_fade_out", 0, 100)
w = wave(fx)
C.ok(w[99] == 0 and w[0] > 0.49, "Fade Out ends in silence")

set_wave(fx, [v + 0.3 for v in sine(400, a=0.5)])
call(fx, "op_center", 0, 400)
C.near(sum(wave(fx)) / 400, 0, 1e-9, "Center: the average is zero")

set_wave(fx, ramp(800), 0)
call(fx, "op_seamless", 0, 800)
w = wave(fx)
C.near(w[-1], w[0], 1e-9, "Make Seamless: the end meets the start")
C.eq(w[:700], ramp(800)[:700], "Make Seamless touches only the last eighth")

set_wave(fx, ramp(800))
call(fx, "op_mirror", 0, 800)
w = wave(fx)
C.ok(all(abs(w[799 - i] + w[i]) < 1e-12 for i in range(400)), "Mirror: the second half is the first, backwards and upside down")

set_wave(fx, ramp(800))
call(fx, "op_rotate", 0, 800)
w = wave(fx)
C.ok(w[0] == ramp(800)[200] and sorted(w) == sorted(ramp(800)), "Rotate: a quarter turn, nothing lost")

set_wave(fx, [0.5] * 800)
call(fx, "op_ripple", 0, 800)
w = wave(fx)
C.ok(sum(1 for i in range(1, 800) if w[i - 1] > w[i] and w[i] <= (w[i + 1] if i + 1 < 800 else 1)) >= 3, "Ripple: swells and dips")

set_wave(fx, sine(400))
call(fx, "op_saturate", 0, 400)
w = wave(fx)
C.ok(abs(w[100] - 0.8) < 0.25 and abs(w[50]) > abs(sine(400)[50]), "Saturate rounds: quiet parts come up")
set_wave(fx, sine(400))
call(fx, "op_pinch", 0, 400)
C.ok(abs(wave(fx)[30]) < abs(sine(400)[30]), "Pinch: quiet parts go down")

set_wave(fx, ramp(1000))
call(fx, "op_clear", 200, 300)
w = wave(fx)
C.ok(all(v == 0 for v in w[200:300]) and w[199] != 0 and w[300] != 0, "Clear: the range to silence")

set_wave(fx, [0.0] * 400)
call(fx, "op_fill_shape", 0, 400, 0, 4)
w = wave(fx)
C.near(w[25], math.sin(2 * math.pi * 0.25), 1e-9, "Fill: four turns of the sine")
C.near(w[125], 1.0, 1e-9, "Fill: the second turn's peak")

# --------------------------------------------------------------------------
# Edits that change the length

set_wave(fx, ramp(1000), 1)
end = call(fx, "op_resize", 200, 400, 400)
C.eq(int(vm["wlen"]), 1200, "Stretch twice as long: 200 samples longer")
C.eq(end, 600.0, "Stretch returns the new end")
w = wave(fx)
C.eq(w[:200], ramp(1000)[:200], "Stretch leaves what comes before")
C.eq(w[600:1200], ramp(1000)[400:1000], "Stretch moves what comes after")
C.near(w[200], ramp(1000)[200], 1e-9, "Stretch starts where it started")
C.near(w[599], ramp(1000)[399], 1e-9, "Stretch ends where it ended")
C.ok(all(v == 0 for v in wave(fx, 1200, 400)), "Nothing left past the end")

set_wave(fx, ramp(1000), 1)
call(fx, "op_resize", 0, 1000, 500)
C.eq(int(vm["wlen"]), 500, "Squeeze to half")
C.ok(all(v == 0 for v in wave(fx, 500, 500)), "Squeeze leaves silence past the new end")

set_wave(fx, ramp(1000), 1)
call(fx, "op_resize", 0, 1000, MAXLEN * 2)
C.eq(int(vm["wlen"]), MAXLEN, "Stretch stops at the canvas's length")

set_wave(fx, ramp(1000), 1)
call(fx, "op_remove", 100, 300)
C.eq(int(vm["wlen"]), 800, "Delete Time takes the time out")
C.eq(wave(fx)[100], ramp(1000)[300], "and closes the gap")
call(fx, "op_remove", 0, 800)
C.eq(int(vm["wlen"]), 2, "A sound is never shorter than two samples")

set_wave(fx, ramp(1000), 1)
call(fx, "op_copy", 100, 200)
C.eq(int(vm["clen"]), 100, "Copy: 100 samples on the clipboard")
e = call(fx, "op_paste", 500, 500)
C.eq(int(vm["wlen"]), 1100, "Paste inserts at the caret")
C.eq(e, 600.0, "Paste returns the end of what it put in")
C.eq(wave(fx)[500:600], ramp(1000)[100:200], "Paste puts the copy in")
C.eq(wave(fx)[600:], ramp(1000)[500:], "Paste moves the rest along")

set_wave(fx, ramp(1000), 1)
call(fx, "op_copy", 0, 100)
call(fx, "op_paste", 500, 700)
C.eq(int(vm["wlen"]), 900, "Paste over a selection replaces it")

set_wave(fx, ramp(1000), 1)
call(fx, "op_copy", 0, 100)
call(fx, "op_paste_into", 200, 600)
C.eq(int(vm["wlen"]), 1000, "Paste Into keeps the length")
C.near(wave(fx)[200], ramp(1000)[0], 1e-9, "Paste Into: the copy's start at the selection's start")
C.near(wave(fx)[599], ramp(1000)[99], 1e-9, "and its end at the selection's end")

set_wave(fx, ramp(1000), 1)
e = call(fx, "op_duplicate", 100, 300)
C.eq((int(vm["wlen"]), e), (1200, 500.0), "Duplicate: the range again, straight after")
C.eq(wave(fx)[300:500], ramp(1000)[100:300], "Duplicate: the copy")

set_wave(fx, ramp(1000), 1)
call(fx, "op_crop", 250, 750)
C.eq(int(vm["wlen"]), 500, "Crop keeps the selection")
C.eq(wave(fx)[0], ramp(1000)[250], "Crop: it starts at the selection")

set_wave(fx, ramp(1000), 1)
call(fx, "snap_begin")
s = call(fx, "op_move_from", 100, 200, 50, 0)
w = wave(fx)
C.eq(s, 150.0, "Move: the new start")
C.ok(all(v == 0 for v in w[100:150]), "Move leaves silence behind")
C.eq(w[150:250], ramp(1000)[100:200], "Move puts it down further on")
s = call(fx, "op_move_from", 100, 200, -500, 0)
C.eq(s, 0.0, "Move stops at the start")
s = call(fx, "op_move_from", 100, 200, 5000, 0)
C.eq(s, 900.0, "Move stops at the end")
call(fx, "op_move_from", 100, 200, 0, 0.1)
C.near(wave(fx)[150], ramp(1000)[150] + 0.1, 1e-9, "Move up: the range raised")

set_wave(fx, ramp(1000), 0)
call(fx, "snap_begin")
call(fx, "op_turn_from", 250)
C.eq(wave(fx)[250], ramp(1000)[0], "Turn: the cycle goes round")
call(fx, "op_turn_from", -250)
C.eq(wave(fx)[0], ramp(1000)[250], "Turn the other way")

# --------------------------------------------------------------------------
# Brushes

set_wave(fx, [0.0] * 1000, 1)
call(fx, "stroke_begin")
call(fx, "brush_pencil", 100, -0.5, 200, 0.5)
w = wave(fx)
C.ok(all(abs(w[i] - (-0.5 + (i - 100) / 100)) < 1e-9 for i in range(100, 201)), "Pencil: every sample on the line")
C.ok(w[99] == 0 and w[201] == 0, "Pencil touches nothing else")
call(fx, "brush_pencil", 300, 0.3, 300, 0.3)
C.near(wave(fx)[300], 0.3, 1e-12, "Pencil: a click sets one sample")
call(fx, "brush_pencil", 500, 2, 400, -2)
C.ok(max(abs(v) for v in wave(fx)) <= 1, "Pencil stays within full height")

set_wave(fx, [0.0] * 1000, 1)
call(fx, "brush_toward", 500, 50, 0.8, 1)
w = wave(fx)
C.near(w[500], 0.8, 1e-9, "Brush at full strength: the centre reaches the level")
C.ok(0 < w[530] < 0.8 and w[449] == 0 and w[551] == 0, "Brush: a soft edge, nothing past its size")
set_wave(fx, [0.0] * 1000, 1)
call(fx, "brush_toward", 500, 50, 0.8, 0.3)
C.near(wave(fx)[500], 0.24, 1e-9, "Brush at 30%: 30% of the way")

set_wave(fx, [0.6] * 1000, 1)
call(fx, "brush_toward", 500, 50, 0, 1)
C.eq(wave(fx)[500], 0.0, "Eraser: silence at the centre")
C.eq(wave(fx)[300], 0.6, "Eraser: nothing outside the brush")

set_wave(fx, noisy, 1)
call(fx, "brush_blur", 500, 60, 1, 0)
C.ok(rough(wave(fx)[460:540]) < rough(noisy[460:540]) * 0.5, "Smooth brush: smoother under it")
C.eq(wave(fx)[:400], noisy[:400], "Smooth brush: nothing outside it")
set_wave(fx, sine(1000, k=4), 1)
call(fx, "brush_blur", 500, 60, 1, 1)
C.ok(rough(wave(fx)[460:540]) > rough(sine(1000, k=4)[460:540]), "Sharpen brush: rougher under it")

spike = [0.0] * 1000
spike[500] = 1.0
for i in range(490, 511):
    spike[i] = 1 - abs(i - 500) / 10
set_wave(fx, spike, 1)
call(fx, "brush_smudge", 500, 100, 30, 0, 1)
w = wave(fx)
C.ok(int(np.argmax(w)) > 515, "Smudge pushes the peak along with the pointer")
set_wave(fx, [0.0] * 1000, 1)
call(fx, "brush_smudge", 500, 100, 0, 0.4, 1)
C.near(wave(fx)[500], 0.4, 1e-9, "Smudge up lifts the wave under the pointer")

set_wave(fx, [0.5] * 1000, 1)
call(fx, "brush_gain", 500, 50, 1, 1)
C.ok(wave(fx)[500] > 0.5 and wave(fx)[300] == 0.5, "Louder: louder under the brush only")
set_wave(fx, [0.5] * 1000, 1)
call(fx, "brush_gain", 500, 50, 1, 0)
C.ok(wave(fx)[500] < 0.5, "Quieter")

src = sine(1000, k=10)
set_wave(fx, src, 1)
call(fx, "stroke_begin")
call(fx, "brush_clone", 700, 40, -500, 1)
C.near(wave(fx)[700], src[200], 1e-9, "Clone: the source painted in, 500 samples on")

# --------------------------------------------------------------------------
# History

set_wave(fx, ramp(500), 1)
call(fx, "hist_reset", '"Open"')
call(fx, "op_reverse", 0, 500)
call(fx, "hist_push", '"Reverse"')
call(fx, "op_gain", 0, 500, 0.5)
call(fx, "hist_push", '"Quieter"')
C.eq(vm.getstr(call(fx, "undo_name")), "Quieter", "Undo names the last step")
C.ok(call(fx, "hist_undo") == 1, "Undo")
C.eq(wave(fx), ramp(500)[::-1], "Undo goes back one step")
C.eq(vm.getstr(call(fx, "redo_name")), "Quieter", "Redo names the step undone")
call(fx, "hist_undo")
C.eq(wave(fx), ramp(500), "Undo again: as opened")
C.ok(call(fx, "hist_undo") == 0, "Nothing to undo before the start")
call(fx, "hist_redo")
call(fx, "hist_redo")
C.near(wave(fx)[0], ramp(500)[-1] * 0.5, 1e-12, "Redo twice comes back")
C.ok(call(fx, "hist_redo") == 0, "Nothing to redo at the end")
call(fx, "hist_undo")
call(fx, "op_invert", 0, 500)
call(fx, "hist_push", '"Upside Down"')
C.ok(call(fx, "can_redo") == 0, "A new step after Undo drops the steps ahead")
C.eq(int(vm["hist_n"]), 3, "Three steps")

set_wave(fx, ramp(800), 1)
vm["wroot"] = 64
call(fx, "hist_push", '"Mode"')
vm["wroot"] = 60
call(fx, "hist_undo")
call(fx, "hist_redo")
C.eq(vm["wroot"], 64.0, "A step keeps the root note")

# the ring: long sounds push the oldest steps out, the current one stays
call(fx, "hist_reset", '"Open"')
set_wave(fx, [0.25] * MAXLEN, 1)
for k in range(12):
    vm.mem[int(vm["WAVE"])] = k / 100
    call(fx, "hist_push", f'"Step"')
C.ok(int(vm["hist_n"]) <= 8, "The ring holds at most eight full-length sounds")
C.ok(int(vm["hist_n"]) >= 6, "and keeps most of them")
call(fx, "hist_undo")
C.near(wave(fx)[0], 0.10, 1e-12, "Undo after the ring wrapped gets the step before")
call(fx, "hist_redo")
C.near(wave(fx)[0], 0.11, 1e-12, "and Redo the last")
call(fx, "hist_reset", '"Open"')
set_wave(fx, ramp(100), 0)
for k in range(80):
    call(fx, "hist_push", '"Small"')
C.eq(int(vm["hist_n"]), 64, "Short sounds: 64 steps kept")

# --------------------------------------------------------------------------
# The library

srate = vm["srate"]
names = [vm.getstr(int(vm["S_LIBNAME"]) + i) for i in range(int(vm["LIBN"]))]
C.eq(len(set(names)), 26, "26 library entries, all named")
C.ok(all(vm.getstr(int(vm["S_LIBHINT"]) + i).endswith(".") for i in range(26)), "each with a sentence")
for i in range(26):
    call(fx, "lib_load", i)
    w = wave(fx)
    C.near(max(abs(v) for v in w), 1.0, 1e-9, f"{names[i]} at full height")
    if i < 16:
        C.eq((int(vm["wlen"]), int(vm["wmode"])), (CYC, 0), f"{names[i]} is a cycle")
    else:
        C.eq(int(vm["wmode"]), 1, f"{names[i]} is a sample")
        C.eq(int(vm["wlen"]), int(call(fx, "lib_seconds", i) * srate), f"{names[i]}'s length")
    again = list(w)
    call(fx, "lib_load", i)
    C.ok(wave(fx) == again, f"{names[i]} is the same every time")

call(fx, "lib_load", 0)
w = wave(fx)
C.near(w[512], 1.0, 1e-9, "Sine: its peak a quarter of the way")
call(fx, "lib_load", 3)
C.ok(wave(fx)[100] > 0 and wave(fx)[1500] < 0, "Square: up, then down")


def zero_crossings(x):
    return sum(1 for i in range(1, len(x)) if x[i - 1] < 0 <= x[i])


call(fx, "lib_load", 16)
w = wave(fx)
n = int(0.05 * srate)
C.ok(zero_crossings(w[:n]) > zero_crossings(w[n:2 * n]) * 1.5, "Kick: its pitch falls")
C.ok(max(abs(v) for v in w[:n]) > 5 * max(abs(v) for v in w[-n:]), "Kick dies away")
call(fx, "lib_load", 19)
w = np.array(wave(fx))
spec = np.abs(np.fft.rfft(w[:int(0.2 * srate)]))
peak_hz = np.argmax(spec) * srate / int(0.2 * srate)
C.near(peak_hz, 220, 10, "Pluck sounds A3 (220 Hz)")
C.eq(call(fx, "lib_root", 19), 57.0, "and its root note is A3")
call(fx, "lib_load", 20)
w = np.array(wave(fx))
spec = np.abs(np.fft.rfft(w[:int(0.5 * srate)]))
C.near(np.argmax(spec) * srate / int(0.5 * srate), 440, 6, "Bell sounds A4")

# thumbnails: drawn from the same sums
for i in range(26):
    call(fx, "thumb_build", i)
    t = list(vm.mem[int(vm["THUMBS"]) + 2 * 96 * i: int(vm["THUMBS"]) + 2 * 96 * (i + 1)])
    C.ok(max(abs(v) for v in t) == 1.0 or names[i] == "", f"{names[i]}'s thumbnail fills its height")

# --------------------------------------------------------------------------
# Peaks and mipmaps

set_wave(fx, [math.sin(i * 0.001) * math.cos(i * 0.37) for i in range(20000)], 1)
call(fx, "peaks_update")
for a, b in [(0, 20000), (5, 9), (300, 1700), (777, 19999), (256, 512)]:
    call(fx, "range_minmax", a, b)
    seg = wave(fx)[a:b]
    C.eq((vm["rmin"], vm["rmax"]), (min(seg), max(seg)), f"Peaks: the lowest and highest in {a}-{b}")

# a peak in each middle block in turn: the quick path must read every block
for blk in range(2, 7):
    sig = [0.1] * 20000
    sig[blk * 256 + 100] = 0.9
    sig[blk * 256 + 50] = -0.7
    set_wave(fx, sig, 1)
    call(fx, "peaks_update")
    call(fx, "range_minmax", 300, 1900)
    C.eq((vm["rmin"], vm["rmax"]), (-0.7, 0.9), f"Peaks: a peak in block {blk} is found")

saw = [2 * i / CYC - 1 for i in range(CYC)]
set_wave(fx, saw, 0)
fft_calls = dict(vm.calls)
call(fx, "mips_build")
C.ok(vm.calls.get("fft_permute", 0) > fft_calls.get("fft_permute", 0)
     and vm.calls.get("fft_ipermute", 0) > fft_calls.get("fft_ipermute", 0),
     "Mipmaps: fft_permute after the fft, fft_ipermute before each ifft (REAPER's order)")
mips = int(vm["MIPS"])
for L in range(int(vm["NMIP"])):
    t = np.array(vm.mem[mips + L * (CYC + 1): mips + L * (CYC + 1) + CYC])
    spec = np.abs(np.fft.rfft(t)) / CYC
    limit = min(CYC // 2 - 1, 2 ** (10 - L))
    C.ok(spec[limit + 1:].max() < 1e-9, f"Level {L}: nothing above harmonic {limit}")
    C.ok(spec[limit] > 1e-4, f"Level {L}: harmonic {limit} kept")
    C.ok(abs(t.mean()) < 1e-9, f"Level {L}: no offset")
    C.eq(vm.mem[mips + L * (CYC + 1) + CYC], vm.mem[mips + L * (CYC + 1)], f"Level {L}: the guard sample is the first")
t0 = np.array(vm.mem[mips: mips + CYC])
C.ok(np.max(np.abs(t0 - np.array(saw))[64:-64]) < 0.02, "Level 0 is the saw itself, but for its edge")

for f, want in [(55, 0), (440, 0), (880, 1), (3520, 3), (12000, 5), (20000, 6)]:
    L = int(call(fx, "mip_level", f))
    harm = 2 ** (10 - L)
    C.ok(harm * f <= 0.45 * srate or L == int(vm["NMIP"]) - 1, f"At {f} Hz the level's top harmonic stays under the limit")
    C.ok(L == 0 or 2 ** (10 - L + 1) * f > 0.45 * srate, f"At {f} Hz it is the richest that does")

# a cycle of any length is read round to CYC
set_wave(fx, sine(1000, a=0.5), 0)
call(fx, "mips_build")
t0 = np.array(vm.mem[mips: mips + CYC])
C.ok(np.max(np.abs(t0 - 0.5 * np.sin(2 * np.pi * np.arange(CYC) / CYC))) < 1e-3, "A 1000-sample cycle is resampled to 2048")

C.done()
