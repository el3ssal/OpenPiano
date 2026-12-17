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
            },
            {
                "id": "footer",
                "title": "Footer Actions",
                "body": "The left icons change theme, pin the window, and toggle Settings, Controls, and Stats. Website and Tutorial are on the right.",
                "target": "footer",
            },
            {
                "id": "controls_toggle",
                "title": "Controls",
                "body": "The sliders icon opens Controls. Here you can choose a sound, connect a MIDI keyboard and record a take.",
                "target": "controls_toggle",
            },
            {
                "id": "controls_instrument",
                "title": "Choose a sound",
                "body": "Choose an instrument, then use Bank and Preset to explore its sounds.",
                "target": "controls_instrument",
            },
            {
                "id": "controls_instrument",
                "title": "Instrument and Program",
                "body": "Choose your piano sound here (bank and preset are advanced sound choices inside a sound file; usually leave them as they are). The included Grand Piano is ready by default.",
                "target": "controls_instrument",
            },
            {
                "id": "controls_midi",
                "title": "Connect a MIDI keyboard",
                "body": "Connect your keyboard, then open MIDI In and select it. Reopen the list to check for newly connected devices.",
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
                "title": "Stop stuck notes",
                "body": "If a note keeps playing after you let go, click All Notes OFF to silence the piano.",
                "target": "controls_all_notes_off",
            },
            {
                "id": "controls_recording",
                "title": "Record a performance",
                "body": "Click Start Recording, play, then click Stop Recording. Use Save recording for editable MIDI notes or WAV audio with the sound and volume selected at export.",
                "target": "controls_recording",
            },
            {
                "id": "sheets_toggle",
                "title": "Sheets",
                "body": "Click the book to show or hide Sheets without losing your place. To close the current sheet, use the × beside Auto Scroll.",
                "target": "sheets_toggle",
            },
            {
                "id": "sheets_open",
                "title": "Open a sheet",
                "body": "Click Open to load a TXT, PDF, PNG or JPEG file. Use the arrow beside Open for New sheet or Save As. Only text sheets can be saved here.",
                "target": "sheets_open",
            },
            {
                "id": "sheets_view",
                "title": "Read and edit",
                "body": "Click in the sheet to type or paste music. Adjust Text size for easier reading. Press Esc or click outside the text to play again.",
                "viewer_body": "PDFs and images are read-only. To type or paste a keyboard sheet, choose New sheet from the arrow beside Open. Press Esc after editing to play again.",
                "target": "sheets_view",
            },
            {
                "id": "sheets_resize",
                "title": "Make room for music",
                "body": "Drag the handle up or down to resize Sheets. For PDFs and images, use Zoom to see details or Fit width to show the full page width.",
                "target": "sheets_resize",
            },
            {
                "id": "sheets_scroll",
                "title": "Auto Scroll",
                "body": "Scroll to your starting point. Set Delay to give yourself time to play the first lines, then click Auto Scroll. Adjust Speed as you play. Click again to pause.",
                "target": "sheets_scroll",
            },
            {
                "id": "settings_toggle",
                "title": "Settings",
                "body": "Click the gear, then choose Sound, Keyboard, Appearance or General on the left.",
                "target": "settings_toggle",
            },
            {
                "id": "sound_section",
                "title": "Sound Settings",
                "body": "Simple sound controls: Volume, Note strength (how hard keys are pressed), Pitch shift, Sustain (how long notes ring), and Sound output to choose laptop speakers or a headset. Hover any control for a plain explanation.",
                "target": "sound_section",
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
                "title": "Keyboard",
                "body": "Show computer keys, note names or both. Choose whether holding Space turns sustain off or on. When you release Space, sustain returns to its previous state.",
                "target": "keyboard_section",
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
                "id": "interface_section",
                "title": "Appearance",
                "body": "Choose Light, Dark or AMOLED (pure black) theme, set the interface size, key colors and backlight fade. Choose Premium or Classic for a window, or Effects for a full-screen piano with a note visualizer.",
                "target": "interface_section",
            },
            {
                "id": "general_section",
                "title": "General",
                "body": "Your version appears next to Updates. Click Check now or turn on automatic checks. You can also download the optional Hi-Fi piano here.",
                "target": "general_section",
            },
            {
                "id": "sheet_drafts",
                "title": "Keep a sheet draft",
                "body": "Turn on Save automatically to recover unfinished text next time you open OpenPiano. Use Save As in Sheets to save a separate text file.",
                "target": "sheet_drafts",
            },
            {
                "id": "finish",
                "title": "Ready to play",
                "body": "Choose Finish to return to your piano. You can reopen this guide anytime with Tutorial.",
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
