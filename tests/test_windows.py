"""Opt-in Windows integration. Exercise the real renderer and device with silent output."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import tkinter as tk
import unittest
from unittest.mock import Mock, patch


class VoicePreferences(unittest.TestCase):
    def test_default_fallback_and_saved_choice(self):
        from reader import __main__ as reader

        with TemporaryDirectory() as folder:
            path = Path(folder) / "preferences.json"
            with patch.object(reader, "PREFS", path), patch.object(
                reader, "VOICES", {"Rosie": 5, "Heart (US)": 3}
            ):
                self.assertEqual(reader.preferences(), ("Heart (US)", 2, 100, False))
                path.write_text('{"voice":"Rosie","speed":1.5}', encoding="utf-8")
                self.assertEqual(reader.preferences(), ("Rosie", 1.5, 100, False))
                path.write_text('{"voice":"Heart (US)","speed":2}', encoding="utf-8")
                with patch.object(reader, "VOICES", {"Rosie": 5}):
                    self.assertEqual(reader.preferences(), ("Rosie", 2, 100, False))

    def test_volume_does_not_reset_other_preferences(self):
        from reader import __main__ as reader

        with TemporaryDirectory() as folder, patch.object(reader, "PREFS", Path(folder) / "prefs"):
            for level in (False, -1, "60", 121, 30.5, 0):
                data = {"voice": "Rosie", "speed": 1.25, "volume": level, "muted": "false"}
                reader.PREFS.write_text(json.dumps(data))
                self.assertEqual(reader.preferences(), ("Rosie", 1.25, 100, False))
            reader.PREFS.write_text('{"volume": 32, "muted": true}')
            self.assertEqual(reader.preferences()[2:], (32, True))


class StreamVolume(unittest.TestCase):
    def test_volume_before_open_during_pause_and_after_reopen(self):
        from reader import audio

        with patch.object(audio, "winmm") as api:
            api.waveOutOpen.side_effect = lambda handle, *_: setattr(handle._obj, "value", 123)
            for name in ("waveOutSetVolume", "waveOutPrepareHeader", "waveOutWrite", "waveOutPause",
                         "waveOutRestart", "waveOutReset", "waveOutUnprepareHeader", "waveOutClose"):
                getattr(api, name).return_value = 0
            speaker = audio.Speaker()
            speaker.set_volume(50)
            api.waveOutSetVolume.assert_not_called()
            speaker.enqueue(bytes(400))
            handle, value = api.waveOutSetVolume.call_args.args
            self.assertIs(handle, speaker.device)
            self.assertEqual(value.value, 0x80008000)
            speaker.pause(True)
            speaker.set_volume(0)
            self.assertEqual(api.waveOutSetVolume.call_args.args[1].value, 0)
            speaker.pause(False)
            speaker.set_volume(100)
            self.assertEqual(api.waveOutSetVolume.call_args.args[1].value, 0xffffffff)
            self.assertEqual(speaker.queued(), 1)
            api.waveOutReset.assert_not_called()
            speaker.stop()
            speaker.enqueue(bytes(400))
            self.assertIs(api.waveOutSetVolume.call_args.args[0], speaker.device)
            self.assertEqual(api.waveOutSetVolume.call_count, 4)
            speaker.stop()

    def test_volume_failure_does_not_play_at_full_level(self):
        from reader import audio

        with patch.object(audio, "winmm") as api:
            api.waveOutOpen.side_effect = lambda handle, *_: setattr(handle._obj, "value", 123)
            api.waveOutSetVolume.return_value = 8
            speaker = audio.Speaker()
            speaker.set_volume(0)
            with self.assertRaisesRegex(OSError, "volume"):
                speaker.enqueue(bytes(400))
            api.waveOutWrite.assert_not_called()


@unittest.skipUnless(os.environ.get("TEST_VOLUME_DESKTOP") == "1", "needs desktop Tk")
class VolumeControls(unittest.TestCase):
    def test_mute_restore_and_save_while_reading(self):
        from reader import __main__ as reader

        with TemporaryDirectory() as folder, patch.object(reader, "PREFS", Path(folder) / "prefs"), \
                patch.object(reader, "Hotkeys", return_value=Mock(unavailable=set())), \
                patch.object(reader, "Renderer", return_value=Mock(ready=True, poll=lambda: None)), \
                patch.object(reader, "Speaker"):
            root = tk.Tk()
            root.withdraw()
            app = reader.Reader(root)
            try:
                session = app.session
                session.active = True
                root.after_cancel(app.update_timer)
                app.update()
                self.assertEqual(app.preview["state"], "disabled")
                app.slider.set(42)
                root.update()
                session.speaker.set_volume.assert_called_with(42)
                session.pause()
                app.mute.invoke()
                session.speaker.set_volume.assert_called_with(0)
                self.assertTrue(session.paused)
                self.assertEqual(app.level["text"], "0%")
                app.mute.invoke()
                session.speaker.set_volume.assert_called_with(42)
                app.mute.invoke()
                session.speaker.stop.assert_not_called()
            finally:
                app.close()
            self.assertEqual(reader.preferences()[2:], (42, True))


@unittest.skipUnless(os.environ.get("TEST_READER_DESKTOP") == "1", "needs local model and audio")
class DesktopReader(unittest.TestCase):
    def test_preview_pause_stop_and_resume(self):
        from reader.__main__ import Reader
        from reader.audio import Speaker, DWORD, c, check, winmm
        from speech import VOICES

        root = tk.Tk()
        root.withdraw()
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch("reader.__main__.PREFS", Path(folder) / "preferences.json"))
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

        def stream_level():
            value = DWORD()
            check(winmm.waveOutGetVolume(session.speaker.device, c.byref(value)))
            return (value.value & 0xffff) / 0xffff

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
            app.slider.set(50)
            self.assertAlmostEqual(stream_level(), 0.5, delta=0.05)
            app.pause.invoke()
            self.assertTrue(session.paused)
            app.mute.invoke()
            self.assertEqual(stream_level(), 0)
            app.mute.invoke()
            self.assertAlmostEqual(stream_level(), 0.5, delta=0.05)
            app.slider.set(100)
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
