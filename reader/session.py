"""Only the current session may produce sound, even on rapid stop / restart."""

import os
from multiprocessing import Pipe, Process
from queue import SimpleQueue
from threading import Thread
from time import monotonic

from .text import phrases


def render(pipe, initial_voice):
    # Native tokenization errors may include text. Silence the model's
    # diagnostic stream in this child only, including under pythonw.
    with open(os.devnull, "wb") as sink:
        os.dup2(sink.fileno(), 2)
    from speech import Engine

    engine = Engine(initial_voice)
    pipe.send(None)
    while True:
        try:
            text, voice, speed = pipe.recv()
        except EOFError:
            return
        try:
            pcm = engine.synthesize(text, voice, speed)
        except Exception:
            # Never relay model errors containing input text.
            pcm = b""
        pipe.send(pcm)
        del text, pcm


class Renderer:
    """One warm process, one phrase in flight. No model call can hold Tk's GIL."""

    def __init__(self, initial_voice=None):
        self.pipe, child = Pipe()
        self.process = Process(target=render, args=(child, initial_voice), daemon=True)
        self.process.start()
        child.close()
        self.ready = False
        self.ticket = None

    def submit(self, ticket, text, voice, speed):
        self.pipe.send((text, voice, speed))
        self.ticket = ticket

    def poll(self):
        if not self.process.is_alive():
            raise EOFError
        if self.pipe.poll():
            data = self.pipe.recv()
            self.ready = True
            ticket, self.ticket = self.ticket, None
            if ticket is not None:
                return ticket, data

    def close(self):
        self.pipe.close()
        if self.process.is_alive():
            self.process.terminate()
        self.process.join(timeout=2)


class Session:
    def __init__(self, renderer, speaker):
        self.renderer = renderer
        self.speaker = speaker
        self.results = SimpleQueue()
        self.ticket = 0
        self.active = self.paused = self.failed = False
        self.status = "Loading voices…"
        self.parts = []
        self.waiting = []

    def stop(self, status="Stopped", error=False):
        self.ticket += 1
        self.active = self.paused = False
        self.parts.clear()
        self.waiting.clear()
        try:
            self.speaker.stop()
        except OSError as exc:
            status, error = str(exc), True
        self.status, self.failed = status, error

    def start(self, source, voice, speed):
        self.stop("Getting text…")
        self.active = True
        self.voice, self.speed = voice, speed
        self.sent = 0
        self.start_deadline = monotonic() + 4.5
        self.hold_until = 0

        def capture(ticket):
            try:
                self.results.put((ticket, phrases(source()), None))
            except (RuntimeError, ValueError) as exc:
                self.results.put((ticket, [], str(exc)))
            except Exception:
                self.results.put((ticket, [], "Cannot read this source. Try copying the passage."))

        Thread(target=capture, args=(self.ticket,), daemon=True).start()

    def pause(self):
        if self.active:
            try:
                self.speaker.pause(not self.paused)
                self.paused = not self.paused
            except OSError as exc:
                self.stop(str(exc), True)

    def tick(self):
        if not self.renderer:
            return
        try:
            self._advance()
        except (EOFError, BrokenPipeError, ConnectionError):
            self.stop("Voice engine stopped. Run Setup and restart the reader.", True)
            self.renderer.close()
            self.renderer = None
        except (OSError, ValueError) as exc:
            self.stop(str(exc), True)

    def _advance(self):
        while not self.results.empty():
            ticket, parts, error = self.results.get()
            if ticket == self.ticket:
                if error:
                    self.stop(error, True)
                    return
                self.parts = parts
                self.status = "Preparing speech…"
        reply = self.renderer.poll()
        if reply and reply[0] == self.ticket:
            pcm = reply[1]
            if not pcm:
                self.stop("No playable speech. Try a different passage.", True)
                return
            self.waiting.append(pcm)
            # A short opener can finish before the next fast phrase is ready.
            # Start rendering the second immediately and bound the head start
            # by time since activation, including any time spent on capture.
            if self.sent == 1 and len(self.parts) > 1 and self.speed > 1.25:
                self.hold_until = min(self.start_deadline, monotonic() + 1.5)
        if not self.active:
            if self.renderer.ready and self.status == "Loading voices…":
                self.status = "Ready"
            return
        if self.paused:
            self.status = "Paused"
            return
        if self.waiting and (len(self.waiting) > 1 or monotonic() >= self.hold_until):
            for pcm in self.waiting:
                self.speaker.enqueue(pcm)
            self.waiting.clear()
            self.hold_until = 0
        queued = self.speaker.queued()
        if not self.parts or not self.renderer.ready:
            return
        # Keep two phrases ahead of the one playing. A short sentence
        # alone may finish while a longer one is still rendering.
        if self.renderer.ticket is None and queued < 3:
            if self.sent < len(self.parts):
                self.renderer.submit(self.ticket, self.parts[self.sent], self.voice, self.speed)
                self.sent += 1
            elif not queued:
                self.stop("Finished")
                return
        if queued:
            playing = self.sent - queued - int(self.renderer.ticket is not None) + 1
            self.status = f"Reading  ·  {playing} of {len(self.parts)}"
        else:
            self.status = "Preparing speech…"
