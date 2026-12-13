"""User-requested, read-only text capture from a foreground Windows control."""

from pathlib import Path
import re
import subprocess
from threading import Lock
from time import perf_counter


HELPER = Path(__file__).resolve().parents[1] / "build" / "Capture.exe"
LOG = HELPER.parents[1] / ".cache" / "capture.log"
TIMEOUT = 8.0
_LOG_LOCK = Lock()
_STAGE = re.compile(rb"(start|focus|ancestors|pattern|selection|text|document|verify|complete) ([0-9]{1,6})")
_ERRORS = {
    2: "Focus changed. Return to the text and try again.",
    3: "Can't read protected text.",
    4: "Focus the text area or copy the passage and read the clipboard.",
    5: "Highlight one passage and try again.",
    6: "No readable text here. Focus the document and try again.",
    7: "Too much text. Highlight a shorter passage.",
}


def _diagnose(mode, started, stderr, outcome):
    """Keep only known helper milestones and timings, even on a partial read."""
    elapsed = round((perf_counter() - started) * 1000)
    if elapsed < 1000 and outcome != "timeout":
        return
    stages = []
    for line in (stderr or b"").splitlines():
        if match := _STAGE.fullmatch(line):
            stages.append(f"{match[1].decode()}={int(match[2])}")
    record = f"{mode} {outcome} elapsed_ms={elapsed} " + " ".join(stages or ["launch"]) + "\n"
    try:
        with _LOG_LOCK:
            LOG.parent.mkdir(exist_ok=True)
            reset = LOG.exists() and LOG.stat().st_size + len(record) > 32768
            with LOG.open("w" if reset else "a", encoding="ascii", newline="\n") as log:
                log.write(record)
    except OSError:
        pass  # Local diagnostics must never prevent a read.


def read(mode: str, hwnd: int) -> str:
    """Run off the UI thread. Pass the foreground HWND saved at hotkey time."""
    if mode not in ("selection", "document"):
        raise RuntimeError("Choose selection or document.")
    if type(hwnd) is not int or not 0 < hwnd < 2**63:
        raise RuntimeError(_ERRORS[2])

    # A stalled accessibility provider must not hang the reader indefinitely.
    started = perf_counter()
    try:
        result = subprocess.run(
            [str(HELPER), mode, str(hwnd)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        _diagnose(mode, started, exc.stderr, "timeout")
        raise RuntimeError("Text capture timed out. Retry or copy and use Read clipboard.") from None
    except OSError:
        raise RuntimeError("Can't start text capture. Run setup again.") from None

    _diagnose(mode, started, result.stderr, "failed" if result.returncode else "ok")
    if result.returncode:
        raise RuntimeError(_ERRORS.get(result.returncode, _ERRORS[4]))
    try:
        text = result.stdout.decode("utf-8").strip()
    except UnicodeDecodeError:
        raise RuntimeError(_ERRORS[4]) from None
    if not text:
        raise RuntimeError(_ERRORS[5 if mode == "selection" else 6])
    return text
