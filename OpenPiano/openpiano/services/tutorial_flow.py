from __future__ import annotations

from typing import Literal, TypeAlias


PianoMode: TypeAlias = Literal["61", "88"]
TutorialStep: TypeAlias = dict[str, str | bool]


class TutorialFlowService:
    def __init__(self) -> None:
        self._active = False
        self._steps: list[TutorialStep] = []
        self._index = 0

    @staticmethod
    def build_default_steps() -> list[TutorialStep]:
        return [
            {
                "id": "welcome",
                "title": "Welcome",
                "body": "New to piano? No problem. This short tour shows how to play with your computer keyboard. Click Next to begin.",
                "target": "",
            },
            {
                "id": "piano",
                "title": "Piano",
                "body": "Play with your computer keyboard: each piano key shows the computer key that plays it. You can also click the piano with your mouse. Notes ring by default after you release a key; hold Space to stop them ringing. (Settings has a \"Hold Space for sustain\" option that flips this to pedal-style: hold Space to let notes ring.)",
                "target": "piano",
            },
            {
                "id": "stats",
                "title": "Stats Bar",
                "body": "Live values show volume, sustain state, keys pressed per second, and held notes. 'Notes sounding' is how many notes are ringing at once; pitch shift is how far every note is shifted up or down.",
                "target": "stats",
                "show_stats": True,
            },
            {
                "id": "footer",
                "title": "Footer Actions",
                "body": "The left icons change theme, pin the window, and toggle Settings, Controls, and Stats. Website and Tutorial are on the right.",
                "target": "footer",
            },
            {
                "id": "controls_toggle",
                "title": "Controls Toggle",
                "body": "Use the sliders icon to show or hide Controls for instrument selection, MIDI input, muting notes, and recording.",
                "target": "controls_toggle",
            },
            {
                "id": "controls_section",
                "title": "Controls Panel",
                "body": "This panel keeps live performance controls in one place.",
                "target": "controls_section",
                "open_controls": True,
            },
            {
                "id": "controls_instrument",
                "title": "Instrument and Program",
                "body": "Choose your piano sound here (bank and preset are advanced sound choices inside a sound file; usually leave them as they are). The included Grand Piano is ready by default.",
                "target": "controls_instrument",
                "open_controls": True,
            },
            {
                "id": "controls_midi",
                "title": "MIDI Input",
                "body": "Pick a MIDI input device to play from external hardware. The list refreshes each time you open this dropdown, even when no devices are currently available.",
                "target": "controls_midi",
                "open_controls": True,
            },
            {
                "id": "controls_recording",
                "title": "Recording",
                "body": "Start and stop recording here, then use Save recording to export your take as a .mid file (editable notes) or a .wav audio file.",
                "target": "controls_recording",
                "open_controls": True,
            },
            {
                "id": "controls_all_notes_off",
                "title": "All Notes OFF",
                "body": "If any note gets stuck, click All Notes OFF to immediately silence all active notes.",
                "target": "controls_all_notes_off",
                "open_controls": True,
            },
            {
                "id": "settings_toggle",
                "title": "Settings Toggle",
                "body": "This button shows or hides the settings panel.",
                "target": "settings_toggle",
            },
            {
                "id": "sound_section",
                "title": "Sound Settings",
                "body": "Simple sound controls: Volume, Note strength (how hard keys are pressed), Pitch shift, and Sustain (how long notes ring). Hover any control for a plain explanation.",
                "target": "sound_section",
                "open_settings": True,
            },
            {
                "id": "sound_velocity",
                "title": "Note strength",
                "body": "Note strength is how hard each key is pressed. Higher sounds louder and brighter. It applies to your computer keyboard and mouse.",
                "target": "sound_velocity",
                "open_settings": True,
            },
            {
                "id": "soundfont_folder",
                "title": "Custom SoundFonts",
                "body": "Want a more realistic piano? Use Add a sound here to pick a .sf2/.sf3 file from your computer, or download the Steinway D-274 with the button below it. You can also drag a sound file onto the window. Your sounds live in:\n{soundfonts_dir}",
                "target": "add_sound",
                "open_settings": True,
            },
            {
                "id": "keyboard_section",
                "title": "Keyboard Settings",
                "body": "Switch the key range and toggle keyboard/note labels. Keyboard labels follow your active Windows keyboard layout.",
                "target": "keyboard_section",
                "open_settings": True,
            },
            {
                "id": "keyboard_keybinds",
                "title": "Change Keybinds",
                "body": "Click Change Keybinds to enter focused edit mode. Select a piano key, then press a keyboard key or combination to assign it. Delete clears its binding. Reset Keybinds restores defaults. Ctrl+Z undoes a change or reset. Choose Save to apply your changes or Discard to cancel.",
                "target": "keyboard_keybinds",
                "open_settings": True,
            },
            {
                "id": "keyboard_88_mode",
                "title": "88-Key Mode",
                "body": "88-key mode is available here. The extra keys can be played using Ctrl + key, indicated with C + key.",
                "target": "keyboard_section",
                "open_settings": True,
                "set_mode": "88",
            },
            {
                "id": "interface_section",
                "title": "Interface Settings",
                "body": "Theme, UI size, animation speed, and key colors are here. The Version section below shows your version and where to get new versions.",
                "target": "interface_section",
                "open_settings": True,
            },
            {
                "id": "reset_defaults",
                "title": "Reset Defaults",
                "body": "Reset everything back to default values when needed.",
                "target": "reset_defaults",
                "open_settings": True,
            },
            {
                "id": "finish",
                "title": "Done",
                "body": "Tutorial complete. Click Finish to close this guide.",
                "target": "",
            },
        ]

    def start(self) -> bool:
        if self._active:
            return False
        steps = self.build_default_steps()
        if not steps:
            return False
        self._active = True
        self._steps = steps
        self._index = 0
        return True

    def end(self) -> None:
        self._active = False
        self._steps = []
        self._index = 0

    @property
    def active(self) -> bool:
        return self._active

    @property
    def steps(self) -> list[TutorialStep]:
        return list(self._steps)

    @property
    def index(self) -> int:
        return self._index

    def current_step(self) -> TutorialStep | None:
        if not self._active:
            return None
        if self._index < 0 or self._index >= len(self._steps):
            return None
        return self._steps[self._index]

    def advance(self) -> bool:
        if not self._active:
            return False
        if self._index >= len(self._steps) - 1:
            return False
        self._index += 1
        return True

    def rewind(self) -> bool:
        if not self._active:
            return False
        if self._index <= 0:
            return False
        self._index -= 1
        return True
