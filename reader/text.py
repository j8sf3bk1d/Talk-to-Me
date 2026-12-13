"""Form short phrases for first sound and longer ones for steady playback."""

import re

MAX_TEXT = 100_000


def phrases(text: str) -> list[str]:
    if len(text) > MAX_TEXT:
        raise ValueError("Choose a shorter passage (up to 100,000 characters).")
    # UI Automation can put an object marker in place of an inline image.
    # Separate adjacent words without sending the marker to the voice.
    text = text.replace("\ufffc", " ")
    result = []
    for line in re.split(r"\n\s*\n", text):
        line = " ".join(line.split())
        while line:
            # Ramp up gradually so audio from a short opener can cover
            # the render time of the next phrase.
            limit = min(96 + 15 * len(result), 125)
            if len(line) <= limit:
                result.append(line)
                break
            # Prefer a pause, even if that costs some throughput. For a
            # long unbroken token ensure progress without losing characters.
            window = line[:limit + 1]
            cut = 0
            for pattern in (r'(?<=[.!?]) ', r'(?<=[,;:]) ', ' '):
                breaks = [m.start() for m in re.finditer(pattern, window)]
                if breaks and breaks[-1] >= limit // 4:
                    cut = breaks[-1]
                    break
            cut = cut or limit
            result.append(line[:cut])
            line = line[cut:].lstrip()
    if not result:
        raise ValueError("No text found. Highlight a passage and try again.")
    return result
