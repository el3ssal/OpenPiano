# OpenPiano 2.1.1 (Ahmed Elassal's fork) — release notes

Website: https://el3ssal.github.io/OpenPiano/

Play piano on Windows with your computer keyboard — no piano experience
needed, and no external keyboard required.

This is Ahmed Elassal's fork of
[Justagwas/OpenPiano](https://github.com/Justagwas/OpenPiano) (all credit
for the original app to Justagwas), based on upstream 2.0.2 and released
under GPL-3.0.

## What's different from the original

- **Resizable, maximizable window** — the piano stretches to fill it,
  and your window size is remembered.
- **Calm scrolling** in the Controls and Settings panels.
- **Beginner-friendly**: plain labels like "Note strength", a tooltip
  on the main controls, and a tutorial written for computer-keyboard
  players. Start with the **Tutorial** button.
- **Add your own sounds easily**: Settings → *Add a sound* (or drag a
  `.sf2`/`.sf3` file onto the window). For a realistic grand piano,
  download the **Steinway D-274** from Settings (~400 MB once, then it
  works offline). It is downloaded from the original author's public
  download service and verified against a pinned SHA-256 before use.
- **Proper Windows installer**, plus a portable zip if you prefer not
  to install.

## What's fixed in 2.1.1

A full line-by-line audit of the repo, app, website, build and the
2.1.0 release, with every confirmed finding fixed:

- Steinway D-274 download can be cancelled, shows its status, and a
  corrupt download no longer leaves the app stuck.
- "Add a sound" validates files and cleans up partial copies.
- Extensionless recording export writes MIDI correctly.
- Tutorial Space-sustain instructions corrected.
- Saved MIDI device remembered even when unplugged; instrument
  discovery failures warn instead of failing silently.
- Website metadata/accessibility fixes; complete third-party notices
  shipped in the bundle; hardened build workflow (least-privilege
  token, bundled piano verified by SHA-256 before shipping).

## Download

- `OpenPianoSetup.exe` — installer (recommended)
- `OpenPiano-2.1.1-portable.zip` — unzip and run `OpenPiano.exe`

**SmartScreen note:** this build is not code-signed, so Windows may
show "Windows protected your PC" / unknown publisher. That is expected
for unsigned open-source software. Only download from this repository's
Releases page. If you prefer, you can build it yourself — the GitHub
Actions workflow in this repo shows every step.

**Sound included:** a grand piano plays from the first run, fully
offline — the YDP Grand Piano SoundFont (Yamaha Disklavier Pro samples
by Zenph Studios for OLPC; SoundFont by Roberto Gordo Saez for the
FreePats project), licensed CC BY 3.0 (see THIRD_PARTY_NOTICES.md in
the repo). Optionally download the Steinway D-274 in Settings or add
your own `.sf2`/`.sf3` sound file. Settings and sounds live in
`%LOCALAPPDATA%\OpenPiano`.

This fork does not auto-update. Check this Releases page for new
versions.
