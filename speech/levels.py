"""Phrase loudness and look-ahead peak limiting for mono 24 kHz speech."""

from array import array
import math


SAMPLE_RATE = 24_000
TARGET_LUFS = -20.0
MAX_BOOST_DB = 15.0
PEAK = 10 ** (-2.0 / 20)  # Sample ceiling, with headroom for reconstruction and MP3.


def loudness(samples):
    """Estimate integrated mono LUFS, using the whole phrase if shorter than 400 ms."""
    # BS.1770 K-weighting at 24 kHz. First the high shelf, then the RLB high-pass.
    # Keep both biquad states across 100 ms hops, resetting only between phrases.
    hop = SAMPLE_RATE // 10
    energies = []
    s1 = s2 = h1 = h2 = 0.0
    for start in range(0, len(samples), hop):
        power = 0.0
        for x in samples[start:start + hop]:
            y = 1.4879002209622763 * x + s1
            s1 = -2.2462054681411368 * x + 1.3902346051928203 * y + s2
            s2 = 0.904909123246438 * x - 0.5368384812603979 * y
            z = y + h1
            h1 = -2 * y + 1.9801441262289323 * z + h2
            h2 = y - 0.9802428178592764 * z
            power += z * z
        energies.append(power)

    if len(samples) < 4 * hop:
        blocks = [sum(energies) / max(1, len(samples))]
    else:
        blocks = [sum(energies[i:i + 4]) / (4 * hop)
                  for i in range(len(samples) // hop - 3)]
    # Gate at -70 LUFS, then 10 LU below the remaining mean.
    active = [p for p in blocks if p > 10 ** ((-70 + 0.691) / 10)]
    if not active:
        return -math.inf
    threshold = sum(active) / len(active) / 10
    gated = [p for p in active if p > threshold]
    return -0.691 + 10 * math.log10(sum(gated) / len(gated))


def normalize(samples):
    """Return signed 16-bit PCM with unchanged timing, before the user's volume."""
    level = loudness(samples)
    if level == -math.inf:
        return bytes(2 * len(samples))
    gain = 10 ** (min(MAX_BOOST_DB, TARGET_LUFS - level) / 20)
    # A phrase is already in memory. Look ahead one 5 ms block without padding
    # the audio. Both endpoints of each ramp must be safe for the entire block.
    step = SAMPLE_RATE // 200
    limits = []
    for start in range(0, len(samples), step):
        peak = max(map(abs, samples[start:start + step]))
        limits.append(PEAK / peak if peak * gain > PEAK else gain)
    limits.append(gain)
    current = limits[0]
    release = math.exp(-0.005 / 0.060)
    pcm = array("h")
    for i, start in enumerate(range(0, len(samples), step)):
        end = min(limits[i], limits[i + 1], gain - (gain - current) * release)
        slope = (end - current) / step
        pcm.extend(round(x * (current + j * slope) * 32767)
                   for j, x in enumerate(samples[start:start + step]))
        current = end
    return pcm.tobytes()
