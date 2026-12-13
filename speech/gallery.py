"""Make a portable audition page from the reader's synthetic voice samples."""

import base64
import argparse
import json
import wave
from array import array
from pathlib import Path

from reader.text import phrases
from . import Engine, SAMPLE_RATE, VOICES, kokoro
from .samples import OUTPUT, SAMPLE

PASSAGE = (
    "The first time I took the night train, I expected to sleep through most of the journey. "
    "Instead, I watched the last few houses disappear behind the hills. "
    "A little after midnight we stopped at a small station where three people were waiting with their bags. "
    "The platform clock was almost ten minutes slow. "
    "By morning, the tracks followed a river through a valley of farms and villages. "
    "At seven thirty the conductor announced the next stop. "
    "I packed my notebook, finished my coffee, and went to find a seat on the other side so I could see the mountains."
)
TRIALS = {"passage-2x": (PASSAGE, 2), "2x": (SAMPLE, 2), "1x": (SAMPLE, 1)}


def prepare(refresh=False):
    """Render missing fixed prompts, or replace all of them on request."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    engine = None
    for voice in VOICES:
        for kind, (prompt, rate) in TRIALS.items():
            target = OUTPUT / f"{voice}-{kind}.wav"
            if target.exists() and not refresh:
                continue
            print(f"Rendering {target.name}", flush=True)
            engine = engine or Engine()
            pcm = b"".join(engine.synthesize(part, voice, rate) for part in phrases(prompt))
            temp = target.with_suffix(".wav.tmp")
            with wave.open(str(temp), "wb") as audio:
                audio.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
                audio.writeframes(pcm)
            temp.replace(target)


def encode(path):
    with wave.open(str(path), "rb") as audio:
        if audio.getparams()[:3] != (1, 2, SAMPLE_RATE):
            raise ValueError(f"Unexpected audio format in {path.name}")
        samples = array("h", audio.readframes(audio.getnframes()))
        if not any(samples) or len(samples) != audio.getnframes():
            raise ValueError(f"Empty or truncated audio in {path.name}")
    bars = 160
    peaks = [max(map(abs, samples[i*len(samples)//bars:(i+1)*len(samples)//bars]))
             for i in range(bars)]
    maximum = max(peaks)
    return {"duration": len(samples) / SAMPLE_RATE,
            "peaks": [round(100 * (peak / maximum) ** 0.6) for peak in peaks],
            "src": "data:audio/wav;base64," + base64.b64encode(path.read_bytes()).decode("ascii")}


def build():
    voices = [
        {"name": voice, "engine": "Kokoro" if voice in kokoro.VOICES else "KittenTTS",
         "clips": {key: encode(OUTPUT / f"{voice}-{key}.wav") for key in TRIALS}}
        for voice in VOICES
    ]
    payload = json.dumps({"voices": voices, "passage": PASSAGE, "sample": SAMPLE},
                         separators=(",", ":")).replace("<", r"\u003c")
    template = Path(__file__).with_name("gallery.html").read_text(encoding="utf-8")
    page = OUTPUT.parent / "Voice comparison.html"
    page.write_text(template.replace("/*AUDITIONS*/", payload), encoding="utf-8")
    print(page)
    return page


def serve(page):
    """Serve this one artifact on loopback for browsers that require HTTP."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Gallery(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/" or self.headers.get("Host") != "127.0.0.1:8765":
                self.send_error(404)
                return
            data = page.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(data)

    with ThreadingHTTPServer(("127.0.0.1", 8765), Gallery) as server:
        print("Open http://127.0.0.1:8765/ · Ctrl+C to stop", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="preview the gallery on localhost")
    parser.add_argument("--refresh", action="store_true", help="regenerate all fixed voice samples")
    args = parser.parse_args()
    prepare(args.refresh)
    page = build()
    if args.serve:
        serve(page)
