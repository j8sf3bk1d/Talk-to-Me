import time
import unittest
from threading import Event
from unittest.mock import Mock, call, patch

from reader.session import Session
from reader.text import MAX_TEXT, phrases


class Phrases(unittest.TestCase):
    def test_images_separate_words_and_do_not_make_empty_phrases(self):
        self.assertEqual(phrases("First\ufffcstop.\n\n\ufffc\n\nLast."), ["First stop.", "Last."])
        with self.assertRaisesRegex(ValueError, "No text"):
            phrases("\ufffc \ufffc")

    def test_phrase_bounds_and_paragraphs(self):
        text = "Meet at 3.14 this afternoon. " + "A sentence. " * 80 + "\n\nNext.\nLine."
        parts = phrases(text)
        self.assertLessEqual(len(parts[0]), 96)
        self.assertTrue(parts[0].endswith("."))
        self.assertEqual(parts[-1], "Next. Line.")
        self.assertEqual(" ".join(parts), " ".join(text.split()))
        self.assertTrue(all(0 < len(part) <= 200 for part in parts))

    def test_limits(self):
        self.assertEqual("".join(phrases("a" * 3000)), "a" * 3000)
        for text in ("", "\t\n ", "a" * (MAX_TEXT + 1)):
            with self.assertRaises(ValueError):
                phrases(text)


class FakeRenderer:
    ready = True
    ticket = None
    response = None

    def submit(self, ticket, text, voice, speed):
        self.ticket = ticket
        self.request = text, voice, speed

    def poll(self):
        if self.response is not None:
            ticket, self.ticket = self.ticket, None
            pcm, self.response = self.response, None
            return ticket, pcm


class Playback(unittest.TestCase):
    def setUp(self):
        self.reset_session()

    def reset_session(self):
        self.speaker = Mock()
        self.speaker.queued.return_value = 0
        self.engine = FakeRenderer()
        self.session = Session(self.engine, self.speaker)

    def start(self, text="One."):
        self.session.start(lambda: text, "Voice", 2)
        self.await_result()
        self.session.tick()

    def await_result(self):
        end = time.monotonic() + 1
        while self.session.results.empty() and time.monotonic() < end:
            time.sleep(.001)
        self.assertFalse(self.session.results.empty())

    def test_prefetch_is_bounded_and_finishes(self):
        self.start("First.\n\nSecond.\n\nThird.\n\nFourth.")
        for i, word in enumerate(("First.", "Second.", "Third."), 1):
            self.assertEqual(self.engine.request, (word, "Voice", 2))
            self.engine.response = b"pcm"
            self.speaker.queued.return_value = i
            self.session.tick()
        self.assertIsNone(self.engine.ticket)
        self.speaker.queued.return_value = 1
        self.session.tick()
        self.assertEqual(self.engine.request[0], "Fourth.")
        self.engine.response = b"pcm"
        self.session.tick()
        self.assertTrue(self.session.active)
        self.speaker.queued.return_value = 0
        self.session.tick()
        self.assertEqual(self.session.status, "Finished")
        self.assertFalse(self.session.active)

    @patch("reader.session.monotonic")
    def test_hybrid_prefetch_starts_when_second_phrase_arrives(self, now):
        now.return_value = 0
        self.start("First.\n\nSecond.")
        self.engine.response = b"ab"
        self.session.tick()
        self.speaker.enqueue.assert_not_called()
        self.assertEqual(self.engine.request[0], "Second.")
        self.session.pause()
        self.engine.response = b"cd"
        self.session.tick()
        self.speaker.enqueue.assert_not_called()
        self.session.pause()
        self.session.tick()
        self.assertEqual(self.speaker.enqueue.call_args_list, [call(b"ab"), call(b"cd")])

    @patch("reader.session.monotonic")
    def test_prefetch_deadlines(self, now):
        for first, deadline in ((0.5, 2), (4, 4.5), (6, 6)):
            self.reset_session()
            now.return_value = 0
            self.start("First.\n\nSecond.")
            now.return_value = first
            self.engine.response = b"ab"
            self.session.tick()
            if first < deadline:
                now.return_value = deadline - .01
                self.session.tick()
                self.speaker.enqueue.assert_not_called()
                now.return_value = deadline
                self.session.tick()
            self.speaker.enqueue.assert_called_once_with(b"ab")

    def test_stop_drops_both_held_first_and_late_second_phrase(self):
        self.start("First.\n\nSecond.")
        self.engine.response = b"old"
        self.session.tick()
        self.session.stop()
        self.start("New.")
        self.engine.response = b"late"
        self.session.tick()
        self.engine.response = b"new"
        self.session.tick()
        self.speaker.enqueue.assert_called_once_with(b"new")

    def test_slow_multi_phrase_starts_immediately(self):
        self.session.start(lambda: "First.\n\nSecond.", "Voice", 1.25)
        self.await_result()
        self.session.tick()
        self.engine.response = b"ab"
        self.session.tick()
        self.speaker.enqueue.assert_called_once_with(b"ab")

    def test_late_audio_after_restart_is_discarded(self):
        self.start()
        self.session.stop()
        self.start("New.")
        self.engine.response = b"stale"
        self.session.tick()
        self.speaker.enqueue.assert_not_called()
        self.assertEqual(self.engine.request[0], "New.")

    def test_late_selection_after_stop_is_discarded(self):
        signal = Event()
        self.session.start(lambda: signal.wait(1) and "Old.", "Voice", 2)
        self.session.stop()
        signal.set()
        self.await_result()
        self.session.tick()
        self.assertIsNone(self.engine.ticket)

    def test_pause_during_render_has_no_sound_until_resume(self):
        self.start()
        self.session.pause()
        self.engine.response = b"pcm"
        self.session.tick()
        self.speaker.enqueue.assert_not_called()
        self.session.pause()
        self.session.tick()
        self.speaker.enqueue.assert_called_once_with(b"pcm")

    def test_capture_failure_and_audio_failure(self):
        self.start("  ")
        self.assertTrue(self.session.failed)
        self.assertIsNone(self.engine.ticket)
        self.start()
        self.speaker.enqueue.side_effect = OSError("Device unavailable")
        self.engine.response = b"pcm"
        self.session.tick()
        self.assertFalse(self.session.active)
        self.assertEqual(self.session.status, "Device unavailable")
