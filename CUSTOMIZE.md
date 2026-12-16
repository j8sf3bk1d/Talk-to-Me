# Try Talk to Me in your favorite app

Choose a voice and speed in Talk to Me. Click **Preview** to hear them. Stars on the [listening page](README.md#compare-recordings) help you keep track of favorites. They don’t change the voice in the app.

## First five minutes

1. [Set up Talk to Me](README.md#first-setup) and open **Talk to Me.cmd**.
2. In the app you want to try, paste these lines into a blank document.

   ```text
   First stop, Oak Street.
   The blue train arrives at seven thirty.
   Last stop, Harbor Road.
   ```

3. Highlight the middle line and press **Ctrl+Alt+R**. You should hear just the sentence about the blue train.
4. Let it finish. Keep the line highlighted and press **Ctrl+Alt+D**. You should hear all three lines in order.
5. Click once to clear the selection and press **Ctrl+Alt+R**. The reader should ask you to select text and stay silent.

If you report a problem, tell us which app and shortcut you used, what you heard and which step went wrong. Leave out private text, screenshots, file paths and machine details.

## Optional agent prompts

For [setup help](README.md#start-with-an-agent), use the prompt in the README. For other tasks, open the project folder in your coding agent and pick a prompt below.

**Diagnose a slow selection**

> Ctrl+Alt+R sometimes times out in my browser. Use the three-line sample on a local test page. Is the delay in getting the text or generating speech? Leave my tabs, clipboard and documents alone.

**Choose a voice**

> Open the voice comparison page. Show me how to compare voices at 2× and try my favorite at a slower speed in the app.

**Change a shortcut**

> Ctrl+Alt+R conflicts with another app. Help me pick a free shortcut. Update my local copy, the label and the docs. Check that I can start and stop reading with the new keys, then show me how to undo the change.

## Where to change things

| Goal | First files to inspect | Check |
|---|---|---|
| Change controls or defaults | `reader/__main__.py`, `reader/windows.py` | Saved choices win, labels match bindings, conflicts are visible |
| Change speech loudness | `speech/levels.py`, `tests/test_speech.py` | Check quiet and loud voices, peaks and first sound. [Refresh the comparison recordings](README.md#compare-recordings). |
| Adjust volume or mute | `reader/__main__.py`, `reader/audio.py`, `tests/test_windows.py` | Change volume during playback and pause. Restore the last level after muting. Leave system volume alone. |
| Fix an app-specific selection | [Capture contract](capture/README.md), `capture/Capture.cs` | No unrelated text, password content or clipboard writes |
| Improve pacing or pauses | `reader/text.py`, `reader/session.py`, `speech/tempo.py` | Compare the first word at 1.25× and 2×. Check pitch, gaps, startup and immediate stop. |
| Compare voice models | `speech/__init__.py`, `speech/kokoro.py`, [third-party sources](THIRD_PARTY.md) | Compare the same words at 1× and 2× and check model provenance and local execution |

## Check your change

Run these from PowerShell in the project folder after setup.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -p test_reader.py -v
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The first command checks the reader. The second also generates speech locally. Both skip live desktop tests by default.

- **Volume controls** — In a new PowerShell window, set `$env:TEST_VOLUME_DESKTOP = '1'` and run the second command. This tests the slider, mute and saved settings without registering shortcuts or playing audio. Close that window afterward to clear the flag.
- **Playback and shortcuts** — Close Talk to Me. Open a new PowerShell window, set `$env:TEST_READER_DESKTOP = '1'` and run the second command. The test registers shortcuts, generates speech and checks the playback volume while sending silence to your default audio device. Use the three-line test above to check the actual keys. Close that PowerShell window afterward.
- **Text capture** — Follow the [editor test instructions](capture/README.md#checks). After C# edits, rebuild with `.venv\Scripts\python.exe -m capture.build`.
