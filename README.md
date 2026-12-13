# Talk to Me

Highlight a paragraph. Press **Ctrl+Alt+R**. Keep listening while you work.

Talk to Me reads selected text and open documents aloud on Windows. Choose from 12 English voices and six speeds from 0.75× to 2×. Speech runs on your CPU and works offline after setup. The reader never uploads your text.

**No coding or AI agent required.** [Set it up yourself](#first-setup) or [ask an agent for help](#start-with-an-agent). The download contains the source and two Windows launch scripts.

## First setup

1. On **Windows x64**, install [uv](https://docs.astral.sh/uv/getting-started/installation/#winget) so Windows can find the `uv` command. Setup uses 64-bit Python 3.12 with Tk and the Windows .NET Framework compiler. By default, [uv can download Python](https://docs.astral.sh/uv/guides/install-python/#automatic-python-downloads) if needed.
2. Choose **Code → Download ZIP** on GitHub and **Extract All** into a folder you can write to, or clone the repository. Keep the folder together.
3. Double-click **[Setup.cmd](Setup.cmd)** in the extracted folder. Let setup finish before opening the reader. If setup fails, run the following in PowerShell from the same folder to see the error.

```powershell
.\Setup.cmd
```

Setup uses the internet to install two pinned packages into `.venv` and download the [voice packs](THIRD_PARTY.md). Both packs together are about 414 MB and provide 12 voices. For a smaller first install, run `.\Setup.cmd --kitten-only` instead. That downloads six KittenTTS voices (64 MB) and starts with Rosie at 2× when Kokoro is absent.

## Start listening

Double-click **[Talk to Me.cmd](Talk%20to%20Me.cmd)** each time you want to listen. Wait for **Ready** and click **Preview** to hear the train sentence. The default is **Heart (US) at 2×**. Choose a slower speed or a different voice and the reader remembers it. The first Kokoro request loads the model and can take a few seconds.

Minimize the reader, select a sentence in another app and press **Ctrl+Alt+R**. Press it again to stop.

| Shortcut | While idle | While reading |
|---|---|---|
| Ctrl+Alt+R | Read the selection | Stop |
| Ctrl+Alt+D | Read the focused document from the start | Stop |
| Ctrl+Alt+P | — | Pause or resume |

Click in the body first. A search field can be its own document. Results depend on what each app exposes through Windows UI Automation. Browser pages may include navigation, and a PDF may expose only part of its text. An empty selection never starts a whole document. If capture fails, deliberately copy a safe passage and click **Read clipboard**. The reader does not copy automatically or save a reading history.

See the [manual](user-docs/user-manual.md) for shortcut conflicts and recovery. Use the [three-line reading check](CUSTOMIZE.md#first-five-minutes) before relying on a new app.

## Compare recordings

After setup, run `.venv\Scripts\python.exe -m speech.gallery` and open `out/Voice comparison.html`. The generator creates missing samples from fixed text. With both packs installed you can compare 12 voices on a passage at 2× and a sentence at 1× and 2×. Star favorites and export notes before switching browsers.

For an in-app browser, use `.venv\Scripts\python.exe -m speech.gallery --serve` and open [the local listening page](http://127.0.0.1:8765/). Stop it with Ctrl+C. The reader itself needs no server.

## Start with an agent

If you want help, open the extracted project in a coding agent on your Windows computer and paste this prompt.

> Help me run Talk to Me as it is. Read AGENTS.md and README.md, check the prerequisites, explain the downloads and use the documented setup. Walk me through Preview and the three-line selection test. Use only the example text. Leave the source and my system settings unchanged.

[Troubleshooting and customization prompts](CUSTOMIZE.md#optional-agent-prompts) · [Capture behavior](capture/README.md) · [Third-party sources](THIRD_PARTY.md)

## License

The original Talk to Me code and documentation are available under the [MIT License](https://github.com/j8sf3bk1d/Talk-to-Me/blob/main/LICENSE). The runtime, models and pronunciation data downloaded during setup have [separate terms](THIRD_PARTY.md).
