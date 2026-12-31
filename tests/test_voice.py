"""The voices: MIDI in, the pitch of a cycle and a sample, envelopes,
polyphony, the sustain pedal, capture, and what a project keeps.

    python3 tests/test_voice.py
"""

import math

import numpy as np

import check as C
from check import call, wave, set_wave

SR = 48000


def fresh(volume=0.0):
    """The effect, its Volume at 0 dB unless asked, so levels are as drawn
    (it starts at -10 dB: checked below)."""
    fx = C.load(srate=SR)
    if volume is not None:
        fx.vm["slider1"] = volume
    return fx, fx.vm


def play(fx, n, midi=(), inputs=None, block=256):
    """n samples out, in blocks; midi = [(sample, m1, m2, m3)]."""
    L = []
    pos = 0
    midi = list(midi)
    while pos < n:
        b = min(block, n - pos)
        ev = [(t - pos, m1, m2, m3) for (t, m1, m2, m3) in midi if pos <= t < pos + b]
        ins = None
        if inputs is not None:
            ins = (inputs[0][pos:pos + b], inputs[1][pos:pos + b])
        l, r = fx.block(b, inputs=ins, midi=ev)
        L.extend(l)
        pos += b
    return np.array(L)


def pitch(x, sr=SR):
    w = x * np.hanning(len(x))
    spec = np.abs(np.fft.rfft(w, 8 * len(x)))
    return np.argmax(spec) * sr / (8 * len(x))


# --------------------------------------------------------------------------
# It starts at -10 dB: a drawn cycle is full height, and at 0 dB one note
# alone was too loud in a mix (Kalibre's UAT, 3 December)

fx, vm = fresh(volume=None)
C.near(vm["slider1"], -10, 1e-9, "Volume starts at -10 dB")
out = play(fx, 9600, [(0, 0x90, 69, 127)])
C.near(np.max(np.abs(out[2400:])), 10 ** (-10 / 20), 0.02, "a full-height cycle at full velocity peaks at -10 dB")

# --------------------------------------------------------------------------
# A cycle plays at the note's pitch

fx, vm = fresh()
out = play(fx, 9600, [(0, 0x90, 69, 100)])
C.near(pitch(out[2400:9600]), 440, 2, "A4 plays a sine at 440 Hz")
C.near(np.max(np.abs(out[2400:])), 100 / 127, 0.02, "at the note's velocity")
out = play(fx, 9600, [(0, 0x80, 69, 0)])
C.ok(np.max(np.abs(out[-2000:])) < 1e-9, "Note off: silence once the release is over")
C.ok(np.max(np.abs(out[:200])) > 0.3, "the release fades, it does not cut")
C.ok(vm["voices_on"] == 0, "no voice left sounding")

fx, vm = fresh()
out = play(fx, 9600, [(0, 0x90, 45, 127)])
C.near(pitch(out[2400:]), 110, 1, "A2 at 110 Hz")
fx, vm = fresh()
out = play(fx, 4800, [(0, 0x90, 60, 127)])
C.near(pitch(out[1200:]), 261.63, 2, "Middle C at 261.6 Hz")

# a cycle drawn at any length plays at the note's pitch
fx, vm = fresh()
set_wave(fx, [0.9 * math.sin(2 * math.pi * i / 300) for i in range(300)], 0)
call(fx, "mips_build")
out = play(fx, 9600, [(0, 0x90, 69, 127)])
C.near(pitch(out[2400:]), 440, 2, "A 300-sample cycle still plays 440 Hz at A4")

# high notes do not alias: a saw at C8 has nothing above the Nyquist folded back
fx, vm = fresh()
call(fx, "lib_load", 2)
call(fx, "mips_build")
out = play(fx, 9600, [(0, 0x90, 108, 127)])
f0 = 440 * 2 ** ((108 - 69) / 12)
spec = np.abs(np.fft.rfft(out[1200:9392] * np.hanning(8192)))
freqs = np.arange(len(spec)) * SR / 8192
harm = np.zeros_like(spec, dtype=bool)
for k in range(1, 8):
    harm |= np.abs(freqs - k * f0) < 60
C.ok(spec[~harm].max() < spec[harm].max() * 0.01, "A saw at C8: only its own harmonics, nothing folded back")

# --------------------------------------------------------------------------
# A sample plays at its own pitch on its root note

fx, vm = fresh()
call(fx, "lib_load", 16)        # the kick: 0.5 s
n = int(vm["wlen"])
vm["slider3"] = 0
out = play(fx, n + 1000, [(0, 0x90, 60, 127)])
src = np.array(wave(fx))
C.ok(np.max(np.abs(out[200:n - 10] - src[200:n - 10])) < 1e-6, "On its root note a sample plays exactly as drawn")
C.ok(np.max(np.abs(out[n + 300:])) == 0, "and stops at its end")

fx, vm = fresh()
call(fx, "lib_load", 16)
vm["slider3"] = 0
out = play(fx, n + 1000, [(0, 0x90, 72, 127)])
nz = np.nonzero(np.abs(out) > 1e-9)[0]
C.near(nz[-1], n / 2, 300, "An octave up it plays twice as fast")

fx, vm = fresh()
call(fx, "lib_load", 19)        # the pluck, root A3
out = play(fx, 9600, [(0, 0x90, 57, 127)])
C.near(pitch(out[1000:9600]), 220, 4, "The pluck on A3 sounds A3")
fx, vm = fresh()
call(fx, "lib_load", 19)
out = play(fx, 9600, [(0, 0x90, 69, 127)])
C.near(pitch(out[1000:9600]), 440, 6, "The pluck on A4 sounds A4")

# a sample made at another rate keeps its pitch
fx, vm = fresh()
call(fx, "lib_load", 19)
vm["wrate"] = 24000
out = play(fx, 9600, [(0, 0x90, 57, 127)])
C.near(pitch(out[1000:9600]), 110, 3, "Recorded at 24 kHz, played at 48 kHz: an octave lower, as it was recorded")

# looping
fx, vm = fresh()
set_wave(fx, [0.5] * 1000, 1)
vm["slider4"] = 1
out = play(fx, 4000, [(0, 0x90, 60, 127)])
C.ok(np.min(out[500:4000]) > 0.45, "Loop On: the sample goes round while the note is held")
vm["slider4"] = 0
fx, vm = fresh()
set_wave(fx, [0.5] * 1000, 1)
out = play(fx, 4000, [(0, 0x90, 60, 127)])
C.ok(np.max(np.abs(out[1100:])) == 0, "Loop Off: it plays once")

# --------------------------------------------------------------------------
# Envelopes, velocity, polyphony, sustain, MIDI through

fx, vm = fresh()
vm["slider2"] = 100      # 100 ms attack
out = play(fx, 9600, [(0, 0x90, 69, 127)])
C.ok(np.max(np.abs(out[:480])) < 0.15, "Attack: quiet in the first 10 ms of a 100 ms attack")
C.ok(np.max(np.abs(out[4800:])) > 0.95, "full after it")

fx, vm = fresh()
a = play(fx, 4800, [(0, 0x90, 69, 127)])
fx, vm = fresh()
b = play(fx, 4800, [(0, 0x90, 69, 32)])
C.near(np.max(np.abs(b[2400:])) / np.max(np.abs(a[2400:])), 32 / 127, 0.01, "Velocity sets the level")

fx, vm = fresh()
vm["slider1"] = -6.0206
a = play(fx, 4800, [(0, 0x90, 69, 127)])
C.near(np.max(np.abs(a[2400:])), 0.5, 0.01, "Volume -6 dB halves it")

fx, vm = fresh()
play(fx, 512, [(0, 0x90, 60 + k, 100) for k in range(10)])
C.eq(int(vm["voices_on"]), 8, "Eight voices at most")
notes = sorted(int(vm.mem[int(vm["VOX"]) + 16 * v + 1]) for v in range(8))
C.eq(notes, list(range(62, 70)), "The two oldest notes give way")

fx, vm = fresh()
vm["slider3"] = 1
play(fx, 512, [(0, 0xB0, 64, 127), (0, 0x90, 60, 100), (100, 0x80, 60, 0)])
play(fx, 4800)
C.eq(int(vm["voices_on"]), 1, "Sustain pedal: a released note holds")
play(fx, 4800, [(0, 0xB0, 64, 0)])
C.eq(int(vm["voices_on"]), 0, "and lets go with the pedal")

fx, vm = fresh()
vm["slider3"] = 1
play(fx, 512, [(0, 0x90, 60, 100), (0, 0x91, 64, 100)])
play(fx, 512, [(0, 0x81, 60, 0)])
C.eq(int(vm["voices_on"]), 2, "A note off on another channel leaves the note on")
play(fx, 4800, [(0, 0xB0, 123, 0)])
C.eq(int(vm["voices_on"]), 1, "All Notes Off ends its own channel's notes")
play(fx, 4800, [(0, 0xB1, 123, 0)])
C.eq(int(vm["voices_on"]), 0, "and the other's on the other")

fx, vm = fresh()
fx.midi_out = []
play(fx, 256, [(0, 0x90, 60, 100), (0, 0xB0, 1, 64), (0, 0xE0, 0, 64)])
C.eq(len(fx.midi_out), 3, "MIDI passes through to the next FX")

# --------------------------------------------------------------------------
# Each event plays at its own sample, whatever the buffer size

fx, vm = fresh()
set_wave(fx, [0.5] * 4000, 1)       # heard from its first sample
vm["slider2"] = 0
out = play(fx, 1024, [(192, 0x90, 60, 127)])
C.eq(int(np.nonzero(out)[0][0]), 192, "A note at sample 192 of the block sounds from sample 192")

show = [(5, 0x90, 60, 100), (5, 0x91, 67, 90), (64, 0x90, 72, 127), (192, 0x80, 72, 0),   # a short note
        (300, 0xB0, 64, 127), (310, 0x80, 60, 0), (700, 0xB0, 64, 0), (700, 0x90, 60, 80),   # the pedal
        (900, 0x90, 64, 100), (900, 0x80, 64, 0), (1300, 0xB1, 123, 0), (1500, 0xB0, 120, 0)]
takes = {}
for block in (1, 64, 256, 1024):
    fx, vm = fresh()
    vm["slider3"] = 5
    takes[block] = play(fx, 2048, show, block=block)
for block in (64, 256, 1024):
    C.ok(np.array_equal(takes[block], takes[1]), f"The same performance is the same sound in blocks of {block}")
fx, vm = fresh()
C.ok(np.max(np.abs(play(fx, 1024, [(64, 0x90, 69, 100), (192, 0x80, 69, 0)], block=1024))) > 0.5,
     "A note that starts and ends in one block is heard")

fx, vm = fresh()
fx.midi_out = []
ev = [(3, 0x90, 60, 100), (3, 0xE0, 0, 64), (90, 0x80, 60, 0), (200, 0xB0, 1, 5)]
fx.block(256, midi=ev)
C.eq([tuple(e) for e in fx.midi_out], ev, "MIDI passes through in its order, at its own times")

fx, vm = fresh()
vm["slider3"] = 1
n_ev = 3 * int(vm["MQMAX"])
fx.midi_out = []
play(fx, 256, [(0, 0x90, 60, 100), (0, 0x90, 72, 100)] + [(10, 0xB0, 64, 127 * (k % 2)) for k in range(n_ev + 1)] + [(20, 0x80, 60, 0)])
play(fx, 600)
C.eq(int(vm["voices_on"]), 1, "Far more events than a block keeps: none is lost, the first note on nor the last note off")
C.eq(len(fx.midi_out), n_ev + 4, "and all are passed on")

fx, vm = fresh()
fx.block(64, midi=[(100, 0x90, 60, 100)])
fx.block(64)
C.eq(int(vm["voices_on"]), 1, "An event timed past the block's end plays in the next")

# --------------------------------------------------------------------------
# The pedal and All Notes Off belong to their own channel

fx, vm = fresh()
vm["slider3"] = 1
play(fx, 512, [(0, 0xB0, 64, 127), (0, 0x91, 69, 100), (100, 0x81, 69, 0)])
play(fx, 600)
C.eq(int(vm["voices_on"]), 0, "The pedal on channel 1 doesn't hold channel 2's notes")
play(fx, 512, [(0, 0xB1, 64, 127), (0, 0x90, 60, 100), (0, 0x91, 69, 100), (50, 0x80, 60, 0), (50, 0x81, 69, 0)])
play(fx, 600)
C.eq(int(vm["voices_on"]), 2, "both down: each holds its own")
play(fx, 600, [(0, 0xB0, 64, 0)])
C.eq(int(vm["voices_on"]), 1, "channel 1's coming up leaves channel 2's note held")
play(fx, 600, [(0, 0xB1, 64, 0)])
C.eq(int(vm["voices_on"]), 0, "channel 2's lets it go")
for cc in (120, 123):
    fx, vm = fresh()
    vm["slider3"] = 1
    play(fx, 600, [(0, 0x90, 60, 100), (0, 0x91, 69, 100), (100, 0xB0, cc, 0)])
    C.eq(int(vm["voices_on"]), 1, f"CC {cc} on channel 1 leaves channel 2's note playing")
    vm["aud_stop"] = 1
    play(fx, 600)
    C.eq(int(vm["voices_on"]), 0, "the window's Stop ends every channel's")
    vm["aud_req"] = 1
    play(fx, 256)
    play(fx, 600, [(0, 0xB0, cc, 0)])
    C.eq(int(vm["voices_on"]), 0, f"CC {cc} ends the window's Play, as REAPER's stop always has")

# --------------------------------------------------------------------------
# The sample rate changes with no @init: a held note keeps its pitch

for lib, note, hz, what in ((0, 69, 440, "cycle"), (19, 69, 440, "sample")):
    fx, vm = fresh()
    call(fx, "lib_load", lib)
    call(fx, "mips_build")
    play(fx, 1024, [(0, 0x90, note, 127)])
    vm["srate"] = 96000.0
    out = play(fx, 9600)
    C.near(pitch(out[1000:], 96000), hz, 6, f"48 to 96 kHz under a held note: the {what} keeps its pitch")
    if not lib:
        mip = vm.mem[int(vm["VOX"]) + 16 * int(vm["last_voice"]) + 8]
        C.eq(mip, call(fx, "mip_level", 440.0), "and has the harmonics the new rate allows")

# input passes through
fx, vm = fresh()
ins = (list(np.linspace(-0.5, 0.5, 512)), list(np.linspace(0.5, -0.5, 512)))
out = play(fx, 512, inputs=ins)
C.ok(np.allclose(out, ins[0]), "The track's audio passes through")

# the window's Play
fx, vm = fresh()
vm["aud_req"] = 1
out = play(fx, 4800)
C.near(pitch(out[1200:]), 261.63, 2, "Play: a cycle at middle C")
vm["aud_stop"] = 1
play(fx, 48000)
C.eq(int(vm["voices_on"]), 0, "Stop")

fx, vm = fresh()
call(fx, "lib_load", 16)
vm["wroot"] = 62
vm["aud_req"] = 1
play(fx, 256)
C.eq(vm.mem[int(vm["VOX"]) + 16 * int(vm["last_voice"]) + 1], 62.0, "Play: a sample on its root note")

# a change of mode or length stops what was playing on the old one
fx, vm = fresh()
play(fx, 256, [(0, 0x90, 60, 100)])
vm["wmode"] = 1
play(fx, 256)
C.eq(int(vm["voices_on"]), 0, "Switching Cycle to Sample stops the notes")

# --------------------------------------------------------------------------
# Capture

fx, vm = fresh()
vm["cap_state"] = 1
sig = [0.3 * math.sin(i / 7) for i in range(3000)]
play(fx, 1000, inputs=(sig, sig))
C.eq(int(vm["cap_state"]), 1, "Capture waits for REAPER to play")
vm["play_state"] = 1
play(fx, 3000, inputs=(sig, sig))
C.eq(int(vm["cap_state"]), 2, "and records while it plays")
vm["play_state"] = 0
play(fx, 256)
C.eq(int(vm["cap_state"]), 3, "Stop ends it")
C.eq(int(vm["cap_pos"]), 3000, "3000 samples captured")
cap = list(vm.mem[int(vm["CAP"]): int(vm["CAP"]) + 3000])
C.ok(max(abs(a - b) for a, b in zip(cap, sig)) < 1e-12, "Exactly what came in")
fx.gfx.frame(mouse=(0, 0), cap=0)
C.eq((int(vm["wlen"]), int(vm["wmode"]), int(vm["cap_state"])), (3000, 1, 0), "The window takes it as a sample")
C.ok(max(abs(a - b) for a, b in zip(wave(fx), sig)) < 1e-12, "the captured sound in the canvas")
C.eq(vm.getstr(call(fx, "undo_name")), "Capture", "one step: Capture")

fx, vm = fresh()
vm["cap_state"] = 1
vm["play_state"] = 5
play(fx, 256, inputs=([0.1] * 256, [0.1] * 256))
C.eq(int(vm["cap_state"]), 2, "Capture records while REAPER records too")

# --------------------------------------------------------------------------
# What a project keeps

fx, vm = fresh()
call(fx, "lib_load", 19)
vm["wroot"] = 64
vm["ui_text"] = 1.5
vm["tool"] = 8
vm["bsize"] = 40
vm["bstrength"] = 33
vm["lib_tab"] = 1
vm.mem[int(vm["USERUSED"]) + 2] = 1
for i in range(int(vm["CYC"])):
    vm.mem[int(vm["USER"]) + 2 * int(vm["CYC"]) + i] = math.sin(i / 100)
before = wave(fx)
data = fx.save()
C.ok(len(data) > len(before), "Saved: the sound and the rest")

fx2, vm2 = fresh()
fx2.load(data)
C.eq(int(vm2["wlen"]), len(before), "Opened: the length")
C.ok(max(abs(a - b) for a, b in zip(wave(fx2), before)) < 1e-6, "Opened: the sound, to 32-bit accuracy")
C.eq((vm2["wmode"], vm2["wroot"], vm2["ui_text"], vm2["tool"], vm2["bsize"], vm2["bstrength"], vm2["lib_tab"]),
     (1.0, 64.0, 1.5, 8.0, 40.0, 33.0, 1.0), "Opened: how it plays and the window's choices")
C.eq(vm2.mem[int(vm2["USERUSED"]) + 2], 1.0, "Opened: the user's library")
C.near(vm2.mem[int(vm2["USER"]) + 2 * 2048 + 300], math.sin(3), 1e-6, "with its wave")
C.eq(vm2.mem[int(vm2["USERUSED"]) + 1], 0.0, "and its empty slots empty")
C.eq((int(vm2["hist_n"]), vm2.getstr(call(fx2, "undo_name"))), (1, "Open"), "History starts again at Open")

# @init again (a new sample rate) keeps the sound
fx, vm = fresh()
call(fx, "lib_load", 2)
before = wave(fx)
fx.run("init")
C.eq(wave(fx), before, "@init again keeps the sound")
C.eq(vm["ext_noinit"], 1.0, "and @init does not run at every play")

# nonsense in a saved state is put right
fx, vm = fresh()
data = fx.save()
data[1] = 10 ** 9   # wlen
fx2, vm2 = fresh()
fx2.load(data[:6] + [0.0] * 10)
C.ok(2 <= vm2["wlen"] <= vm2["MAXLEN"], "A length out of range is clamped")

C.done()
