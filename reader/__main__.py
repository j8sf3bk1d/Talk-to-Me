import ctypes
import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import capture
from speech import VOICES
from .audio import Speaker
from .session import Renderer, Session
from .windows import Hotkeys, SHORTCUTS

PREFS = Path(__file__).resolve().parents[1] / ".cache" / "preferences.json"
SPEEDS = (0.75, 1, 1.25, 1.5, 1.75, 2)
SAMPLE = ("The last train leaves at seven thirty. "
          "If we walk along the river, we'll still have time to pick up coffee on the way.")
BG, INK, MUTED, LINE = "#f9f9f7", "#182b31", "#50646b", "#dde5e3"
TEAL, PALE, ALERT = "#00695d", "#e2f1ed", "#aa331d"
FONT = "Segoe UI"


def preferences():
    try:
        data = json.loads(PREFS.read_text(encoding="utf-8"))
        if data["voice"] in VOICES and type(data["speed"]) in (int, float) and data["speed"] in SPEEDS:
            return data["voice"], data["speed"]
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return ("Heart (US)" if "Heart (US)" in VOICES else "Rosie"), 2


class Reader:
    def __init__(self, root):
        self.root = root
        self.keys = Hotkeys()
        self.session = Session(Renderer(), Speaker())
        self.state = None
        self.voice, self.speed = preferences()
        self.build()
        self.update()
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Escape>", lambda _: self.session.stop())

    def build(self):
        root = self.root
        root.title("Talk to Me")
        root.resizable(False, False)
        root.configure(bg=BG)
        scale = root.winfo_fpixels("1i") / 96
        pad = round(22 * scale)

        def row(top=0):
            frame = tk.Frame(root, bg=BG)
            frame.pack(fill="x", padx=pad, pady=(round(top * scale), 0))
            return frame

        def label(parent, text, size=10, color=INK, bold=False, **kw):
            return tk.Label(parent, text=text, background=BG, foreground=color,
                            font=(FONT, size, "bold" if bold else "normal"),
                            padx=0, pady=0, **kw)

        def button(parent, text, callback, primary=False):
            return tk.Button(parent, text=text, command=callback,
                             relief="flat", bd=0, cursor="hand2", pady=round(7 * scale),
                             bg=TEAL if primary else PALE, fg="white" if primary else TEAL,
                             activebackground="#004f48", activeforeground="white",
                             disabledforeground="#80938f", font=(FONT, 10, "bold"))

        header = row(19)
        icon = tk.PhotoImage(width=32, height=32)
        icon.put(TEAL, to=(0, 0, 32, 32))
        for x, height in enumerate((4, 9, 6, 11, 4)):
            icon.put("#c0ffe4", to=(5+x*5, 16-height, 7+x*5, 16+height))
        root.iconphoto(True, icon)
        self.icon = icon
        label(header, "", image=icon).pack(side="left", padx=(0, 10))
        label(header, "Talk to Me", 17, bold=True).pack(side="left")
        label(header, "Local audio", 10, TEAL).pack(side="right")

        voice_row = row(21)
        label(voice_row, "Voice", bold=True).pack(side="left")
        self.combo = ttk.Combobox(voice_row, values=list(VOICES), state="readonly",
                                  width=17, font=(FONT, 11))
        self.combo.set(self.voice)
        self.combo.bind("<<ComboboxSelected>>", lambda _: self.choose(self.combo.get(), self.speed))
        self.combo.pack(side="left", padx=(16, 10), expand=True, fill="x")
        self.preview = button(voice_row, "  Preview  ", self.preview_voice, True)
        self.preview.pack(side="right")

        label(row(15), "Speed", bold=True).pack(side="left")
        self.speeds = []
        bar = row(6)
        for index, rate in enumerate(SPEEDS):
            b = button(bar, f"{rate:g}×", lambda r=rate: self.choose(self.voice, r))
            b.grid(row=0, column=index, padx=(0 if not index else 2, 0), sticky="ew")
            bar.columnconfigure(index, weight=1, uniform="rate", minsize=round(64 * scale))
            self.speeds.append(b)
        self.paint_speed()

        tk.Frame(row(20), height=1, bg=LINE).pack(fill="x")
        for mode, name in (("selection", "Read selection"), ("document", "Read document"),
                           ("pause", "Pause or resume")):
            line = row(13 if mode == "selection" else 6)
            label(line, name, 11).pack(side="left")
            key = "Ctrl + Alt + " + SHORTCUTS[mode]
            bad = mode in self.keys.unavailable
            label(line, ("Unavailable   " if bad else "") + key, 10,
                  ALERT if bad else MUTED, True).pack(side="right")
        label(row(9), "Press either read shortcut again to stop.", 10, MUTED).pack(side="left")
        tk.Frame(row(17), height=1, bg=LINE).pack(fill="x")
        self.message = label(row(6), "", 10, TEAL, True, anchor="w", justify="left",
                             height=2, wraplength=round(380 * scale))
        self.message.pack(fill="x")
        controls = row(5)
        self.clip = button(controls, "Read clipboard", self.clipboard)
        self.pause = button(controls, "Pause", self.session.pause)
        self.stop = button(controls, "Stop", self.session.stop, True)
        for i, btn in enumerate((self.clip, self.pause, self.stop)):
            btn.grid(row=0, column=i, sticky="ew", padx=(6 if i else 0, 0))
            controls.columnconfigure(i, weight=3 if i == 0 else 2, uniform="control")
        row(20)

    def choose(self, voice, speed):
        self.voice, self.speed = voice, speed
        self.paint_speed()
        try:
            PREFS.parent.mkdir(exist_ok=True)
            PREFS.write_text(json.dumps({"voice": voice, "speed": speed}), encoding="utf-8")
        except OSError:
            self.session.status = "Settings could not be saved."

    def paint_speed(self):
        for rate, btn in zip(SPEEDS, self.speeds):
            chosen = rate == self.speed
            btn.configure(bg=TEAL if chosen else "#e9eeed", fg="white" if chosen else INK)

    def preview_voice(self):
        self.session.start(lambda: SAMPLE, self.voice, self.speed)

    def clipboard(self):
        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            self.session.stop("Copy some text first and try again.", True)
            return
        self.session.start(lambda: text, self.voice, self.speed)

    def shortcut(self, action, hwnd):
        if action == "pause":
            self.session.pause()
        elif self.session.active:
            self.session.stop()
        elif self.session.renderer:
            self.session.start(lambda: capture.read(action, hwnd), self.voice, self.speed)

    def update(self):
        session = self.session
        while not self.keys.events.empty():
            self.shortcut(*self.keys.events.get())
        if session.renderer:
            session.tick()
        current = (session.status, session.failed, session.active, session.paused)
        if current != self.state:
            self.state = current
            self.message.configure(text=session.status, fg=ALERT if session.failed else TEAL)
            enabled = "normal" if session.active else "disabled"
            self.stop.configure(state=enabled, bg=TEAL if session.active else PALE)
            self.pause.configure(state=enabled, text="Resume" if session.paused else "Pause")
            for btn in [self.preview, self.clip, *self.speeds]:
                btn.configure(state="disabled" if session.active or not session.renderer else "normal")
            self.combo.configure(state="disabled" if session.active else "readonly")
            if session.failed:
                self.root.deiconify()
                self.root.bell()
        self.root.after(15, self.update)

    def close(self):
        self.session.stop()
        self.keys.close()
        if self.session.renderer:
            self.session.renderer.close()
        self.root.destroy()


if __name__ == "__main__":
    ctypes.windll.user32.SetProcessDPIAware()
    window = tk.Tk()
    Reader(window)
    window.mainloop()
