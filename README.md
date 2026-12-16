# Talk to Me

Highlight text in a Windows app and press **Ctrl+Alt+R** to hear it. Press it again to stop. To read from the beginning, click in the document and press **Ctrl+Alt+D**. How much text you’ll hear depends on what the app shares with Windows.

Talk to Me runs on your PC and works offline after setup. Pick from 12 English voices and six speeds, from 0.75× to 2×. Adjust the volume or mute the reader while it speaks. The app remembers your choices.

**[Listen to all 12 voices](https://www.talktometts.com/#voices)** at 1×, 1.5× or 2× in your browser.

## First setup

You’ll need **Windows x64** and an internet connection for setup. You can run the app without writing code or using an AI agent.

1. [Download the ZIP](https://github.com/j8sf3bk1d/Talk-to-Me/archive/refs/heads/main.zip) and choose **Extract All**.
2. [Install uv](https://docs.astral.sh/uv/getting-started/installation/#winget) if you don’t already have it.
3. Open the extracted folder and double-click **Setup.cmd**. Wait for it to finish.

Setup installs three Python packages (about 47 MB) and downloads both [voice packs](THIRD_PARTY.md) (about 414 MB). It uses Python 3.12 with Tk and the Windows .NET Framework compiler. [uv downloads Python](https://docs.astral.sh/uv/guides/install-python/#automatic-python-downloads) if needed.

For a smaller download, open PowerShell in the extracted folder and run `.\Setup.cmd --kitten-only` in step 3. A fresh install gives you six voices (64 MB) with Rosie as the default. Run standard setup later to add Kokoro. If you already have both packs, this option leaves them in place.

## Start listening

Double-click **Talk to Me.cmd**. When you see **Ready**, click **Preview**. A fresh standard install starts with Heart (US) at 2×. The reader warms up your selected voice before it shows **Ready**. This can take a few seconds. Stop playback to try a different voice or speed. The reader evens out the volume across voices. You can still adjust it while you listen.

Above 1.25×, Talk to Me generates speech at 1.25× and speeds up the audio while preserving pitch. This helps keep the start of each phrase clear. Setup includes everything needed for faster playback.

Minimize the reader and go back to your document.

| Shortcut | What it does |
|---|---|
| **Ctrl+Alt+R** | Read the highlighted text |
| **Ctrl+Alt+D** | Read from the start of the text area you clicked in |
| **Ctrl+Alt+P** | Pause or resume |

While Talk to Me is getting text, speaking or paused, either read shortcut stops the current read. Highlight the next passage and press **Ctrl+Alt+R** to start again.

If an app won’t share its text with Windows, copy the passage yourself and click **Read clipboard**. Talk to Me never uploads your text or saves a reading history.

[Help with shortcuts, PDFs and timeouts](user-docs/user-manual.md) · [Try a three-line sample](CUSTOMIZE.md#first-five-minutes)

<img src="assets/reader.png" alt="Talk to Me ready to read with Heart (US) at 2×, volume at 100% and a Mute button" width="321">

## Update Talk to Me

Close the reader first. If you downloaded the ZIP, extract the new version into a separate folder and run **Setup.cmd** there. To keep your settings, look for `.cache/preferences.json` in the old folder. If it exists, copy it into the new `.cache` folder before launching. Keep your old copy until you’ve checked Preview and saved any changes you made yourself.

If you cloned the repo, review your local changes before pulling updates. Run **Setup.cmd** again to rebuild the capture helper and check the installed voice packs. Reopen **Talk to Me.cmd**.

## I wanted Mac’s Speak Selection on Windows

I use Speak Selection on my Mac all the time. I highlight a paragraph, hit a shortcut and listen at 2×. I wanted a Windows app that could do that locally and start talking within a few seconds.

I built the first version with a coding agent on a whim. I figured the hard part would be finding one voice I could listen to for hours. I ended up liking four. Heart won.

## Compare recordings

To hear the same passage in each voice, open PowerShell in the project folder and run

```powershell
.venv\Scripts\python.exe -m speech.gallery
```

The gallery reuses existing recordings. If you made samples before the speed update, run `.venv\Scripts\python.exe -m speech.gallery --refresh` once to replace them. Your stars and notes stay in your browser.

Open `out/Voice comparison.html` to switch voices, star favorites and take notes. The page includes a sentence at 1× and 2× and a longer passage at 2×. Export your notes before switching browsers or moving between the local file and the local server.

If your browser won’t play the local file, run `.venv\Scripts\python.exe -m speech.gallery --serve` and open [the local listening page](http://127.0.0.1:8765/). Press Ctrl+C in PowerShell when you’re done.

## Start with an agent

Want help getting started? Open the project folder in your coding agent and paste this.

> Read AGENTS.md and help me run Talk to Me on Windows. Check what I need, explain the downloads, then run setup. Walk me through Preview and the three-line test. Use the sample text and leave my code and system settings alone.

[More prompts and tests](CUSTOMIZE.md#optional-agent-prompts) · [How text capture works](capture/README.md)

## License

The [MIT License](https://github.com/j8sf3bk1d/Talk-to-Me/blob/main/LICENSE) covers the original code and docs. The speech runtime, voice models and pronunciation data have [separate terms](THIRD_PARTY.md).
