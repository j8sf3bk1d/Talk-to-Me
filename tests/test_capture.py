import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import capture
from capture.build import compile_cs


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.log = Path(self.enterContext(tempfile.TemporaryDirectory())) / "capture.log"
        self.enterContext(patch.object(capture, "LOG", self.log))

    @patch("capture.subprocess.run")
    def test_invalid_request_aborts_before_launch(self, run):
        for args in (("all", 1), ("selection", 0), ("document", None)):
            with self.assertRaises(RuntimeError):
                capture.read(*args)
        run.assert_not_called()

    @patch("capture.subprocess.run")
    def test_timeout_and_helper_failure_are_safe(self, run):
        for failure in (subprocess.TimeoutExpired("private", 2), OSError("private")):
            run.side_effect = failure
            with self.assertRaises(RuntimeError) as error:
                capture.read("selection", 123)
            self.assertNotIn("private", str(error.exception))
        self.assertEqual(run.call_args.kwargs["timeout"], 8.0)

    @patch("capture.subprocess.run")
    def test_timeout_with_partial_output_logs_only_known_milestones(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            "private", 8, output=b"selected text",
            stderr=b"focus 5\r\nancestors 2132\r\nunknown 123\ntext private\nverify 77 extra\n",
        )
        with self.assertRaisesRegex(RuntimeError, "Retry or copy"):
            capture.read("selection", 123)
        self.assertRegex(self.log.read_text(), r"^selection timeout elapsed_ms=\d+ focus=5 ancestors=2132\n$")

    @patch("capture.subprocess.run")
    def test_slow_read_log_is_bounded_and_optional(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, b"private", b"complete 1250\n")
        capture.read("document", 123)
        self.assertFalse(self.log.exists())
        self.log.write_bytes(b"x" * 32768)
        with patch("capture.perf_counter", side_effect=[0, 1.5, 2, 3.5]):
            self.assertEqual(capture.read("document", 123), "private")
            self.assertEqual(self.log.read_text(), "document ok elapsed_ms=1500 complete=1250\n")
            with patch.object(capture, "LOG", self.log.parent):
                self.assertEqual(capture.read("document", 123), "private")

    @patch("capture.subprocess.run")
    def test_no_partial_or_malformed_output(self, run):
        for code, data in ((1, b"partial"), (0, b" \r\n "), (0, b"\xff")):
            run.return_value = subprocess.CompletedProcess([], code, data)
            with self.assertRaises(RuntimeError):
                capture.read("document", 123)


@unittest.skipUnless(os.environ.get("TEST_CAPTURE_DESKTOP") == "1", "needs desktop focus")
class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = cls.enterClassContext(tempfile.TemporaryDirectory())
        cls.enterClassContext(patch.object(capture, "LOG", Path(folder) / "capture.log"))
        compile_cs(
            Path(capture.__file__).with_name("Fixture.cs"),
            capture.HELPER.with_name("CaptureFixture.exe"),
            "System.Windows.Forms", "System.Drawing",
        )
        cls.process = cls.enterClassContext(subprocess.Popen(
            [capture.HELPER.with_name("CaptureFixture.exe")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW,
        ))
        cls.addClassCleanup(cls.process.terminate)

    def fixture(self, scenario):
        self.process.stdin.write(scenario.encode() + b"\n")
        self.process.stdin.flush()
        hwnd = self.process.stdout.readline()
        self.assertTrue(hwnd, "The fixture needs desktop focus to run these tests.")
        return int(hwnd)

    def test_selection_and_document_are_distinct(self):
        hwnd = self.fixture("selected")
        self.assertEqual(capture.read("selection", hwnd), "café")
        self.assertEqual(capture.read("document", hwnd).splitlines(), ["First café.", "Second."])
        self.assertEqual(capture.read("selection", hwnd), "café")

    def test_stale_focus_refused(self):
        with self.assertRaisesRegex(RuntimeError, "Focus changed"):
            capture.read("document", 2**62)

    def test_caret_does_not_expand_selection(self):
        hwnd = self.fixture("caret")
        with self.assertRaisesRegex(RuntimeError, "Highlight"):
            capture.read("selection", hwnd)

    def test_password_refused(self):
        hwnd = self.fixture("password")
        for mode in ("selection", "document"):
            with self.assertRaisesRegex(RuntimeError, "protected"):
                capture.read(mode, hwnd)

    def test_long_document_refused(self):
        hwnd = self.fixture("long")
        with self.assertRaisesRegex(RuntimeError, "Too much"):
            capture.read("document", hwnd)
