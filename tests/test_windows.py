"""Opt-in Windows integration. Exercise the real renderer and device with silent output."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import tkinter as tk
import unittest
from unittest.mock import patch


class VoicePreferences(unittest.TestCase):
    def test_default_fallback_and_saved_choice(self):
        from reader import __main__ as reader

        with TemporaryDirectory() as folder:
            path = Path(folder) / "preferences.json"
            with patch.object(reader, "PREFS", path), patch.object(
                reader, "VOICES", {"Rosie": 5, "Heart (US)": 3}
            ):
                self.assertEqual(reader.preferences(), ("Heart (US)", 2))
                path.write_text('{"voice":"Rosie","speed":1.5}', encoding="utf-8")
                self.assertEqual(reader.preferences(), ("Rosie", 1.5))
                path.write_text('{"voice":"Heart (US)","speed":2}', encoding="utf-8")
                with patch.object(reader, "VOICES", {"Rosie": 5}):
                    self.assertEqual(reader.preferences(), ("Rosie", 2))


@unittest.skipUnless(os.environ.get("TEST_READER_DESKTOP") == "1", "needs local model and audio")
class DesktopReader(unittest.TestCase):
    def test_preview_pause_stop_and_resume(self):
        from reader.__main__ import Reader
        from reader.audio import Speaker
        from speech import VOICES

        root = tk.Tk()
        root.withdraw()
        with TemporaryDirectory() as folder, patch("reader.__main__.PREFS", Path(folder) / "preferences.json"):
            app = Reader(root)
        self.addCleanup(app.close)
        expected = "Heart (US)" if "Heart (US)" in VOICES else "Rosie"
        self.assertEqual((app.combo.get(), app.speed), (expected, 2))
        self.assertEqual(tuple(app.combo["values"]), tuple(VOICES))
        session = app.session
        self.assertFalse(app.keys.unavailable)
        samples = []
        write = Speaker.enqueue

        def silent(device, pcm):
            samples.append((time.perf_counter(), len(pcm), any(pcm)))
            write(device, bytes(len(pcm)))

        def wait_for(condition, limit=30):
            end = time.perf_counter() + limit
            while not condition():
                root.update()
                self.assertFalse(session.failed, session.status)
                self.assertLess(time.perf_counter(), end, session.status)
                time.sleep(.005)

        with patch.object(Speaker, "enqueue", silent):
            wait_for(lambda: session.status == "Ready")
            start = time.perf_counter()
            app.preview.invoke()
            wait_for(lambda: bool(samples))
            print(f"Preview to first buffer {(samples[0][0] - start) * 1000:.0f} ms")
            self.assertGreater(samples[0][1], 0)
            self.assertTrue(samples[0][2])
            app.pause.invoke()
            self.assertTrue(session.paused)
            app.shortcut("pause", None)
            self.assertFalse(session.paused)
            wait_for(lambda: session.status == "Finished")
            self.assertGreaterEqual(len(samples), 2)
            self.assertTrue(all(x[2] for x in samples))
            app.preview.invoke()
            wait_for(lambda: session.renderer.ticket is not None)
            count = len(samples)
            app.shortcut("selection", None)
            wait_for(lambda: session.renderer.ticket is None)
            self.assertEqual(len(samples), count)
            self.assertFalse(session.active)
            self.assertFalse(session.speaker.device)


if __name__ == "__main__":
    unittest.main()
