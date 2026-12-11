# Third-party notices

This fork is GPL-3.0 (see [LICENSE](LICENSE)). The bundled default
piano sound below is third-party material under its own license; it is
downloaded at build time and is **not** committed to this repository.

## Bundled components

The Windows bundle (installer and portable zip) includes the following
third-party components under their own licenses. LGPL-licensed
components ship as unmodified, separate DLLs alongside the executable,
so they can be replaced with compatible builds; their source code is
available from the project URLs below.

| Component | License | Source |
|---|---|---|
| FluidSynth | LGPL-2.1-or-later | https://www.fluidsynth.org/ |
| GLib | LGPL-2.1-or-later | https://docs.gtk.org/glib/ |
| gettext (libintl) | LGPL-2.1-or-later | https://www.gnu.org/software/gettext/ |
| libsndfile | LGPL-2.1-or-later | https://libsndfile.github.io/libsndfile/ |
| SDL3 | zlib | https://www.libsdl.org/ |
| PySide6 / Qt / Shiboken6 | LGPL-3.0 | https://doc.qt.io/qtforpython-6/ |
| pyfluidsynth | LGPL-2.1-or-later | https://github.com/nwhitehead/pyfluidsynth |
| mido | MIT | https://github.com/mido/mido |
| python-rtmidi | MIT | https://github.com/SpotlightKid/python-rtmidi |
| CPython | PSF License | https://www.python.org/ |
| PyInstaller (bootloader) | GPL-2.0-or-later with a bootloader exception permitting distribution of bundled applications | https://pyinstaller.org/ |

## YDP Grand Piano SoundFont (bundled default piano)

- **What:** `GrandPiano.sf2` in the installed app (renamed from
  `YDP-GrandPiano-20160804.sf2`; samples unchanged — the rename only
  makes the app select it as the default piano).
- **Source:** FreePats project, Acoustic Grand Piano page —
  https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html
- **Download:** https://freepats.zenvoid.org/Piano/YDP-GrandPiano/YDP-GrandPiano-SF2-20160804.tar.bz2
- **SHA-256 (archive):** `d243dc3e182a60df2a16e92828c1821cf3eb5748b45e2e2bdcfa9cf7af056026`
- **SHA-256 (`.sf2`):** `8757076aecf80abdad1e8f8f6168370399b06f94481796986e6e75ceca09ad21`
- **License:** Creative Commons Attribution 3.0 (CC BY 3.0) —
  https://creativecommons.org/licenses/by/3.0/

> The grand piano YDP soundfont is free. It is built from the Zenph
> Studios Yamaha Disklavier Pro Piano Multisamples for OLPC. The
> soundfont and modifications to the original sound samples are
> produced by roberto@zenvoid.org for the FreePats project and
> published under a Creative Commons Attribution 3.0 license.
> — `YDP-GrandPiano-20160804.txt`, included in the download

Attribution: YDP Grand Piano SoundFont by **Roberto Gordo Saez**
(roberto@zenvoid.org) for the **FreePats project**, built from the
**Zenph Studios** Yamaha Disklavier Pro Piano Multisamples for OLPC
(performed/recorded by Dr. Mikhail Krishtal and team at Zenph
Studios; samples donated to the OLPC sound sample library and offered
under a CC-BY license). CC BY 3.0 allows sharing and adapting the
material for any purpose, even commercially, with appropriate credit,
a link to the license, and an indication of changes. The only change
here is the file name. A copy of this notice also ships inside the app
bundle (`soundfonts/YDP-GrandPiano-LICENSE.txt`).

## Optional Steinway D-274 download

Not bundled. If the user chooses to download it in Settings, it comes
from the original author's public download service
(`downloads.justagwas.com`), exactly as upstream OpenPiano does, and is
verified against a pinned SHA-256 before use.
