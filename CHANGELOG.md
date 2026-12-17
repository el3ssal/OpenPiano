# Changelog

All notable changes to Ahmed Elassal's fork of OpenPiano.
The fork is based on upstream [Justagwas/OpenPiano](https://github.com/Justagwas/OpenPiano)
and stays under GPL-3.0. Versioning: the fork uses normal semantic
versions continuing from the upstream base (first fork release: 2.1.0,
based on upstream 2.0.2), so installer/version comparisons stay sane.

## [Unreleased]

### Changed
- AMOLED pure-black theme added: Light / Dark / AMOLED selectable in
  Settings \u2192 Appearance and by clicking the footer theme button
  (cycles the three); the choice is remembered.
- No splash/loading window on startup anymore \u2014 the app opens
  directly.
- Design polish (same colors, same piano): unified Settings spacing,
  rounded buttons/dropdowns with clearer hover, quieter section
  headings, uniform footer icons with a clear active highlight, and a
  cleaner Sheets toolbar with a clearer divider from the piano.

### Fixed
- Settings → General: single clean status line under the Optional
  piano button (duplicate overlapping Steinway labels removed).
- Interface size slider works: the window no longer auto-shrinks the
  chosen interface scale back down to fit the screen.
- Pitch shift starts at 0: fresh installs, and a one-time reset to 0
  on first run after upgrading to 2.2.0 (later changes persist).
- Window close/minimize/maximize buttons are guaranteed outside
  Effects fullscreen (leaving Effects restores the native title bar
  and keeps it on screen).
- Switching instruments now silences the piano while the new sound
  loads ("Loading…" state, selector disabled) instead of playing the
  previous sound; if loading fails, the previous sound returns with
  an error message.
- App data now lives in `%LOCALAPPDATA%\OpenPiano` (was
  `OpenPianoEl3ssal`); existing settings and added sounds are copied
  over automatically on first run, nothing is overwritten or deleted.

### Added
- "Sound output (speakers / headset)" selector (Settings → Sound):
  choose laptop speakers or a Bluetooth/wired headset and switch live
  without restarting. The choice is remembered; if the chosen device
  disconnects, OpenPiano plays through the Windows default and keeps
  your choice for when it reconnects. Tip: for Bluetooth pick the
  Stereo entry, not Hands-Free. The native audio helper is now built
  in CI from source instead of relying on a manually uploaded binary.
- Sliders now jump to where you click on the track (dragging the knob
  still works).
- "Remove selected sound…" (Settings → General, next to "Add a
  sound…"): removes one of your own added sounds. It is enabled only
  while a user sound is selected (the built-in Grand Piano can't be
  removed); after a confirmation naming the file (with an extra
  warning that the downloaded Steinway D-274 would need its ~400 MB
  downloaded again), OpenPiano switches to another sound first and
  only then permanently deletes the sound's file (and its
  `.sf2.json`/`.sf3.json` sidecar) from
  `%LOCALAPPDATA%\OpenPiano\soundfonts`. If the switch fails,
  the file is kept. Removal is refused while sounds are switching, a
  recording is being saved, or the Steinway download is running.
- Selective adoption of upstream 2.1.0 (audited, not a blind sync;
  version bumped to 2.2.0): audio output auto-reconnect when the
  Windows output device changes or the display powers off (endpoint
  watch in `native/wasapi_output.cpp` + updated
  `openpiano_audio.dll`, SHA-256
  `e6d6c03e3044fcf7f1eb11bb99731462fb1cff2ee039e19f73c3cb877dec5398`,
  exports verified against the source), Sheets panel/editor with
  Auto Scroll (text/PDF/image, `PySide6.QtPdf`), and categorized
  Settings pages (Sound / Keyboard / Appearance / General).
  Deliberately NOT adopted: upstream self-updater, donate button,
  and upstream branding/URLs — this fork still never updates itself
  and Settings → General → *Version* links to this fork's Releases.
  Beginner labels/tooltips, Tutorial, resizable/maximizable window,
  and keyboard-language key labels are kept.
- Arabic RTL version of the project website (`docs/index-ar.html`)
  mirroring the English page, with language-switch links both ways.
- Ruff lint gate in CI (`ruff.toml`, conservative error-only rules)
  and a hash-pinned `OpenPiano/requirements.lock` (Windows, Python
  3.12; runtime deps + PyInstaller) that CI installs with
  `--require-hashes`.

### Changed
- Separate identity from upstream installs: settings and user
  soundfonts now live in `%LOCALAPPDATA%\OpenPianoEl3ssal` (was the
  shared `%LOCALAPPDATA%\OpenPiano`), and the single-instance mutex is
  fork-specific, so this version and the original can run side by
  side. On first run, existing settings are read once from the old
  folder and then saved to the new one (old file left untouched);
  user soundfonts are not auto-copied — re-add them via
  Settings → "Add a sound…" if needed.
- Plain-language stats labels: "Keys / sec", "Notes sounding" and
  "Pitch shift" replace KPS / Polyphony / Transpose.
- README credits de-duplicated (header credit kept; YDP CC BY notice
  unchanged).
- Unit tests for pure logic added (`OpenPiano/tests/`), run in CI.
- Future releases will include a `SHA256SUMS` checksum asset;
  build inputs pinned further (see workflow).
- CI installer build now pins Inno Setup 6.7.4: downloaded from the
  official jrsoftware/issrc release `is-6_7_4`, SHA-256 verified
  (`a549929319f9120716677c685535ca4671e4b937b5fdc87e2585f32d8eb30e8c`)
  before use, installed in isolation — no unpinned Chocolatey install
  and no reliance on the runner image's preinstalled version.

### Fixed
- The Sheets (book) button in the bottom bar is visible again; a
  regression test now checks every footer button has a visible icon.
- Closing the window no longer crashes when a recording exists: the
  missing recording close-confirmation is implemented, asking (with
  "No" as the safe default) before closing would lose an unsaved or
  still-recording take, or interrupt a recording that is being saved.
  README's user-sounds path corrected to
  `%LOCALAPPDATA%\OpenPianoEl3ssal\soundfonts`.

## [2.1.1] - 2026-12-11

Final-audit fixes on top of 2.1.0 (full line-by-line review of the
repo, app code, website, build and release).

### Fixed
- Steinway D-274 download can now be cancelled, its status text is
  visible, and a corrupt/incomplete download no longer dead-ends the
  app ("installed" is verified by size, not just filename).
- "Add a sound" validates the file, cleans up partial copies, and
  reports honestly whether the new sound was selected.
- Recording export without a file extension now writes MIDI (not WAV).
- Tutorial taught the Space sustain key backwards; wording and targets
  corrected.
- A saved MIDI input device is remembered even if unplugged at launch.
- Instrument discovery failures now warn instead of failing silently.
- Reset is blocked while recording (no state desync); dead code and a
  `_metadata` KeyError removed.
- Website: social/OG metadata, canonical URL, `<main>` landmark and
  ARIA fixes; version, SmartScreen steps and D-274 source stated.
- Docs/notices: complete THIRD_PARTY_NOTICES (FluidSynth/GLib/
  libsndfile, SDL3, PySide6/Qt, mido/rtmidi, CPython, PyInstaller),
  shipped inside the bundle; installer version metadata added.
- Build workflow hardened: least-privilege token (release job split),
  checkout credentials not persisted, bundled GrandPiano.sf2 asserted
  by SHA-256 in the frozen bundle, tag must match APP_VERSION, exact
  release asset names with fail-on-unmatched.

Download assets for 2.1.1: `OpenPianoSetup.exe` (installer,
recommended) and `OpenPiano-2.1.1-portable.zip` (unzip and run
`OpenPiano.exe`), plus `SHA256SUMS`. The build is not code-signed, so
Windows SmartScreen may warn about an unknown publisher — expected
for unsigned open-source software; only download from this repo's
Releases page. A grand piano sound is included from the first run,
fully offline: YDP Grand Piano (Yamaha Disklavier Pro samples by
Zenph Studios for OLPC; SoundFont by Roberto Gordo Saez for the
FreePats project), CC BY 3.0. Optionally download the Steinway D-274
in Settings (~400 MB once, from the original author's public download
service, verified against a pinned SHA-256) or add your own
`.sf2`/`.sf3` sound. This fork does not auto-update.
(Formerly `RELEASE_NOTES.md`, merged here so release notes live in
one file.)

## [2.1.0] - 2026-12-11

First fork release, based on upstream 2.0.2.

### Added
- Bundled default piano: YDP Grand Piano SoundFont (CC BY 3.0, FreePats)
  downloaded and SHA-256-verified at build time, so the app makes sound
  on first run, offline. Attribution in THIRD_PARTY_NOTICES.md.
- "Add a sound" button (Settings): pick a SoundFont (`.sf2`/`.sf3`),
  it is copied into the app's sounds folder and selected automatically.
- Drag-and-drop a `.sf2`/`.sf3` file onto the window to add it.
- GitHub Actions build: Windows installer (Inno Setup) + portable zip,
  attached to GitHub Releases on `v*` tags.
- Beginner tooltips on the main buttons, sliders and dropdowns.
- Window size and maximized state are remembered between runs.
- Project website at https://el3ssal.github.io/OpenPiano/ and a new
  app/installer/website icon.

### Changed
- The window is now resizable and maximizable; the piano stretches
  with it (upstream locked the window to a fixed size).
- Controls/Settings panels scroll calmly (wheel + trackpad) and grow
  with the window instead of using fixed heights.
- Plain-language labels: "Note strength", "Pitch shift",
  "Sustain (ring-out)"; clearer Steinway D-274 download button.
- Tutorial wording aimed at computer-keyboard beginners.
- Fork identity: installer app id, website link and issue routing point
  at this fork.

### Removed
- The upstream auto-updater is removed entirely, so this build can never
  silently replace itself with an upstream one. New fork versions are
  published as GitHub Releases here.
- Donate button and all donation links.
