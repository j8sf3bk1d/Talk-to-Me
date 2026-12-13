"""Queue PCM buffers directly to the Windows default audio device."""

import ctypes as c
from collections import deque

winmm = c.WinDLL("winmm")
WORD, DWORD, PTR = c.c_ushort, c.c_uint32, c.c_void_p


class Format(c.Structure):
    _pack_ = 2
    _fields_ = [("tag", WORD), ("channels", WORD), ("rate", DWORD),
                ("bytes_per_second", DWORD), ("alignment", WORD),
                ("bits", WORD), ("extra", WORD)]


class Header(c.Structure):
    _fields_ = [("data", c.c_char_p), ("length", DWORD), ("recorded", DWORD),
                ("user", PTR), ("flags", DWORD), ("loops", DWORD),
                ("next", PTR), ("reserved", PTR)]


def check(code):
    if code:
        raise OSError("Check your Windows audio output and try again.")


class Speaker:
    """Called only by the UI thread. Keep headers and their bytes alive until DONE."""

    def __init__(self):
        self.device = PTR()
        self.pending = deque()
        self.volume = 100

    def set_volume(self, percent):
        if type(percent) is not int or not 0 <= percent <= 100:
            raise ValueError("Volume must be between 0 and 100.")
        self.volume = percent
        if self.device:
            # Use the open stream handle, never a device ID or the system mixer.
            level = round(percent * 0xffff / 100)
            result = winmm.waveOutSetVolume(self.device, DWORD(level | (level << 16)))
            if result and not (result == 8 and percent == 100):  # MMSYSERR_NOTSUPPORTED
                raise OSError("Can't set playback volume. Try 100% or another audio output.")

    def enqueue(self, pcm: bytes):
        if not pcm or len(pcm) % 2:
            raise ValueError("No playable speech. Try a different passage.")
        if not self.device:
            fmt = Format(1, 1, 24000, 48000, 2, 16, 0)
            check(winmm.waveOutOpen(c.byref(self.device), -1, c.byref(fmt), 0, 0, 0))
            self.set_volume(self.volume)
        header = Header(pcm, len(pcm))
        args = self.device, c.byref(header), c.sizeof(header)
        check(winmm.waveOutPrepareHeader(*args))
        self.pending.append(header)
        check(winmm.waveOutWrite(*args))

    def queued(self):
        while self.pending and self.pending[0].flags & 1:  # WHDR_DONE
            self._release()
        return len(self.pending)

    def _release(self):
        first = self.pending[0]
        check(winmm.waveOutUnprepareHeader(self.device, c.byref(first), c.sizeof(first)))
        self.pending.popleft()

    def pause(self, paused):
        if self.device:
            check((winmm.waveOutPause if paused else winmm.waveOutRestart)(self.device))

    def stop(self):
        if self.device:
            check(winmm.waveOutReset(self.device))
            while self.pending:
                self._release()
            check(winmm.waveOutClose(self.device))
            self.device = PTR()
