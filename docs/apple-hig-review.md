# Review against Apple's Human Interface Guidelines: Foundations

Audio Drawer's window checked against the Foundations, as Good Idea's was
(its [`apple-hig-review.md`](https://github.com/KallumS/Good-Idea/blob/main/docs/apple-hig-review.md)),
with the family's choices ([0007](decisions/0007-apples-hig-in-a-jsfx-window.md)).
A JSFX draws every pixel of its window itself, so each guideline below is
built, not switched on, and `tests/test_ui.py` checks it on every state it
draws (first open, each tool, each library tab, Sample mode, a selection,
a warning, playing, a tooltip, waiting to capture, 125%, 150%, 200%, and
small windows at 100% and 200%).

## Met

| Guideline | How |
| --- | --- |
| **Accessibility, Dark Mode: contrast** | Every line of text is at least 7:1 on what is under it, measured in the test from the pixels behind each line: body `#DDE1E7`, secondary `#B0B6C0` (7.4:1 on the ground), warnings `#FF9E96`, the ink `#14171C` on every button. Disabled labels are `#8A919C`, which Apple exempts. |
| **Accessibility, Typography: larger text** | **View > Text Size** 100%, 125%, 150%, 200%, and Cmd+= / Cmd+- / Cmd+0 (Ctrl on Windows). Saved with the project. Everything grows - controls, gaps, the brush - because every size goes through `px()`, which also takes the retina scale. |
| **Typography: default size** | 13 points. |
| **Accessibility: control size and spacing** | Every control 28 points tall, 12 apart (a segmented pair, Cycle and Sample, sits 2 apart, as Apple draws one). A button is never narrower than its label. |
| **Accessibility: the keyboard alone** | Tab and Shift+Tab move round every control in the order drawn; Return or Space presses the one with the focus; Left and Right move a slider. The focus ring is the near-white `#F2F4F7`, not the yellow: yellow means *on*. Every tool, edit and command also has a key. |
| **Accessibility, Color: more than colour alone** | A chosen button is told by its yellow (the bar under its label went on 2026-12-22, by choice, 0008). A loaded library entry has a yellow edge and a yellow thumbnail. |
| **Layout: nothing important at the bottom** | The message sits at the top, under the menu bar; the status line under the canvas only repeats what the pointer is over. |
| **Layout: adapting to the window** | Rows of buttons wrap. Below a width the canvas runs across the top and the tools and library sit under it, each scrolling; below another the library goes. Nothing runs off the window at 100% or 200% (the test fails if it does). |
| **Accessibility: avoid time-boxed elements** | A message stays until **Dismiss**, or a newer one. |
| **Feedback** | Controls change on hover and press; the brush's size is drawn round the pointer; the playhead runs while a note sounds; the wave changes under the brush as you paint, and is heard changing. |
| **Playing sound** | Nothing plays by itself. Whenever anything plays, a **Stop** sits in the menu bar, and Play becomes Stop. |
| **Writing** | Buttons and menu items in title-style capitals, a verb first where they act; "…" on Capture from Track…, which asks for more; hints, tooltips and messages in sentence case with full stops; curly quotes and apostrophes; an em dash between phrases. Messages say what happened, then what to do: "Couldn’t open “x.wav”. Drop a WAV, AIFF, FLAC, MP3 or OGG file." |
| **Menus** | The system's own (`gfx_showmenu`), with their shortcuts, greyed where they cannot act, the text size ticked. Cmd on a Mac, Ctrl elsewhere. |
| **Undo** | Every stroke and command is one named step ("Undo Brush"); Cmd+Z and Cmd+Shift+Z; Esc during a drag puts it back. |
| **Esc** | Lets go of the focus first, then a drag, then the selection, then the message. |
| **Dark Mode** | Always dark: allowed for apps built around media, and the house scheme. |
| **Privacy** | Nothing is collected or sent. The sound is kept in the project. |

## Not met, because a JSFX can't

- **VoiceOver, Voice Control, Switch Control**: a JSFX window is a picture
  to the system.
- **Dynamic Type, Increase Contrast, Reduce Motion**: cannot be read.
  Text Size and the 7:1 colours stand in.
- **The system font**: a JSFX names a face; Arial is used everywhere.
- **The window's title and smallest size** are REAPER's.
- **Right to left**: English only; time runs left to right, as in every DAW.

## Not relevant

Materials, app icons, SF Symbols, images, spatial layout, immersive
experiences.

## Unverified in REAPER

- Whether REAPER hands Cmd+= and Cmd+- to the window (View > Text Size
  does the same either way).
- How LICE's Arial at 13 compares with the test's Liberation Sans (the
  same metrics, so the same layout, but not the same pixels).
- Where Insert in Project puts the item on the track (REAPER's documents
  name the track, not the place).
