# Make the reader yours

First try the controls. Voice and speed changes survive a restart. The [listening page](README.md#compare-recordings) lets you compare voices on the same words. Its notes and shortlist stay separate from reader settings.

## First five minutes

1. Follow [setup](README.md#first-setup). Close duplicate instances. In **Preview**, confirm you hear the train sentence. Try a slower speed if needed.
2. Paste these three lines into a new, unsaved document in the target app. Use only test text.

   ```text
   First stop, Oak Street.
   The blue train arrives at seven thirty.
   Last stop, Harbor Road.
   ```

3. Select only the middle line and press **Ctrl+Alt+R**. Expect just those words. Let playback finish. Leave the selection and press **Ctrl+Alt+D**. Expect all three lines in order. Try pause, resume and stop on a longer sample.
4. Clear the selection and repeat the selection command. Expect an informative failure with no speech. If the provider exposes the wrong text, record the app version and failing step. Use **Read clipboard** after deliberately copying a safe passage.
5. If reporting a problem, name the app, shortcut, voice, speed and what happened on this example. Keep machine details, source text, file paths and screenshots private.

## Optional agent prompts

For [setup only](README.md#start-with-an-agent), start with the README prompt. To go further, open this folder in your preferred coding agent and choose one task. Use the sample above even if the problem appeared in a private document.

**Diagnose a slow selection**

> Read AGENTS.md and capture/README.md. Ctrl+Alt+R sometimes times out in my browser. Help me reproduce it with the three-line sample on a local test page. Explain how to tell a capture delay from a speech delay. Keep my tabs, clipboard and files private. Report what you could verify before suggesting any code changes.

**Choose a voice**

> Help me run the local comparison page. I want to compare the same paragraph at 2× across voices, then try my favorite at a slower speed in Preview. Show me how to save my choice in the app without editing code or reading my notes.

**Change a shortcut**

> Read AGENTS.md and CUSTOMIZE.md. Ctrl+Alt+R conflicts with another app. Help me pick an unused shortcut and update my local copy. Keep the displayed shortcut and documentation in sync. Verify the new binding, the conflict warning and stop behavior. Preserve other changes and show me how to undo yours.

## Where to change things

| Goal | First files to inspect | Check |
|---|---|---|
| Change controls or defaults | `reader/__main__.py`, `reader/windows.py` | Saved choices win, labels match bindings, conflicts are visible |
| Fix an app-specific selection | [Capture contract](capture/README.md), `capture/Capture.cs` | No unrelated text, password content or clipboard writes |
| Improve pacing or pauses | `reader/text.py`, `reader/session.py` | Preserve words, first sound and immediate stop |
| Compare voice models | `speech/__init__.py`, `speech/kokoro.py`, [third-party sources](THIRD_PARTY.md) | Check speech quality at both speeds, model provenance and local execution |

## Check your change

Run these from PowerShell in the project folder after setup.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -p test_reader.py -v
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The second command includes local model synthesis. Live desktop tests skip by default. For the reader integration test, close Talk to Me and set `$env:TEST_READER_DESKTOP = '1'` in a fresh PowerShell window before running the suite. It registers shortcuts temporarily and submits silent audio to the default output. Close that PowerShell window afterwards. Follow [capture checks](capture/README.md#checks) for the desktop editor fixture. After C# edits, rebuild with `.venv\Scripts\python.exe -m capture.build`.
