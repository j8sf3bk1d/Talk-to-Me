"""Global shortcuts belong to a dedicated Windows message queue, separate from Tk."""

import ctypes as c
from ctypes.wintypes import MSG
from queue import SimpleQueue
from threading import Event, Thread

user32 = c.WinDLL("user32")
user32.GetForegroundWindow.restype = c.c_void_p
SHORTCUTS = {"selection": "R", "document": "D", "pause": "P"}
WM_HOTKEY, WM_QUIT = 0x0312, 0x0012


class Hotkeys:
    def __init__(self):
        self.events = SimpleQueue()
        self.unavailable = set()
        self.ready = Event()
        self.thread = Thread(target=self._listen, daemon=True)
        self.thread.start()
        self.ready.wait()

    def _listen(self):
        registered = {}
        try:
            for i, (action, letter) in enumerate(SHORTCUTS.items(), 1):
                # MOD_NOREPEAT | MOD_CONTROL | MOD_ALT
                if user32.RegisterHotKey(None, i, 0x4003, ord(letter)):
                    registered[i] = action
                else:
                    self.unavailable.add(action)
            msg = MSG()
            user32.PeekMessageW(c.byref(msg), None, 0, 0, 0)
            self.ready.set()
            while user32.GetMessageW(c.byref(msg), None, 0, 0) > 0:
                if msg.message == WM_HOTKEY and msg.wParam in registered:
                    self.events.put((registered[msg.wParam], user32.GetForegroundWindow()))
        finally:
            for key in registered:
                user32.UnregisterHotKey(None, key)

    def close(self):
        user32.PostThreadMessageW(self.thread.native_id, WM_QUIT, 0, 0)
        self.thread.join(timeout=1)
