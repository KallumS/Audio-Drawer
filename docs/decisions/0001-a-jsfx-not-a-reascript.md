# 0001. A JSFX, not a ReaScript

Taken 2026-12-02. Stands.

## Context

"I'd like to create a Reaper JSFX that imports audio and displays the
waveform then lets users draw, paint, erase, or otherwise manipulate the
waveform to change the sound that the waveform makes."

The house went the other way every time: Good Idea's
[0001](https://github.com/KallumS/Good-Idea/blob/main/docs/decisions/0001-a-reascript-not-a-jsfx.md),
and the five sister repos before it, chose a ReaScript, because an idea had
to land in the project as MIDI, there were many settings, and the engine
had to be tested outside REAPER. So this one is argued, not assumed.

## Decision

A JSFX, as asked: `effects/Audio Drawer.jsfx`, with three imports.

- **The sound has to play, live, while you draw it.** A JSFX runs in the
  audio thread: it takes MIDI and makes sound at any pitch, now. A script
  can only write files and items; it cannot be an instrument. This is the
  reason the house's argument does not carry over - none of the family's
  tools had to make sound.
- **It can still reach the project.** `export_buffer_to_project` (REAPER
  6.05 and later, only from `@gfx`) puts the sound on the FX's own track
  (`get_host_placement`) as an audio item - Insert in Project. Files come
  in by drag and drop (`gfx_getdropfile`, then `file_open` / `file_riff` /
  `file_mem`, which read any audio REAPER reads, resampled with 'rqsr'), and
  a track's audio by Capture.
- **Many settings, one window.** The window is drawn by hand in `@gfx`: a
  menu bar (`gfx_showmenu`, the system's own menus), buttons, sliders, the
  canvas, the library. More work than ReaImGui's widgets, but every
  control is the house's (0007).
- **Testable.** The house's third reason - "EEL2 only runs inside REAPER" -
  is answered by [0002](0002-tested-in-an-eel2-interpreter.md).

## Consequences

- REAPER 7 or later: `get_host_placement` is recent. `export_buffer_to_project`
  needs 6.05, 'rqsr' 6.29.
- The project keeps the sound in the FX's state (`@serialize`), up to
  2 MB of text for the longest sound; presets keep it too, which is how
  the user library travels between projects.
- Undo inside the window is the window's own (the History), not REAPER's.
- A JSFX's memory is its own: one sound per instance, at most 2^19 samples
  (10.9 s at 48 kHz).

## Alternatives

**A ReaScript with a ReaImGui window** that writes items and lets REAPER
play them. Rejected: no live sound, so no hearing the wave change as it is
drawn, and no playing it from a keyboard.

**A ReaScript for the editing and a JSFX for the playing, sharing gmem.**
Rejected for now: two things to install and keep in step, for no gain the
user asked for.
