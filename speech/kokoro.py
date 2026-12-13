"""Optional, larger set of English voices for the listening comparison."""

from pathlib import Path

MODEL = Path(__file__).resolve().parents[1] / ".cache" / "voices" / "kokoro-multi-lang-v1_0"
SHA256 = "60703707bc05ccd48d60e1eb723f38b07d6e474795a0b6a588d7220400e0f7a4"
SIZE = 349_886_476
VOICES = {"Heart (US)": 3, "Michael (US)": 16, "Bella (US)": 2,
          "Emma (UK)": 21, "George (UK)": 26, "Daniel (UK)": 24}


def load():
    import sherpa_onnx as sherpa

    kokoro = sherpa.OfflineTtsKokoroModelConfig(
        model=str(MODEL / "model.onnx"),
        voices=str(MODEL / "voices.bin"),
        tokens=str(MODEL / "tokens.txt"),
        data_dir=str(MODEL / "espeak-ng-data"),
        lang="en-us",
    )
    config = sherpa.OfflineTtsConfig(
        model=sherpa.OfflineTtsModelConfig(kokoro=kokoro, num_threads=4)
    )
    if not config.validate():
        raise RuntimeError("Invalid Kokoro voice files.")
    return sherpa.OfflineTts(config)
