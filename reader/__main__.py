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
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    voice, speed, volume = data.get("voice"), data.get("speed"), data.get("volume")
    if not isinstance(voice, str) or voice not in VOICES:
        voice = "Heart (US)" if "Heart (US)" in VOICES else "Rosie"
    if type(speed) not in (int, float) or speed not in SPEEDS:
        speed = 2
    if type(volume) is not int or not 1 <= volume <= 100:
        volume = 100
    return voice, speed, volume, data.get("muted") is True


class Reader:
    def __init__(self, root):
        self.root = root
        self.keys = Hotkeys()
        self.voice, self.speed, self.volume, self.muted = preferences()
        self.session = Session(Renderer(self.voice), Speaker())
        self.state = None
        self.session.speaker.set_volume(0 if self.muted else self.volume)
        self.save_timer = None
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

        volume_row = row(14)
        label(volume_row, "Volume", bold=True).pack(side="left")
        self.mute = button(volume_row, "Mute", self.toggle_mute)
        self.mute.configure(width=8, pady=round(4 * scale))
        self.mute.pack(side="right")
        self.level = label(volume_row, "", 10, TEAL, True, width=5, anchor="e")
        self.level.pack(side="right", padx=(0, round(10 * scale)))
        self.volume_var = tk.IntVar(root, 0 if self.muted else self.volume)
        self.slider = tk.Scale(volume_row, from_=0, to=100, orient="horizontal", variable=self.volume_var,
                               showvalue=False, takefocus=True, resolution=1,
                               bg=TEAL, activebackground="#004f48", troughcolor=LINE,
                               bd=0, highlightbackground=BG, highlightcolor=TEAL,
                               sliderrelief="flat", sliderlength=round(14 * scale),
                               width=round(12 * scale), repeatinterval=60)
        self.slider.pack(side="left", fill="x", expand=True, padx=(round(14 * scale), 0))
        self.paint_volume()
        self.volume_var.trace_add("write", self.adjust_volume)

        tk.Frame(row(14), height=1, bg=LINE).pack(fill="x")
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
        self.save_preferences()

    def save_preferences(self):
        if self.save_timer is not None:
            self.root.after_cancel(self.save_timer)
            self.save_timer = None
        try:
            PREFS.parent.mkdir(exist_ok=True)
            data = {"voice": self.voice, "speed": self.speed,
                    "volume": self.volume, "muted": self.muted}
            PREFS.write_text(json.dumps(data), encoding="utf-8")
        except OSError:
            self.session.status = "Settings could not be saved."

    def paint_volume(self):
        self.level.configure(text=f"{0 if self.muted else self.volume}%")
        self.mute.configure(text="Unmute" if self.muted else "Mute")

    def adjust_volume(self, *_):
        level = self.volume_var.get()
        if level == (0 if self.muted else self.volume):
            return
        self.muted = level == 0
        if level:
            self.volume = level
        self.paint_volume()
        try:
            self.session.speaker.set_volume(level)
        except OSError as exc:
            self.session.stop(str(exc), True)
        if self.save_timer is not None:
            self.root.after_cancel(self.save_timer)
        self.save_timer = self.root.after(250, self.save_preferences)

    def toggle_mute(self):
        self.volume_var.set(self.volume if self.muted else 0)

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
        self.update_timer = self.root.after(15, self.update)

    def close(self):
        self.root.after_cancel(self.update_timer)
        if self.save_timer is not None:
            self.save_preferences()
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
