# 0005. The library is calculated, not recorded

Taken 2026-12-02. Stands.

## Context

"There should be a library of waveforms that can be used as the basis for
new sounds." The house's way ([Good Idea 0003](https://github.com/KallumS/Good-Idea/blob/main/docs/decisions/0003-calculated-from-the-maths-of-music.md))
is to calculate rather than store.

## Decision

26 entries, each a sum in `lib_shape` or `lib_sound`, the same every time:

- **16 shapes** (cycles): Sine, Triangle, Saw, Square, Pulse 25% and 10%,
  Soft Saw (eight harmonics), Organ (drawbars 1, 2, 3, 4, 6, 8), Reed (a
  clarinet's odd harmonics), Voice Ah (harmonics weighted by the formants
  of "ah", 700, 1220 and 2600 Hz), FM, Folded, Sync, Stairs, Half Sine,
  Noise Cycle.
- **10 sounds** (samples): Kick (a sine falling from 200 to 50 Hz), Snare,
  Hi-Hat, Pluck (A3, high harmonics dying first), Bell (A4, partials at
  1, 2.76, 5.40, 8.93, 13.34), Pad, Riser, Zap, Clap, Tom.

Noise is a hash of the sample number, so it repeats exactly. Every entry
is brought to full height. **Mine** holds eight of the user's own cycles,
kept with the project and in presets.

## Consequences

- No audio files to install; ReaPack installs four text files.
- The tests check each entry's pitch, length and shape.
- Mine keeps cycles only (resampled to 2048 samples); a long sample is kept
  by saving a preset.
