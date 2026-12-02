# 0004. Photoshop's tools, names and keys, translated to sound

Taken 2026-12-02. Stands.

## Context

"The editing tools should be inspired by the tools in Photoshop. Waveforms
can be stretched, squished, enlarged, shrunk, drawn over, erased, warped,
inverted, turned upside down, copied and pasted, and any more you can think
of."

## Decision

Fourteen tools, each one Photoshop's where a picture's idea has a sound's
equivalent, with Photoshop's key:

| Tool | Key | Photoshop's | On a wave |
| --- | --- | --- | --- |
| Move | V | Move | drags the selection along in time (and up); with none, turns the cycle round |
| Select | M | Marquee | a range of time; its right edge stretches or squeezes it, its top edge makes it louder or quieter (Free Transform's handles) |
| Pencil | N | Pencil | exactly where you drag |
| Brush | B | Brush | toward the pointer, soft-edged; Strength is opacity |
| Line | U | Line | a straight line |
| Eraser | E | Eraser | toward silence |
| Smooth | R | Blur | rounder, darker |
| Sharpen | Shift+R | Sharpen | edgier, brighter |
| Smudge | Shift+R | Smudge / Liquify | pushes the wave along with the pointer, sideways and up |
| Louder | O | Dodge | louder under the brush |
| Quieter | Shift+O | Burn | quieter under the brush |
| Clone | S | Clone Stamp | Alt/Option-click a source, paint it in |
| Hand | H | Hand | moves along; double-click fits |
| Zoom | Z | Zoom | click in, Alt/Option-click out |

Photoshop's other keys: `[` and `]` for size, 1-0 for strength, Shift
cycling a tool group, Cmd/Ctrl+A, D, X, C, V, Shift+V (Paste Into), J
(Duplicate), I (Invert: Upside Down), Z and Shift+Z.

The menus follow Photoshop's: **Edit** (Cut, Copy, Paste, Paste Into,
Duplicate, Clear, Delete Time, Crop, Fill), **Transform** (Reverse = Flip
Horizontal, Upside Down = Flip Vertical, Stretch, Squeeze, Louder, Quieter,
Full Height, Shift Phase = Rotate, Mirror, Center), **Filter** (Smooth =
Blur, Sharpen, Add Noise, Saturate = Spherize, Pinch, Clip = Threshold,
Fold, Rectify, Posterize = fewer levels, Mosaic = a lower sample rate,
Ripple, Fade In, Fade Out, Make Seamless). The name is the sound's, the
Photoshop name in brackets where it helps.

One history, as Photoshop's: every stroke or command is one step, named
("Undo Pencil"), the whole sound kept for each in a 4-million-sample ring
(at least eight full-length sounds, or 64 short ones).

## Consequences

- Cut and Delete Time take the time out, as every audio editor does;
  Delete clears to silence, as Photoshop clears to transparency. Both are
  in the Edit menu with their keys.
- Stretching changes the sound's length: everything after moves along.
- Layers, masks and blend modes are not here (offered, not asked).

## Alternatives

Tools named for audio editors (Gain, Time Stretch, Draw). Rejected: the
user asked for Photoshop's, and its names and keys are what they know.
