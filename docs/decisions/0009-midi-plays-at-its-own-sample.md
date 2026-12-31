# 0009. MIDI plays at its own sample, and the pedal keeps to its channel

Taken 2026-12-30. Stands.

## Context

A review found that every note in an audio block was played at the block's
start: early by up to the buffer's length, and a note that began and ended
in one block not heard at all. The tests missed it because their helper put
every event at offset 0. The sustain pedal and All Notes Off also acted on
every channel, though note offs kept to theirs.

## Decision

- `voice_block` reads the block's MIDI, passes it on as before, and keeps
  what the voices need in a list (`MQ`); `voice_tick` plays each event just
  before its own sample. The same performance is now the same sound at
  every buffer size, sample for sample.
- The list holds 1024 events. If a block brings more, those kept are played
  at once: early, but none lost.
- The pedal is kept per channel (`SUS`), and CC 120 and 123 end their own
  channel's notes. They still end the window's Play, which REAPER's stop
  always has; the window's Stop ends everything.

## Consequences

A song that relied on one channel's pedal holding another's notes will
sound different.
