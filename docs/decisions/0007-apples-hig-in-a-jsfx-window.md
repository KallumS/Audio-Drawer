# 0007. Apple's HIG and writing guidelines, in a window JSFX draws itself

Taken 2026-12-02. Stands.

## Context

"Follow the house style found in my Good Idea repo, and follow the Apple
HIG guide." Good Idea's [0030](https://github.com/KallumS/Good-Idea/blob/main/docs/decisions/0030-the-windows-text-follows-apples-writing-guidelines.md)
and [0031](https://github.com/KallumS/Good-Idea/blob/main/docs/decisions/0031-apples-hig-foundations.md)
are the family's reading of it. A JSFX has no widgets: every control is
drawn, so every rule has to be built rather than switched on.

## Decision

The family's rules, built into `ad_ui.jsfx-inc`
([`docs/apple-hig-review.md`](../apple-hig-review.md)):

- **Contrast**: every line of text 7:1 on its ground (`#B0B6C0` secondary,
  `#FF9E96` warnings); disabled text `#8A919C`, which Apple exempts.
- **Text Size**: View > Text Size 100-200%, Cmd/Ctrl+= and - and 0; every
  size through `px()`, which also takes the retina scale.
- **13 points**, Arial (a JSFX cannot ask for the system face).
- **Controls 28 points tall, 12 apart**; a button never narrower than its
  label (`bw()`); a control is drawn only where it fits whole (`fits()`).
- **Keyboard**: Tab and Shift+Tab round every control in drawing order,
  Return or Space presses, arrows move a slider; the ring is `#F2F4F7`.
- **Not colour alone**: a chosen button has an ink bar under its label.
- **The message at the top** until Dismiss; it says what happened and what
  to do.
- **Esc** lets go of the focus, then a drag (putting it back), then the
  selection, then the message.
- **Whenever anything plays, a Stop in the menu bar.**
- **Menus are the system's** (`gfx_showmenu`), with their shortcuts after a
  tab, Cmd on a Mac and Ctrl elsewhere (a Mac is told by its
  SystemVersion.plist).
- **Small windows**: below a width the canvas goes across the top and the
  tools and library sit under it, each scrolling; nothing runs off the edge
  at 100% or 200% (the test fails if it does).
- **Writing** (0030): title-style capitals on buttons and menu items, "…"
  on an item that asks for more, sentence case and full stops in hints and
  messages, curly quotes and apostrophes, an em dash between phrases.

## Consequences

- `tests/test_ui.py` checks all of it on every state it draws.
- Not met, because a JSFX cannot: VoiceOver, Dynamic Type, Increase
  Contrast, the system font; REAPER owns the window's size and title.
