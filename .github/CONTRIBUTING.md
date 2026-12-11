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

## Code Guidelines

- Keep changes scoped.
- Preserve existing behavior unless intentionally changing it.
- Update docs if behavior or commands changed.

Thanks for helping improve OpenPiano.
