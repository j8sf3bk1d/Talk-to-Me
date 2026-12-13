"""Compare local voices on fixed, non-user text without touching audio devices."""

from pathlib import Path
from time import perf_counter
import wave

from . import Engine, SAMPLE_RATE, VOICES

SAMPLE = "The last train leaves at seven thirty."
OUTPUT = Path(__file__).resolve().parents[1] / "out" / "voices"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    engine = Engine()
    print(f"Load and warm up: {perf_counter() - start:.3f}s", flush=True)
    for voice in VOICES:
        for speed in (2, 1):
            start = perf_counter()
            pcm = engine.synthesize(SAMPLE, voice, speed)
            elapsed = perf_counter() - start
            duration = len(pcm) / (2 * SAMPLE_RATE)
            print(f"{voice} {speed}x: {elapsed:.3f}s synthesis, {duration:.3f}s audio", flush=True)
            with wave.open(str(OUTPUT / f"{voice}-{speed}x.wav"), "wb") as wav:
                wav.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
                wav.writeframes(pcm)


if __name__ == "__main__":
    main()
