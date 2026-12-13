from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from speech import Engine, SAMPLE_RATE, VOICES, installed
from speech.samples import SAMPLE
from speech.setup import unpack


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
        self.assertAlmostEqual(len(normal) / len(fast), 2, delta=0.3)

    @unittest.skipUnless(installed(optional=True), "optional Kokoro pack")
    def test_kokoro_speed(self):
        normal = self.engine.synthesize(SAMPLE, "Heart (US)", 1)
        fast = self.engine.synthesize(SAMPLE, "Heart (US)", 2)
        self.assertGreater(max(array("h", fast)), 1000)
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
