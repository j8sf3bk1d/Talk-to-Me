# Foreground text capture

Setup builds `build/Capture.exe` with the .NET Framework compiler and Windows
UI Automation. After editing `Capture.cs`, run `.venv\Scripts\python.exe -m capture.build`
from the project folder.

Save the active window handle when the user presses the shortcut. Call
`capture.read("selection", hwnd)` or `capture.read("document", hwnd)` on
a worker thread. The result is stripped Unicode text. A `RuntimeError`
contains a user-facing recovery message and excludes the source text.

Each invocation runs a separate [MTA UI Automation client](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading).
Only the mode and window handle travel on the command line. On success the
helper sends UTF-8 through a pipe. It never injects input, changes focus,
uses the clipboard, saves text or opens a network connection.

## Scope and limitations

- The helper walks from the focused element up to the saved foreground
  window, taking the closest Edit or Document control. It never searches
  sibling panes, other tabs or the entire window for text.
- Selection requires a single readable range. A caret never expands to the
  document. Document mode requests the control's entire text range even if
  only a few words are highlighted. Focus the body of a page first. A search
  box or address field is itself an editor.
- The helper stops if it detects a focus change or a password field.
  It can miss a switch within the same window before its first focus check.
  The size limit is 100,000 UTF-16 code units. The timeout is eight seconds.
- Each app decides which text Windows gets, in what order and which fields
  it marks as passwords. If the reader misses text or reads extra menus,
  copy the passage yourself and click **Read clipboard**.

## Slow selections

On a complex page, resolving focus and walking the accessibility tree can
take seconds even for one word. The helper [batches properties](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/caching-in-ui-automation-clients)
within each request. Its timeout covers capture alone. Speech comes afterwards.

The wrapper logs timeouts and reads that take at least one second in
`.cache/capture.log`. It starts over before a new entry would exceed 32 KiB. If the file isn’t writable,
the reader skips logging.
The mode, helper outcome and elapsed time in milliseconds come first.
The remaining fields are the times each step **started** since helper startup.
For example, `focus=6 ancestors=912 pattern=3130` means about 2.2 seconds
passed while checking the focus path. A timeout ending in `ancestors`
means the helper never reported starting the next step. A lone `launch`
means no stage was received. Only known stage names and numeric timings
are accepted. No raw diagnostic stream, handles, titles or text are saved.

## Checks

Run `.venv\Scripts\python.exe -m unittest discover -s tests -p test_capture.py -v` for the
wrapper checks. To also exercise UI Automation after a build, use PowerShell.

```powershell
$env:TEST_CAPTURE_DESKTOP = '1'
try { .venv\Scripts\python.exe -m unittest discover -s tests -p test_capture.py -v }
finally { Remove-Item Env:TEST_CAPTURE_DESKTOP }
```

If Windows keeps the test window in the background, focus the **Talk to Me
capture test** title bar within 30 seconds. Leave it focused until it closes.
The opt-in tests only target a temporary WinForms editor with synthetic data
and an invalid window handle. They cover selection, a whole document,
unchanged selection, a caret, a password field, excessive length and stale
focus. Try the [three-line check](../CUSTOMIZE.md#first-five-minutes) in
each browser or PDF reader separately.
