# 0003. One wave, played two ways: as a cycle or as a sample

Taken 2026-12-02. Stands.

## Context

"Audio is represented as a waveform ... waveforms can be turned into
audio." The user wants to edit imported audio and also draw new sounds
from scratch. Imported audio is long and has its own pitch; a drawn sound
is most often a single cycle, which only becomes a note when repeated.

## Decision

The canvas holds one wave. **Play As** decides what it is:

- **Cycle**: the wave is one turn of an oscillator. A note plays it round
  and round at the note's frequency, whatever its length in samples. To
  keep high notes clean, it is kept as 11 mipmaps (1024 harmonics down to
  1, made with REAPER's `fft`); a voice plays the richest one whose top
  harmonic stays under 45% of the sample rate. The offset (DC) is taken out.
- **Sample**: the wave plays once (or round, with Loop), at its own speed
  on its root note, faster and higher above it. A sample remembers the rate
  it was made at, so it keeps its pitch in a project at another rate.

Eight voices, a straight attack and release (REAPER sliders, so they can be
automated), the sustain pedal, MIDI passed through, the track's audio
passed through.

## Consequences

- A cycle drawn at any length plays in tune; stretching part of it changes
  its shape, not its pitch.
- Switching mode is a history step; it stops the notes playing.
- Long imported audio is a sample from the start.

## Alternatives

**Cycles only (a wavetable synth)**: no way to edit a drum or a vocal.
**Samples only**: a drawn cycle would play as a 40 ms blip.
