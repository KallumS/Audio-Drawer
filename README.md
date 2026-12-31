# Audio Drawer

Draw a sound, for REAPER. Audio is a waveform, and a waveform can be drawn:
paint it, erase it, smudge it, stretch it, flip it, copy and paste it, with
tools like Photoshop's - then play it from your keyboard.

![Audio Drawer: tools on the left, the wave in the middle, the library on the right](docs/images/audio-drawer-brush.png)

Start from a blank canvas, from one of 26 shapes and sounds in the library,
or from your own audio: drop a file on the window, or capture what plays
through the track. Every change is heard straight away, even while a note
is held.

## Two ways to play a wave

- **Cycle** - the wave is one turn of an oscillator. Every note you play
  repeats it at that note's pitch, so a drawn shape becomes an instrument.
  Draw it at any length; it always plays in tune. High notes stay clean:
  Audio Drawer keeps eleven versions of each cycle with fewer and fewer
  harmonics, and plays the richest one that stays under what the sample
  rate can carry.
- **Sample** - the wave plays once, at its own speed on its root note (the
  note that plays it as drawn), faster and higher above it, slower and
  lower below. **Loop** plays it round while the note is held.

Eight notes at once, with the sustain pedal. **Volume** starts at -10 dB
(a drawn wave is full height, so at 0 dB one note alone fills the meter).
**Volume**, **Attack** and **Release** are REAPER sliders too, so they can
be automated. MIDI and the
track's audio pass through.

## The tools

Photoshop's tools, with Photoshop's keys, for sound:

| | Key | What it does to the wave |
| --- | --- | --- |
| **Move** | V | Drags the selection along, leaving silence behind. With nothing selected, turns the whole wave round. |
| **Select** | M | Drag across the wave to choose part of it. Drag the selection's right edge to **stretch or squeeze** it in time; drag its top or bottom edge to **enlarge or shrink** it. |
| **Pencil** | N | Draws exactly where you drag. |
| **Brush** | B | Paints toward the pointer with a soft edge. |
| **Line** | U | A straight line from where you start to where you let go. |
| **Eraser** | E | Paints toward silence. |
| **Smooth** | R | Rounder and darker under the brush. |
| **Sharpen** | Shift+R | Edgier and brighter. |
| **Smudge** | Shift+R | Pushes the wave along with the pointer - sideways (a warp in time) and up or down. |
| **Louder** | O | Louder under the brush (Photoshop's Dodge). |
| **Quieter** | Shift+O | Quieter under the brush (Burn). |
| **Clone** | S | Option-click (Alt-click) where to copy from, then paint it in somewhere else. |
| **Hand** | H | Moves along a zoomed-in wave; double-click to see all of it. |
| **Zoom** | Z | Click to zoom in, Option-click (Alt-click) to zoom out. The scroll wheel zooms too. |

`[` and `]` change the brush's size, the number keys its strength (1 for
10%, 0 for 100%), and Shift with a tool's key steps through its group - as
in Photoshop.

## The menus

- **Edit** - Undo and Redo (every stroke is one step, named: "Undo Brush"),
  Cut, Copy, Paste, Paste Into (fills the selection, stretched to fit),
  Duplicate, Clear to Silence (Delete), Delete Time (Shift+Delete), Crop to
  Selection, Fill (with the chosen shape, four turns of it, or noise),
  Select All, Deselect.
- **Transform** - Reverse (flip horizontal: plays backwards), Upside Down
  (flip vertical), Stretch to Twice as Long, Squeeze to Half as Long,
  Louder, Quieter, Full Height (normalize), Shift Phase a Quarter (rotate),
  Mirror, Center on the Middle Line.
- **Filter** - Smooth, Sharpen, Add Noise, Saturate, Pinch, Clip, Fold,
  Rectify, Posterize (fewer levels, like an old sampler's few bits), Mosaic
  (a lower sample rate), Ripple, Fade In, Fade Out, Make Seamless (the end
  bends to meet the start, so a loop doesn't click).
- **File** - New Cycle, New Sample, Capture from Track…, Insert in Project,
  Keep Wave in Library.
- **View** - Zoom In (=), Zoom Out (-), Show the Whole Sound (F), and Text
  Size, 100% to 200% (Cmd+= and Cmd+-, Ctrl on Windows).
- **View → Theme**: the window in any of Kalibre's twenty colour themes:
  Midnight Yellow (as it always was), Violet Lime, Crimson Night, Obsidian,
  Silver Lagoon, Cobalt Flare, Emerald Glow, Ember Gold, Frostbite, Copper
  Tide, Plum Gold, Pebble Lemon, Graphite Tangerine, Gunmetal Blue, Slate
  Mint, Ink Azure, Chalk Apricot, Concrete Green, Steel Turquoise and Linen
  Meadow. Silver Lagoon, Pebble Lemon, Chalk Apricot, Concrete Green and Linen
  Meadow are the light ones.
- What a click changes in the window passes from how it was to how it is,
  instead of jumping. **Fades** in the same menu turns them off.

Everything works on the selection, or on the whole wave when nothing is
selected.

## The library

Nothing in it is a recording: each entry is calculated from how such a
sound is made, so it is the same every time.

- **Shapes** - Sine, Triangle, Saw, Square, Pulse 25% and 10%, Soft Saw,
  Organ (drawbar harmonics), Reed (a clarinet's odd harmonics), Voice Ah
  (the formants of a sung "ah"), FM, Folded, Sync, Stairs, Half Sine and a
  Noise Cycle.
- **Sounds** - Kick, Snare, Hi-Hat, Pluck, Bell, Pad, Riser, Zap, Clap and
  Tom.
- **Mine** - up to eight of your own cycles, kept with **Keep Current
  Wave**. They are saved with the project, and in any preset you save
  (REAPER's + button over the FX), which is how to take them to another
  project.

![A bell from the library, played as a sample, with part of it selected](docs/images/audio-drawer-sample.png)

## Getting sound in and out

- **Drop a file** - a WAV, AIFF, FLAC, MP3 or OGG - onto the window. It
  comes in as a sample, mixed to mono, at the project's sample rate. The
  canvas holds up to 2^19 samples (10.9 seconds at 48 kHz).
- **File > Capture from Track…** - then play the project: whatever plays
  through this track is recorded into the canvas until you stop.
- **Insert in Project** - puts the sound on this track as an audio item. A
  cycle goes in as two seconds of middle C.

The sound, how it plays and your library are saved with the project.

## Installing

Needs REAPER 7.

With ReaPack: **Extensions > ReaPack > Import repositories…**, paste

    https://raw.githubusercontent.com/KallumS/Audio-Drawer/main/index.xml

then **Extensions > ReaPack > Browse packages**, find **Audio Drawer** and
install it.

By hand: copy the four files in `effects/` into one folder in REAPER's
`Effects` folder (Options > Show REAPER resource path), then add **JS:
Audio Drawer** to a track's FX.

## How it is made

A JSFX (REAPER's own effect language, EEL2), in four files: the wave and
its edits (`ad_wave.jsfx-inc`), the voices (`ad_voice.jsfx-inc`), the
window (`ad_ui.jsfx-inc`) and the effect that joins them. The window
follows Apple's Human Interface Guidelines, in the same house style as Good
Idea. `CLAUDE.md` explains the code; `docs/decisions/` why it is the way it
is.

The tests run the real effect outside REAPER, in a small EEL2 interpreter
written for them: `tools/test.sh` (Python 3 with numpy and Pillow), about
880 checks.

## Status

Version 1.3.1. It has passed about 1,020 checks outside REAPER, but has not yet
been run inside REAPER: if anything doesn't load or behave as described
here, that is the first thing to fix. 1.0 didn't load at all: one number
was written in a way REAPER's compiler doesn't read (found when Kalibre
loaded it, December 2); 1.0.1 fixed it. 1.0.2 starts at −10 dB.
Kalibre's themes and what a click changes fading came in 1.1 (22 December 2026), and its twenty themes in 1.3 (28 December).
1.3.1 (31 December) plays each note at its exact moment, keeps the sustain pedal to its own channel, and stays in tune when the sample rate changes.

## Licence

GPL 3.0, as Good Idea and Kalibre.
