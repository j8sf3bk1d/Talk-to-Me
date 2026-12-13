# Listening on Windows

1. Open **Talk to Me.cmd** from the project folder after [setup](../README.md). Wait for **Ready**.
2. Click **Preview** to hear **Heart (US)** at **2×** on first use. Stop before switching voice or rate. Later launches remember your choices. With only KittenTTS installed, the default is Rosie. Rates are relative to each voice, so compare 1.5× and 1.75× as well.
3. Minimize the reader. Highlight a passage and press **Ctrl+Alt+R**. To start at the beginning of the focused text area instead, use **Ctrl+Alt+D**. You can leave a selection in place.
4. Press **Ctrl+Alt+P** to pause or resume. Press either reading shortcut again to stop, including during startup. The window also offers Pause and Stop. Closing it ends playback and releases the shortcuts.

If you see **Unavailable**, another app has registered that shortcut. Close any duplicate reader. Global shortcuts can replace app-specific actions such as Outlook's meeting reply while the reader is open.

## Getting the right text

- Click in the body first. A focused address bar or search box can be its own document. Pages may include navigation, and a PDF may expose only some pages or no text at all.
- An empty selection never expands into a document. If the source does not cooperate, copy just the desired text and use **Read clipboard**. It reads the current clipboard, which might be older than expected if the copy failed.
- Capture rejects password-marked controls and text above 100,000 UTF-16 units. Accessibility metadata can be incomplete. Keep sensitive content out of shared listening environments.
- For a long selection the reader first asks Windows for the whole passage, allowing up to eight seconds. It then generates speech one phrase at a time and queues up to two more while you listen. It skips image placeholders. Captions or descriptions supplied as text can be spoken. It does not read pixels.
- English is the first supported language. Scans need an accessible text layer. Abbreviations, code, symbols and line wrapping may sound uneven.

## Local state and recovery

**Switching selections** — If the reader is still starting, paused or speaking, Ctrl+Alt+R stops it. Press again to read the new highlight. Once playback has finished, one press starts the next selection.

**Text capture timed out** — Even a short highlight can be slow on a complex browser page. Keep the tab and highlight steady and retry once. If it happens again, copy the passage yourself and click **Read clipboard**. Slow captures and timeouts leave [timing details](../capture/README.md#slow-selections) in `.cache/capture.log` when writable. The file contains no reading text, URLs or window titles. You can delete it at any time.

Only the selected voice and rate are saved to `.cache/preferences.json`. The app saves no reading history or audio. For output problems, check the default playback device and restart. For missing files, rerun setup. If setup reports an incomplete pack, close the reader, move the named pack folder out of `.cache/voices` and rerun setup. Keep the old folder until Preview works. See the [pack sources](../THIRD_PARTY.md).
