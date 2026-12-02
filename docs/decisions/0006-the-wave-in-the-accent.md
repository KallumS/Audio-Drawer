# 0006. The wave takes the accent; the selection and the playhead take the near-white

Taken 2026-12-02. Stands.

## Context

The house spends its yellow on one thing: what is on. Good Idea's
[0009](https://github.com/KallumS/Good-Idea/blob/main/docs/decisions/0009-the-tune-in-the-accent.md)
made one departure: the tune in the roll, the thing being made.

## Decision

The same departure: **the wave is yellow** on the roll's ground `#111419`,
being the thing made. A loaded library entry's thumbnail is yellow too (it
is the one on). The other library thumbnails are the controls' grey.

The **selection** is the menus' `#2A2F37` with near-white `#F2F4F7` edges
and handles, and the **playhead** and the brush's outline are near-white:
the colour the house gives the playhead and the keyboard's ring, "where you
are", never "on". The zero line is `#3A404A`, the half and full lines
`#1E2228` (the roll's beat lines).

## Consequences

No new colours: every one is in `docs/COLOUR.md`, and the window test fails
on any other.
