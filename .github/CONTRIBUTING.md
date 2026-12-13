# Contributing to OpenPiano (Ahmed Elassal's fork)

> This repository is Ahmed Elassal's version of OpenPiano, built on
> the original open-source project and kept under GPL-3.0 (see the
> README for credits). It is maintained independently: issues and
> contributions belong here. Goals: a resizable window, calm
> scrolling, beginner-friendly UX, easy SoundFont adding, and a
> proper Windows installer.


Thanks for your interest in contributing to OpenPiano.

## Before You Start

1. Read `README.md`.
2. Search existing issues before opening a new one.
3. Keep changes focused and easy to review.

## Reporting Bugs

Open a bug issue and include:

- What happened
- Expected behavior
- Reproduction steps
- App version (e.g. `2.1.0`)
- OS version
- Screenshots or logs (if available)

## Suggesting Features

Open a feature request and include:

- Problem statement
- Proposed solution
- Why it helps users
- Any alternatives considered

## Pull Requests

1. Fork the repository.
2. Create a branch:

```bash
git checkout -b feature/short-name
```

3. Make and test your changes.
4. Commit with a clear message.
5. Open a pull request with a concise summary.

## Local Development

App source lives in the nested `OpenPiano/` folder.

```powershell
cd OpenPiano
py -m pip install -r requirements.txt
py OpenPiano.py
```

Building the Windows installer locally needs Inno Setup **6.7.4**
(the version CI pins): download `innosetup-6.7.4.exe` only from the
official
[jrsoftware/issrc release `is-6_7_4`](https://github.com/jrsoftware/issrc/releases/tag/is-6_7_4)
and verify its SHA-256 is
`a549929319f9120716677c685535ca4671e4b937b5fdc87e2585f32d8eb30e8c`
(`Get-FileHash .\innosetup-6.7.4.exe -Algorithm SHA256`) before
installing it. Then compile `installer/OpenPiano.iss` with that
version's `ISCC.exe`. Do not substitute an unpinned Chocolatey or
runner-preinstalled Inno Setup in CI.

## Code Guidelines

- Keep changes scoped.
- Preserve existing behavior unless intentionally changing it.
- Update docs if behavior or commands changed.

Thanks for helping improve OpenPiano.
