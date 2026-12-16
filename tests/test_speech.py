from array import array
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from speech import Engine, SAMPLE_RATE, VOICES, installed
from speech.levels import loudness, normalize
from speech.samples import SAMPLE
from speech.setup import unpack
from speech.tempo import speed_up


class ProvisioningTests(unittest.TestCase):
    def test_bad_pack_never_extracted(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / "bad.tar.bz2"
            archive.write_bytes(b"bad")
            with self.assertRaisesRegex(RuntimeError, "Unexpected voice pack"):
                unpack(archive, Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [archive])

    def test_absent_model_fails_offline(self):
        with TemporaryDirectory() as folder, patch("speech.MODEL", Path(folder)):
            with self.assertRaisesRegex(RuntimeError, "speech.setup"):
                Engine()


class LevelTests(unittest.TestCase):
    @staticmethod
    def tone(amplitude, frequency=1000):
        return [amplitude * math.sin(2 * math.pi * frequency * i / SAMPLE_RATE)
                for i in range(SAMPLE_RATE)]

    def test_mono_reference_and_gating(self):
        # A 1 kHz sine with a -20 dBFS peak measures about -23 LUFS in mono.
        tone = self.tone(0.1)
        self.assertAlmostEqual(loudness(tone), -23, delta=0.1)
        self.assertAlmostEqual(loudness(self.tone(0.1, 100)), -24.8, delta=0.1)
        self.assertAlmostEqual(loudness(self.tone(0.1, 4000)), -19.7, delta=0.1)
        self.assertAlmostEqual(loudness(tone * 4 + self.tone(0.001) * 8), -23, delta=0.35)

    def test_gain_in_both_directions_and_short_phrases(self):
        for scale in (0.04, 0.7):
            for length in (SAMPLE_RATE, 3793):
                pcm = array("h", normalize(self.tone(scale)[:length]))
                self.assertEqual(len(pcm), length)
                self.assertAlmostEqual(loudness([x / 32768 for x in pcm]), -20, delta=0.1)
        self.assertEqual(normalize([0.0] * 2500), bytes(5000))
        self.assertEqual(normalize([]), b"")
        self.assertLessEqual(max(array("h", normalize(self.tone(0.001)))), 185)

    def test_limiter_catches_both_polarities_and_recovers(self):
        tone = self.tone(0.06)[:-19]
        for index in (0, 119, 120, 6011, -1):
            tone[index] = 1.2 if index % 2 else -1.2
        pcm = array("h", normalize(tone))
        self.assertEqual(len(pcm), len(tone))
        self.assertLessEqual(max(map(abs, pcm)), round(32767 * 10 ** (-2 / 20)))
        self.assertLess(pcm[0], -20000)
        self.assertGreater(pcm[-1], 20000)
        self.assertGreater(max(pcm[-2400:-240]), 3000)


class TempoTests(unittest.TestCase):
    def test_worker_warms_selected_voice_and_recovers_from_optional_pack_failure(self):
        with patch("speech.installed", return_value=True), patch("sherpa_onnx.OfflineTts"), \
                patch("sherpa_onnx.OfflineTtsConfig") as config, patch.object(Engine, "synthesize") as synth:
            config.return_value.validate.return_value = True
            Engine("Heart (US)")
            synth.assert_called_once_with("Ready.", "Heart (US)", 2)
            synth.reset_mock()
            synth.side_effect = [RuntimeError("invalid pack"), b"ok"]
            Engine("Heart (US)")
            self.assertEqual([call.args[1] for call in synth.call_args_list], ["Heart (US)", "Rosie"])

    def test_all_speeds_and_direct_comparison(self):
        engine = Engine.__new__(Engine)
        engine._tts = Mock()
        sound = engine._tts.generate.return_value
        sound.sample_rate, sound.samples = SAMPLE_RATE, [0.1] * 100
        with patch("speech.normalize", return_value=b"normal"), patch(
                "speech.speed_up", return_value=b"fast") as adjust:
            for rate in (0.75, 1, 1.25, 1.5, 1.75, 2):
                adjust.reset_mock()
                result = engine.synthesize("First word.", "Rosie", rate)
                self.assertEqual(engine._tts.generate.call_args.kwargs["speed"], min(1.25, rate))
                if rate <= 1.25:
                    adjust.assert_not_called()
                    self.assertEqual(result, b"normal")
                else:
                    adjust.assert_called_once_with(b"normal", rate / 1.25)
                    self.assertEqual(result, b"fast")
            self.assertEqual(engine.synthesize("First word.", "Rosie", 2, direct=True), b"normal")
            self.assertEqual(engine._tts.generate.call_args.kwargs["speed"], 2)

    def test_pitch_duration_and_independent_phrases(self):
        tone = array("h", (round(9000 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE))
                           for i in range(SAMPLE_RATE))).tobytes()
        for factor in (1.2, 1.4, 1.6):
            samples = array("h", speed_up(tone, factor))
            self.assertAlmostEqual(len(samples) / SAMPLE_RATE, 1 / factor, delta=0.03)
            cycles = sum(a <= 0 < b for a, b in zip(samples, samples[1:]))
            self.assertAlmostEqual(cycles * SAMPLE_RATE / len(samples), 440, delta=4)
            self.assertFalse(any(speed_up(bytes(len(tone)), factor)))

    def test_bad_input(self):
        for pcm, factor in ((b"", 1.6), (b"x", 1.2), (b"ab", 1), (b"ab", 2)):
            with self.assertRaises(ValueError):
                speed_up(pcm, factor)


class SpeechTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = Engine()

    def test_audio_and_speed(self):
        voice = next(iter(VOICES))
        normal = self.engine.synthesize(SAMPLE, voice, 1)
        fast = self.engine.synthesize(SAMPLE, voice, 2)
        self.assertIsInstance(fast, bytes)
        self.assertGreater(len(fast), SAMPLE_RATE)
        self.assertGreater(max(array("h", fast)), 1_000)
        self.check_levels(fast)
        self.assertAlmostEqual(len(normal) / len(fast), 2, delta=0.3)

    def check_levels(self, pcm):
        samples = [x / 32768 for x in array("h", pcm)]
        self.assertAlmostEqual(loudness(samples), -20, delta=1.25)
        self.assertLessEqual(max(map(abs, samples)), 0.795)

    @unittest.skipUnless(installed(optional=True), "optional Kokoro pack")
    def test_kokoro_speed(self):
        normal = self.engine.synthesize(SAMPLE, "Heart (US)", 1)
        fast = self.engine.synthesize(SAMPLE, "Heart (US)", 2)
        self.assertGreater(max(array("h", fast)), 1000)
        self.check_levels(fast)
        self.assertAlmostEqual(len(normal) / len(fast), 2, delta=0.35)

    def test_voice_and_number(self):
        first, second, *_ = VOICES
        a = self.engine.synthesize("1234", first, 2)
        b = self.engine.synthesize("1234", second, 2)
        self.assertNotEqual(a, b)
        self.assertTrue(a and b)

    def test_bad_inputs(self):
        voice = next(iter(VOICES))
        for args in [
            ("", voice, 1), ("x" * 221, voice, 1), ("a\0b", voice, 1),
            ("test", "Unknown", 1), ("test", voice, 0), ("test", voice, 2.5),
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.engine.synthesize(*args)
