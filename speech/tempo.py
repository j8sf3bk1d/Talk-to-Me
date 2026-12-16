"""Pitch-preserving tempo adjustment for one normalized mono speech phrase."""

from fractions import Fraction

from .levels import SAMPLE_RATE


BASE_RATE = 1.25


def speed_up(pcm: bytes, factor: float) -> bytes:
    import av

    if not pcm or len(pcm) % 2 or not 1 < factor <= 2 / BASE_RATE:
        raise ValueError("Expected mono 16-bit speech and a valid tempo increase.")

    # Separate filter state prevents the last syllable of one read leaking into another.
    clock = Fraction(1, SAMPLE_RATE)
    graph = av.filter.Graph()
    graph.threads = 1
    source = graph.add_abuffer(sample_rate=SAMPLE_RATE, format="s16", layout="mono", time_base=clock)
    tempo = graph.add("atempo", f"{factor:g}")
    sink = graph.add("abuffersink")
    source.link_to(tempo)
    tempo.link_to(sink)
    graph.configure()

    frame = av.AudioFrame(format="s16", layout="mono", samples=len(pcm) // 2)
    frame.sample_rate = SAMPLE_RATE
    frame.time_base = clock
    frame.pts = 0
    frame.planes[0].update(pcm)
    source.push(frame)
    source.push(None)  # Flush the last partial frame, including the end of the phrase.
    chunks = []
    while True:
        try:
            output = sink.pull()
        except av.error.EOFError:
            break
        # FFmpeg may allocate trailing alignment bytes outside the valid samples.
        chunks.append(bytes(output.planes[0])[:2 * output.samples])
    if not chunks:
        raise RuntimeError("No speech after tempo adjustment.")
    return b"".join(chunks)
