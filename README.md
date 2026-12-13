# Talk to Me

Highlight text in a Windows app and press **Ctrl+Alt+R** to hear it. Press it again to stop. To read the whole document from the beginning, press **Ctrl+Alt+D**.

Talk to Me runs on your PC and works offline after setup. Pick from 12 English voices and six speeds, from 0.75× to 2×. The app remembers your choices.

## First setup

You’ll need **Windows x64** and an internet connection for setup. You can run the app without writing code or using an AI agent.

1. [Download the ZIP](https://github.com/j8sf3bk1d/Talk-to-Me/archive/refs/heads/main.zip) and choose **Extract All**.
2. [Install uv](https://docs.astral.sh/uv/getting-started/installation/#winget) if you don’t already have it.
3. Open the extracted folder and double-click **Setup.cmd**. Wait for it to finish.

Setup installs two Python packages and downloads both [voice packs](THIRD_PARTY.md) (about 414 MB). It uses Python 3.12 with Tk and the Windows .NET Framework compiler. [uv downloads Python](https://docs.astral.sh/uv/guides/install-python/#automatic-python-downloads) if needed.

For a smaller download, open PowerShell in the extracted folder and run `.\Setup.cmd --kitten-only` in step 3. You’ll get six voices (64 MB) with Rosie as the default.

## Start listening

Double-click **Talk to Me.cmd**. When you see **Ready**, click **Preview**. You’ll hear Heart (US) at 2× on a standard install. The first preview takes a few seconds to load. Try 1.5× if it feels fast.

Minimize the reader and go back to your document.

| Shortcut | What it does |
|---|---|
| **Ctrl+Alt+R** | Read the highlighted text |
| **Ctrl+Alt+D** | Read from the start of the text area you clicked in |
| **Ctrl+Alt+P** | Pause or resume |

While the reader is starting, speaking or paused, either read shortcut stops it. Press again to start a new passage.

If an app won’t share its text with Windows, copy the passage yourself and click **Read clipboard**. Talk to Me never uploads your text or saves a reading history.

[Help with shortcuts, PDFs and timeouts](user-docs/user-manual.md) · [Try a three-line sample](CUSTOMIZE.md#first-five-minutes)

## Compare recordings

To hear the same passage in each voice, open PowerShell in the project folder and run

```powershell
.venv\Scripts\python.exe -m speech.gallery
```

Open `out/Voice comparison.html` to switch voices, star favorites and take notes. The page includes a sentence at 1× and 2× and a longer passage at 2×. Export your notes before switching browsers.

If your browser won’t play the local file, run `.venv\Scripts\python.exe -m speech.gallery --serve` and open [the local listening page](http://127.0.0.1:8765/). Press Ctrl+C in PowerShell when you’re done.

## Start with an agent

Want help getting started? Open the project folder in your coding agent and paste this.

> Read AGENTS.md and help me run Talk to Me on Windows. Check what I need, explain the downloads, then run setup. Walk me through Preview and the three-line test. Use the sample text and leave my code and system settings alone.

[More prompts and tests](CUSTOMIZE.md#optional-agent-prompts) · [How text capture works](capture/README.md)

## License

The [MIT License](https://github.com/j8sf3bk1d/Talk-to-Me/blob/main/LICENSE) covers the original code and docs. The speech runtime, voice models and pronunciation data have [separate terms](THIRD_PARTY.md).
