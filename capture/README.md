# Foreground text capture

Run `python -m capture.build` from the repo root on x64 Windows. This compiles
`Capture.cs` into `build/Capture.exe` using the .NET Framework compiler and
UI Automation assemblies that ship with Windows. Rebuild after helper changes.

Save the foreground window handle at shortcut time. Call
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
- Capture rejects password-marked controls in the focus path, changed
  foreground windows, focus changes detected during the read, over 100,000
  UTF-16 code units, and providers that exceed the eight-second timeout.
  The window handle cannot detect a switch within the same window before the
  helper first observes focus.
- The app supplying the text controls password flags, reading order and
  availability. A browser may include page navigation in its document range.
  For unsupported apps, scans, elevated processes or ambiguous reading order,
  explicitly copy a safe passage and choose **Read clipboard**.

## Slow selections

On a complex page, resolving focus and walking the accessibility tree can
take seconds even for one word. The helper [batches properties](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/caching-in-ui-automation-clients)
within each request. Its timeout covers capture alone. Speech comes afterwards.

For requests lasting at least a second and for timeouts, the wrapper writes
one line to `.cache/capture.log` when possible. It starts over at 32 KiB.
The mode, helper outcome and elapsed time in milliseconds come first.
The remaining fields are the times each step **started** since helper startup.
For example, `focus=6 ancestors=912 pattern=3130` means about 2.2 seconds
passed while checking the focus path. A timeout ending in `ancestors`
means the helper never reported starting the next step. A lone `launch`
means no stage was received. Only known stage names and numeric timings
are accepted. No raw diagnostic stream, handles, titles or text are saved.

## Checks

Run `python -m unittest discover -s tests -p test_capture.py -v` for the
wrapper checks. To also exercise UI Automation after a build, use PowerShell.

```powershell
$env:TEST_CAPTURE_DESKTOP = '1'
try { python -m unittest discover -s tests -p test_capture.py -v }
finally { Remove-Item Env:TEST_CAPTURE_DESKTOP }
```

If Windows keeps the test window in the background, focus the **Talk to Me
capture test** title bar within 30 seconds. Leave it focused until it closes.
The opt-in tests only target a temporary WinForms editor with synthetic data
and an invalid window handle. They cover selection, a whole document,
unchanged selection, a caret, a password field, excessive length and stale
focus. Try the [three-line check](../CUSTOMIZE.md#first-five-minutes) in
each browser or PDF reader separately.
