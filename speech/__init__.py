"""Single-worker, offline English speech for the Windows reader."""

from pathlib import Path

from . import kokoro
from .levels import SAMPLE_RATE, normalize
from .tempo import BASE_RATE, speed_up

MODEL = Path(__file__).resolve().parents[1] / ".cache" / "voices" / "kitten-nano-en-v0_8-fp32"
SHA256 = "16092117bfe591ddcd58d078e1454603b8e1caea46f85653b2c2efae76bd883e"
# Match the voice aliases to the ID order in this specific model's metadata.
VOICES = {
    "Rosie": 5,
    "Jasper": 0,
    "Luna": 3,
    "Bruno": 2,
    "Kiki": 7,
    "Hugo": 4,
}


def installed(optional=False) -> bool:
    model = kokoro.MODEL if optional else MODEL
    marker = model / ".installed"
    return (
        marker.is_file()
        and marker.read_bytes() == (kokoro.SHA256 if optional else SHA256).encode("ascii")
        and all((model / name).is_file() for name in (
            "model.onnx" if optional else "model.fp32.onnx", "voices.bin", "tokens.txt", "espeak-ng-data/phondata",
        ))
    )


if installed(optional=True):
    VOICES.update(kokoro.VOICES)


class Engine:
    def __init__(self, initial_voice=None):
        if not installed():
            raise RuntimeError("Voice files missing. Run python -m speech.setup.")

        import sherpa_onnx as sherpa

        kitten = sherpa.OfflineTtsKittenModelConfig(
            model=str(MODEL / "model.fp32.onnx"),
            voices=str(MODEL / "voices.bin"),
            tokens=str(MODEL / "tokens.txt"),
            data_dir=str(MODEL / "espeak-ng-data"),
        )
        config = sherpa.OfflineTtsConfig(
            model=sherpa.OfflineTtsModelConfig(kitten=kitten, num_threads=4)
        )
        if not config.validate():
            raise RuntimeError("Invalid voice files. Run python -m speech.setup.")
        self._kokoro = None
        self._tts = sherpa.OfflineTts(config)
        # Bring the first inference and phonemizer setup out of the hotkey path.
        try:
            self.synthesize("Ready.", initial_voice or next(iter(VOICES)), 2)
        except (RuntimeError, OSError, ValueError):
            # A damaged optional pack should still let the user choose Kitten.
            if initial_voice not in kokoro.VOICES:
                raise
            self._kokoro = None
            self.synthesize("Ready.", next(iter(VOICES)), 2)

    def synthesize(self, text: str, voice: str, speed: float, *, direct=False) -> bytes:
        if voice not in VOICES or not 0.75 <= speed <= 2:
            raise ValueError("Choose an available voice and a speed from 0.75 to 2.")
        if not text.strip() or len(text) > 220 or "\0" in text:
            raise ValueError("Expected a short, non-empty speech segment.")
        tts = self._tts
        if voice in kokoro.VOICES:
            if self._kokoro is None:
                self._kokoro = kokoro.load()
            tts = self._kokoro
        # Fast model speech can swallow the first word. Keep direct mode for comparisons.
        rate = speed if direct else min(BASE_RATE, speed)
        audio = tts.generate(text, sid=VOICES[voice], speed=rate)
        samples = audio.samples
        if audio.sample_rate != SAMPLE_RATE or not samples:
            raise RuntimeError("No speech generated for this passage.")
        pcm = normalize(samples)
        return speed_up(pcm, speed / rate) if speed > rate else pcm
