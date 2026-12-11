# Changelog

All notable changes to Ahmed Elassal's fork of OpenPiano.
The fork is based on upstream [Justagwas/OpenPiano](https://github.com/Justagwas/OpenPiano)
and stays under GPL-3.0. Versioning: the fork uses normal semantic
versions continuing from the upstream base (first fork release: 2.1.0,
based on upstream 2.0.2), so installer/version comparisons stay sane.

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
