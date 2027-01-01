# Audio Drawer

A JSFX for REAPER that draws sound: a waveform on a canvas, edited with
Photoshop's tools (move, select, pencil, brush, line, eraser, smooth,
sharpen, smudge, dodge and burn as Louder and Quieter, clone, hand, zoom),
its menus (Edit, Transform, Filter) and keys, started from a calculated
library or from audio dropped on the window or captured from the track,
and played from MIDI as a cycle (an oscillator) or a sample. **The user is
a musician, not a programmer - explain in those terms.**

Built in the house style of Good Idea (KallumS/Good-Idea) and its sister
repos: the colours, Apple's HIG as they read it, decision records, session
logs, tests that are proved to bite, a ReaPack index pinned to commits.
When in doubt, do what Good Idea does.

## Shape of it

| | |
| --- | --- |
| `effects/Audio Drawer.jsfx` | The effect: sliders, `@init`, `@block` (MIDI), `@sample` (voices, capture), `@gfx` (the window), `@serialize` (what a project keeps). Joins the three below. |
| `effects/ad_wave.jsfx-inc` | The wave: the memory map, every edit (`op_*`), every brush (`brush_*`), the history, the library (`lib_*`), thumbnails, peaks, mipmaps. **No `gfx_`, no `spl`.** |
| `effects/ad_voice.jsfx-inc` | The voices: MIDI, eight voices, cycle and sample playback, the envelope, capture. **No `gfx_`.** |
| `effects/ad_ui.jsfx-inc` | The window: colours, `px()`, widgets (`button`, `ui_slider`, `card`), menus, keys, the canvas and its tools, the panels, the message, the tooltip, import and Insert in Project. |
| `tests/eel.py` | An EEL2 interpreter and JSFX loader (0002). |
| `tests/gfx_mock.py` | `@gfx` drawn into a Pillow image; mouse, keys, drops and menus driven by the tests. |
| `tests/check.py` | `ok`, `eq`, `near`, `done`; `load`, `wave`, `set_wave`, `call` (any script function by name). |
| `tools/test.sh` | Every suite. |
| `tools/check_install.py` | After a release: fetches the README's ReaPack address and compares every file with the commit's. Needs the network, so not in `test.sh`. |
| `tools/bite.sh` | Breaks the code on purpose in a copy and runs a suite: proves a test bites. |
| `tools/shot.py` | Screenshots (the README's are made by it, at 200%). |
| `tools/backup.py` | The chat, from the session's transcript, as an `.odt` in `docs/` (as Good Idea keeps `Good Idea backup 041026.odt`): the user's messages and Claude's replies only. |
| `docs/Audio Drawer backup 021226.odt` | The first session's chat. |
| `docs/Audio Drawer backup 010127.odt` | The chat of 30 December 2026 to 1 January 2027: the outside review, its fixes, 1.3.1 and its copy in Kalibre. |
| `docs/decisions/` | Why things are the way they are. |
| `docs/sessions/` | What happened in a session. |
| `docs/HANDOVER.md` | The prompt to start a fresh session with. |

An import carries only `@init` (functions and constants): REAPER runs the
imports' `@init` before the main file's, and takes other sections from the
main file. The interpreter refuses anything else in an import.

## EEL2, as REAPER reads it

Read these before writing EEL2 here; each has bitten somewhere.

- **Precedence**, highest first: unary `- + !`, `^`, `% << >>`, `/`, `*`,
  `-`, `+`, `& | ~`, comparisons, `&& ||`, `?:`. So `a*b%c` is `a*(b%c)`
  and `-x^2` is `(-x)^2`. Parenthesise.
- `%` works on **absolute** integers: `-1 % 5` is 1. Keep what goes into
  `%` non-negative (`interp_wrap` folds first).
- `==` is within 0.00001; a value is true when `|x| >= 0.00001`.
- **A function must be defined before anything calls it** (WDL's
  compiler: "'name' undefined"), with the right number of arguments (at
  most 40). Imports come first, so the wave's and the voices' functions are
  there for the window. The interpreter holds both rules.
- **Never define a JSFX built-in**: `slider()` is REAPER's, so the
  window's is `ui_slider`. The interpreter refuses the others it knows.
- **A function's parameters and locals are its own storage**, kept between
  calls; no recursion. Globals are everything not in `local()`.
- `f(x)[3] = y` is not reliable: put the address in a local first.
- Strings: literals, `#named` (global), and numbered 0..1023. The library's
  names are 300+, its hints 340+, history names 400..463, tool names 500+,
  tool hints 520+.
- `gfx_getchar`: Ctrl/Cmd+A..Z are 1..26, and Tab is 9, Return 13,
  Backspace 8 - so check `mouse_cap & 4` before reading 1..26 as a
  shortcut (Ctrl+I and Tab are both 9). Multi-byte keys: `'del'`,
  `'left'`, `'rght'`, `'up'`, `'down'`. `mouse_cap`: 1 left, 2 right, 4
  Cmd (Mac) or Ctrl, 8 Shift, 16 Option/Alt.
- `gfx_showmenu` numbers items from 1, **skipping separators and submenu
  titles** (greyed items count): WDL's `PopulateMenuFromStr`. `m_item`
  keeps `MENUACT` in step; `gfx_mock.menu_items` numbers them the same
  way.
- `export_buffer_to_project(buf, n, nch, srate, track)` only from `@gfx`;
  `track` is 0-based; `get_host_placement()` is the FX's own track, or
  negative on the master or monitoring FX.
- `file_riff(h, nch, sr)` with `nch = 'rqsr'` and `sr = srate` asks REAPER
  (6.29+) to resample the file; the rate it returns is kept as `wrate`
  either way, so an older REAPER still plays it in tune.
- `@serialize` reads and writes the same lines: `file_avail(0) >= 0` while
  reading. Values go through **32-bit floats** (exact for integers below
  2^24).
- `ext_noinit = 1`, or `@init` runs at every play and the sound is lost;
  `@init` still runs when the sample rate changes, so it creates the first
  sound only when `!inited`.
- `fft`'s output is permuted: `fft_permute` after `fft`, `fft_ipermute`
  before `ifft`, scale by 1/size. Buffers sit on a 65536 boundary.

## The memory map (`wave_setup`)

| | | |
| --- | --- | --- |
| `WAVE` | 0 | the sound, `wlen` samples (at most `MAXLEN` = 2^19) |
| `SCR` | 524288 | scratch: a stroke's start (Clone), the brushes' working copy, `op_resize` |
| `CLIP` | 1048576 | the clipboard, `clen` |
| `CAP` | 1572864 | capture |
| `HIST` | 2097152 | the history ring, 4194304 samples |
| `FFTA`, `FFTB`, `MIPS`, `PEAKS`, `THUMBS`, `USER`, `TMP`, `HMETA`, `VOX`, `USERUSED`, `SUS`, `MQ` | 6291456.. | small tables |
| `SCR2` | 7340032 | a drag's start (Move, the handles: `snap_begin`/`snap_restore`), Sharpen, Duplicate |
| `UIMEM` | 7864320 | the window's: `CTL`, `CTLP` (controls, 6 each), `MENUACT` |

`options:maxmem=8388608`. A new table goes in the gap after `MEMTOP` and
before `SCR2`.

## The wave

- `wlen`, `wmode` (0 cycle, 1 sample), `wroot` (a sample's root note),
  `wrate` (the rate a sample was made at). Positions are sample indexes; a
  range is `[a, b)`.
- **Every edit calls `wave_touch(a, b)`**: it marks the peaks and the
  mipmaps dirty. A finished edit in the window calls `done(name)`: one
  history step, and the mipmaps at once.
- The window's edits work on `rng()`: the selection, or everything.
- **Drags redo from their start**: Move and the handles copy the sound to
  `SCR2` (`snap_begin`) and every frame put it back (`snap_restore`) and
  apply the whole drag again, so the drag can go either way and Esc can
  undo it. Brushes apply dab by dab along the pointer's path, a third of
  the brush apart.
- **History** (`hist_*`): each step keeps the whole sound after it, in a
  ring; when a new one would overlap, the oldest go. At least eight
  full-length sounds, at most 64 steps. `undo_name()` and `redo_name()`
  for the menu.
- **Mipmaps**: a cycle is resampled to `CYC` (2048) and kept 11 times with
  1024 ... 1 harmonics, DC removed, a guard sample at the end. Rebuilt
  after every edit, every third frame during a stroke.
- **The library** is sums (`lib_shape`, `lib_sound`), noise from
  `hash01(n)` - the same every time. 16 shapes, 10 sounds, `LIBN` = 26;
  the user's eight cycles are entries `LIBN + k` for thumbnails.

## The voices

`voice_block` in `@block`: a new mode or length stops the voices (first),
then the window's Stop and Play (`aud_stop`, `aud_req`), then MIDI, every
event passed on with `midisend` and the voices' own - note on, note off
(held by its channel's sustain pedal, `SUS`), CC 64, CC 120/123 (their
channel's) - kept in `MQ`. `voice_tick` in `@sample`: plays the events due
at this sample (`midi_due`, 0009), then each voice's linear
attack and release; a cycle from its mipmap level (chosen at note on by
`mip_level`), a sample at `2^((note - wroot)/12) * wrate / srate`.
`voices_on` and `last_voice` tell the window what plays. The track's audio
passes through.

**Capture** (`capture_tick`): armed (1), it starts when `play_state` is 1
or 5 (recording), records into `CAP` (2), and stops (3) when REAPER stops
or `CAP` is full; the window's `capture_finish` takes it from there.

## The window

Immediate mode: everything is drawn and its input read every frame in
`ui_frame`. Rules for new code, the same as Good Idea's (0007):

- **Every size through `px()`** (text size × retina). Controls 28 tall,
  12 apart. `bw(label)` is a button's least width.
- **Every control through `button`, `ui_slider` or `card`**: they draw, take
  the mouse and the keyboard focus, show their tooltip, and list
  themselves in `CTL` (for Tab and for the tests). A control is drawn only
  where it `fits()` whole, between `clip_t` and `clip_b`.
- **Every colour is a `C_` name** from `docs/COLOUR.md`; the test fails on
  any other. Text 7:1 on its ground; `C_DIM` for secondary text,
  `C_WARN_TEXT` for warnings, `C_DISABLED` only for disabled labels.
- **Text in a fixed width through `wrap_text`.**
- **Messages through `say(text, warn)`**: what happened, then what to do.
- **Words**: Apple's (title case on buttons and menu items, sentence case
  and full stops in hints and messages, curly quotes, em dashes, "…" for
  more). Shortcuts in menus after a tab, through `key_label`, which says
  Cmd on a Mac (`is_mac`: SystemVersion.plist opens) and Ctrl elsewhere.
- **Every action goes through `do_action(A_...)`**: menus, keys and
  buttons share it.
- Layout: wide - tools, canvas, library side by side; narrow (`stacked`)
  - canvas across the top, tools and library under it; each panel
  scrolls with the wheel. The view (`view_a`, `view_spp`) follows the
  sound's length while it is fitted, and holds still during a drag.

## Tests

```
tools/test.sh
AUDIO_DRAWER_SAY=1 python3 tests/test_wave.py    # passing checks too
```

| | |
| --- | --- |
| `test_wave.py` | Every edit, brush and length-changing edit by what it promises; the history (names, undo, redo, the ring with full-length sounds, 64 short steps); all 26 library entries (full height, cycle or sample, length, the same every time; the kick's falling pitch, the pluck's A3, the bell's A4); thumbnails; peaks against brute force (a peak in each block); mipmaps (nothing above each level's harmonic, the harmonic kept, no DC, the guard sample, REAPER's permute order); which level a note gets. |
| `test_voice.py` | Pitch of a cycle at A4, A2, middle C and drawn at 300 samples; no aliasing from a saw at C8; a sample exactly as drawn on its root, twice as fast an octave up, the pluck in tune, a 24 kHz sample in tune; Loop; attack, release, velocity, volume; eight voices, the oldest stolen; the sustain pedal; channels; All Notes Off; MIDI and audio through; Play and Stop; capture (waits, records, stops, recording counts); what a project keeps, @init again, nonsense clamped. |
| `test_runner.py` | `tools/test.sh` itself, with stand-in suites: one that fails, crashes or is missing makes it fail; `near()` refuses a NaN. |
| `test_ui.py` | Apple's HIG on every state (colours from the scheme, text 7:1 from the pixels under it, nothing off the window, controls 28 tall, none overlapping, labels fitting) at 100-200% and in small windows; every tool on the canvas; undo keys; the handles; Move; Hand, Zoom, the wheel; Esc; every tool key and group; every shortcut; Esc's order; Tab round every control, the ring, Return, Space, arrows; text size keys; every menu item doing what it says; Insert in Project (cycle, sample, master); capture; the library (every entry, Mine, full, remove); drag and drop (stereo, missing, not audio, too long); the bar over the canvas; Mac and Windows wording. |

**Prove a test bites** (`tools/bite.sh "what" test_x.py "r(path, old,
new)"`): a sabotage must change behaviour; a MISSED is a gap or a dead
sabotage - find which. 38 sabotages were run on 1.0; "peaks skip a block"
was missed at first (the test's signal had no peak in the middle blocks)
and a test now puts one in each.

## Releasing

As Good Idea: `index.xml` pins every file to a commit. A release is: tests
pass, sabotages bite, bump `version:` in `Audio Drawer.jsfx`, a decision
record where a choice was made, this file, the README, the day's session
log; commit the code; add a `<version>` pinned to that commit with a
changelog in the musician's words; commit; push to both branches,
`ccr-b3194c5b-duj9aq` (the default) and `main` (the README's install
address), or some musicians won't see it. Never edit a published
`<version>`. ReaPack keys the package by its name: do not rename `Audio
Drawer.jsfx`.

## What has been learned

- **A test helper can lie.** The mock first re-sorted MIDI events at the
  same offset, so a note off came before its note on; it now keeps their
  order. `click()` first used last frame's positions after a message went
  away; it now draws a frame first.
- **Order inside `voice_block` matters**: the mode-change check first
  killed the voice Play had just started. A test caught it.
- **Look where the case lives**: the peaks test missed a skipped block
  until a peak was put in each block.
- **The view must hold still under a drag** that changes the length, or
  the handle runs away from the pointer.
- **Double-clicks need the same tool**: a Zoom click then a Hand press
  read as a double-click.
- **The interpreter must be as strict as REAPER.** It first looked user
  functions up when called, so `op_fill_shape` calling `lib_shape` (defined
  later) and a user function named `slider` (REAPER's own) passed here and
  would have stopped the effect loading in REAPER. Both are refused now.
- Building third-party code (ysfx) was refused in this container; reading
  WDL's source for the semantics was not.
- **No exponents in numbers.** `1e30` stopped 1.0 compiling: WDL's EEL2
  reads digits and an optional point, then stops, so `e30` is a stray
  name and the line a syntax error. Found when Kalibre loaded the effect
  with ysfx (REAPER's own EEL2); the interpreter refuses an exponent now,
  and 1.0.1 writes `10^30`.
- **A drawn wave is full height.** At Volume 0 dB one note alone was
  about -5 dBFS RMS, too loud in Kalibre's UAT mix; 1.0.2 starts at
  -10 dB. Tests that measure levels as drawn set 0 dB themselves.

**Not yet run in REAPER.** 1.0 has passed every test here, but no one has
loaded it in REAPER yet. When the user does, what they report comes first:
REAPER's compiler, LICE's drawing and the audio thread are only checked
there.

**Left open** (none asked for yet): layers; a pitch-preserving time
stretch (Stretch changes pitch, as a tape would); stereo; per-voice
filters; saving to a file (a JSFX cannot write one; Insert in Project and
REAPER's render do it); editing the root note by ear (an automatic pitch
detection for imported audio); keeping long samples in Mine.

## Themes and fades

The window is drawn in one of twenty themes, chosen in View → Theme (0008),
and what a click changes fades. The `kt_…` functions hold both. Colours stay
written in the house scheme and are turned as they're set, so **every new
`gfx_set` or `gfx_r = …` goes through the function that ends with
`kt_turn()`**. `kt_begin()` starts a frame and `kt_end()` ends it; images 126
and 127 are theirs. New sliders go after Theme and Fades. `kt_host` set by the
host (Kalibre) means it does both itself. The code is the same in the whole
family: change it everywhere or nowhere.

## The sample rate

`srate` is watched in `@block` as well as in `@init`: with `ext_noinit`,
REAPER's documentation says not to rely on `@init` running when it changes.
`voice_rate` keeps held notes at their pitch.
