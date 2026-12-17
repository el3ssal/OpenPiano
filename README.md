# OpenPiano


**Website:** https://el3ssal.github.io/OpenPiano/ · [العربية](https://el3ssal.github.io/OpenPiano/index-ar.html)
[![CI](https://github.com/el3ssal/OpenPiano/actions/workflows/build-windows.yml/badge.svg)](https://github.com/el3ssal/OpenPiano/actions/workflows/build-windows.yml) [![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/el3ssal/OpenPiano)](https://github.com/el3ssal/OpenPiano/releases)

**Play, practice, and record piano on your Windows computer — with your
computer keyboard, your mouse, or a MIDI controller. Fully offline,
no account, free and open source.**

![OpenPiano main window, light theme](assets/screenshots/openpiano-05-main-light-english.png)

> This is Ahmed Elassal's version of OpenPiano, built on the original
> open-source [Justagwas/OpenPiano](https://github.com/Justagwas/OpenPiano)
> (all credit for the original application goes to its author,
> Justagwas). It is maintained independently here, for personal use
> first and shared in case it helps anyone else, under the same
> license: **GPL-3.0** (see [LICENSE](LICENSE)).
>
> Version **2.2.0**, based on the original 2.1.0.

## What is different in this version

- **Normal window**: resize and maximize freely; the piano stretches
  with the window, and the window size/position are remembered
  between runs.
- **Calm scrolling**: the Controls/Settings panels scroll gently with
  the mouse wheel and trackpad instead of jumping.
- **Beginner-friendly**: plain-language labels (e.g. "Note strength"
  instead of "Velocity"), a tooltip on the main buttons and sliders,
  advanced options kept out of the way, and a **Tutorial** button
  written for people playing with a computer keyboard.
- **Piano sound included**: the app ships with the **YDP Grand Piano**
  SoundFont (see [Sounds](#sounds)), so it plays from the first run,
  fully offline.
- **Sheets**: open a text, PDF, or image sheet above the piano and
  play along, with Auto Scroll for text sheets (adopted from upstream
  2.1.0, like the settings categories and the audio output
  auto-reconnect when the Windows output device changes).
- **Add your own sounds easily**: Settings → General → *Add a sound…* picks a
  SoundFont file (`.sf2`/`.sf3`), copies it into the app's sounds
  folder and selects it. Dragging the file onto the window works too.
- **Windows installer + portable zip**, built automatically by
  GitHub Actions. The app never updates itself; new versions are
  published on the [Releases page](https://github.com/el3ssal/OpenPiano/releases),
  and Settings → General → *Version* links straight there.

## Features

- 61- and 88-key piano layouts with clear visual feedback; labels
  follow your active Windows keyboard layout.
- Computer keyboard, mouse (click or glide), and MIDI controller
  input in the same session.
- Custom key mappings with save, discard, and undo.
- Adjustable volume, note strength, sustain (ring-out), pitch shift,
  animation speed, and interface size.
- Light, dark, and AMOLED pure-black themes, plus individual piano
  key colors.
- Sound output selector (speakers/headset) with live switching, and
  sliders that jump to where you click on the track.
- Built-in tutorial you can reopen at any time.
- Record a performance and save it as editable MIDI (`.mid`) or
  rendered WAV audio (`.wav`).
- Local playing and recording, no account. Settings and your added
  sounds live in `%LOCALAPPDATA%\OpenPiano` (also for the portable
  version).

## Upgrading

Installing a newer `OpenPianoSetup.exe` upgrades your existing
OpenPiano in place \u2014 same folder, no second copy, and your
settings and added sounds in `%LOCALAPPDATA%\OpenPiano` are kept
(sounds from older builds' `OpenPianoEl3ssal` folder are copied over
automatically on first run). If OpenPiano is open, the installer
closes it first.

## Download

Get the installer (`OpenPianoSetup.exe`) or the portable zip from
this repository's [Releases](https://github.com/el3ssal/OpenPiano/releases).
Choose the installer for a normal setup, or the portable zip to run
without installing. Both include everything needed to start playing,
including the built-in piano sound.

**SmartScreen warning:** the installer is not code-signed yet, so
Windows SmartScreen may warn that the publisher is unknown. That is
expected for unsigned open-source builds. Only download from this
repository's Releases page; if you are not comfortable, build from
source instead (the CI workflow shows exactly how the installer is
produced).

## Getting started (computer keyboard)

1. Install OpenPiano and open it. The piano sound is ready — no
   download needed.
2. Press the labeled keys on your computer keyboard to play. The
   labels on the piano keys show which computer key plays which note,
   in your current keyboard layout.
3. Notes ring out by default; hold **Space** to stop them ringing (or enable "Hold Space for sustain" in Settings for pedal-style sustain), and use the
   **Controls** panel to change the instrument, or **Settings** for
   volume, note strength, and the 61/88-key range.
4. New to piano? Press **Tutorial** (bottom right) for a short,
   beginner-friendly walkthrough.
5. To keep an idea, press **Start Recording**, play, then **Stop
   Recording** and **Save recording** as `.mid` (editable notes) or
   `.wav` (audio file).

## Sounds

- **Built in**: **YDP Grand Piano** — Yamaha Disklavier Pro samples
  recorded by Zenph Studios for the OLPC sound sample library;
  SoundFont by Roberto Gordo Saez for the
  [FreePats project](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html),
  licensed **CC BY 3.0**. See
  [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full
  attribution. CI downloads it from FreePats at build time, verifies
  it against a pinned SHA-256, and bundles it; the binary is not
  committed to git.
- **Optional Steinway D-274** (~400 MB): Settings → *Download
  Steinway D-274 Piano*. For transparency: this file is downloaded
  from the original author's public download service
  (`downloads.justagwas.com`), exactly as the original app does, and
  is verified against a pinned SHA-256 before use. After the
  download it works fully offline.
- **Your own sounds**: add any compatible `.sf2`/`.sf3` SoundFont
  with Settings → *Add a sound…* or by dragging the file onto the
  window. Added sounds are copied to
  `%LOCALAPPDATA%\OpenPiano\soundfonts`. To remove one, select
  it in Controls → *Instrument*, then use Settings → General →
  *Remove selected sound…* and confirm: OpenPiano switches to another
  sound first, then permanently deletes that sound's file from the
  folder above. The built-in Grand Piano can't be removed, and
  removing the downloaded Steinway D-274 means downloading its
  ~400 MB again if you want it back.

## Building from source

Requirements: Windows (primary target), Python 3.11 or later.

```powershell
cd OpenPiano
py -m pip install -r requirements.txt
py OpenPiano.py
```

The Windows installer and portable zip are built by GitHub Actions
(`.github/workflows/build-windows.yml`, Inno Setup script in
`installer/OpenPiano.iss`). Tagging `v*` attaches both to a GitHub
Release. CI does not use whatever Inno Setup happens to be on the
runner: it downloads the pinned Inno Setup **6.7.4** installer from
the official
[jrsoftware/issrc release `is-6_7_4`](https://github.com/jrsoftware/issrc/releases/tag/is-6_7_4),
verifies its SHA-256
(`a549929319f9120716677c685535ca4671e4b937b5fdc87e2585f32d8eb30e8c`)
before running it, and installs it into an isolated folder. For a
local installer build, use that same version and verify the same
hash; upgrading Inno Setup means bumping the version and hash
together in the workflow and here.

Useful entry points: application entry `OpenPiano/OpenPiano.py`, app
constants `OpenPiano/openpiano/core/config.py`, settings
`OpenPiano/openpiano/core/settings_store.py`, themes
`OpenPiano/openpiano/core/theme.py`, tutorial content
`OpenPiano/openpiano/services/tutorial_flow.py`.

## Contributing and support

Issues and pull requests are welcome **in this repository**:
[github.com/el3ssal/OpenPiano/issues](https://github.com/el3ssal/OpenPiano/issues).
See [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md). For suspected
security vulnerabilities, use GitHub's private vulnerability
reporting on this repository instead of a public issue.

## Credits

- Built-in piano sound: **YDP Grand Piano** (FreePats, CC BY 3.0) —
  see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- This version is maintained by **Ahmed Elassal**.

## License

Licensed under the GNU General Public License v3.0 (GPL-3.0).
See [LICENSE](LICENSE).

## Screenshots

![openpiano-01-main-dark](assets/screenshots/openpiano-01-main-dark.png)
![openpiano-02-sound-settings](assets/screenshots/openpiano-02-sound-settings.png)
![openpiano-03-style-settings-dark](assets/screenshots/openpiano-03-style-settings-dark.png)
![openpiano-04-style-settings-light](assets/screenshots/openpiano-04-style-settings-light.png)
