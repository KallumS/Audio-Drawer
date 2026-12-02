# 0002. Tested outside REAPER, in a small EEL2 interpreter written for it

Taken 2026-12-02. Stands.

## Context

The family tests everything, and proves each test bites (Good Idea's
`tools/bite.sh`). A JSFX is EEL2, which REAPER compiles to machine code;
nothing in the container runs it. ysfx (an open-source JSFX host) does,
but building third-party code from the network was not allowed in this
session's container.

## Decision

`tests/eel.py` is an EEL2 interpreter, written for these files from WDL's
own grammar and semantics (`eel2/eel2.y`, `nseel-*.c`, `glue_port.h`, read
from WDL's source): the odd precedence (`%` binds tighter than `*`, `-x^2`
is `(-x)^2`), `==` within 0.00001, `%` on absolute integers, memory indexed
by `(unsigned)(x + 0.00001)`, a function's locals kept between calls, and
imports' `@init` first. It compiles to Python closures, so a suite runs in
seconds. Anything it does not know raises - a typo fails a test.

`tests/gfx_mock.py` is `@gfx`: every `gfx_` call the scripts use, from
WDL's `eel_lice.h` documentation, drawing into a Pillow image with
Liberation Sans (Arial's metrics), so a test reads each line of text with
its colour and the colour under it, and `tools/shot.py` saves screenshots.
The REAPER calls (`midirecv`, `export_buffer_to_project`, `file_*`,
`@serialize`'s 32-bit floats) are mocked from their documented behaviour.

## Consequences

- The tests run the real `.jsfx` and `.jsfx-inc` files, unchanged.
- `fft` is numpy's, in natural order; `fft_permute` and `fft_ipermute` are
  no-ops here, so a test holds that the scripts call them where REAPER
  needs them (its own fft output is permuted).
- What the interpreter cannot show: timing in the audio thread, how
  REAPER's own LICE draws (anti-aliasing, the real font), and anything
  REAPER does that the documents do not say. The user's own run in REAPER
  is the check for those.
- `tools/bite.sh` works as Good Idea's: a copy, one replace, one suite.

## Alternatives

**ysfx**, built in the container: the real engine, but blocked here. If a
later session can build it, running the suites against it as well would
catch any place this interpreter is wrong.
