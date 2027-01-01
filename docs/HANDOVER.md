# Starting a fresh session

Paste the prompt below into a new Claude Code session on this repository.
It is kept here so it survives the session that wrote it; update it at the
end of each session.

---

I'm continuing work on **Audio Drawer**, my JSFX for REAPER that lets you
draw sound: a waveform edited with Photoshop-style tools, started from a
calculated library or from audio dropped on the window or captured from
the track, and played from MIDI as a cycle (an oscillator) or a sample.
I'm a musician, not a programmer, so please explain everything in musical
terms (what I'll hear, which notes), with numbers you've measured.

Where we are: **version 1.3.1**, published in `index.xml` on two
branches: `ccr-b3194c5b-duj9aq`, the repository's default, and `main`, the
one the README's install address uses. Every release is pushed to both. Kalibre's themes and what a click changes fading came in 1.1 (22 December 2026), and its twenty themes in 1.3 (28 December). 1.3.1 (31 December) plays each note at its exact moment, keeps the sustain pedal to its own channel, and stays in tune when the sample rate changes. It follows the house style of my
Good Idea repo (KallumS/Good-Idea) and Apple's HIG. It has passed every
test outside REAPER but has **not been run in REAPER yet** - if I report
what happens when I load it, start there. The first session's chat is in
`docs/Audio Drawer backup 021226.odt`.

Kalibre's main has 1.3.1 since 31 December 2026 (its 1.1.17, not released
yet). The latest chat, from the outside review to there, is in
`docs/Audio Drawer backup 010127.odt`.

Before you change anything, please:

1. Read `CLAUDE.md` all the way through - especially "EEL2, as REAPER
   reads it" and "What has been learned".
2. Skim `docs/decisions/README.md` and the latest session log in
   `docs/sessions/`.
3. Run `tools/test.sh` (Python 3 with numpy and Pillow) and confirm
   everything passes.

At the end of a session, back up the chat with `tools/backup.py` (a new
dated `.odt` in `docs/`) and update this prompt.

How I like the work done: every change is a release - tests for what the
change promises, each proved to bite with `tools/bite.sh`, then the version
in `Audio Drawer.jsfx`, a decision record, CLAUDE.md, the README and the
session log, a commit, a new `<version>` in `index.xml` pinned to that
commit with a changelog in my words, and a push. Don't open a pull request
unless I ask. Settle what a sensible default can settle and tell me; ask
me only what is mine to decide.
