# Working on Talk to Me

Read README.md and CUSTOMIZE.md first. If the listener just wants to run the app, leave the code alone.

- **Setup** — Check Windows x64, uv and the .NET Framework compiler. Explain the downloads, including Python 3.12 if needed, and run Setup.cmd. Check that Tk works in the resulting environment. Open Talk to Me.cmd and guide the listener through Preview and the three-line test.
- **Troubleshooting** — Find out where the problem starts. Check setup, text capture, speech generation and playback in that order. Say which steps you tested. You need a Windows desktop to check focus and hotkeys.
- **Code changes** — Use the file map in CUSTOMIZE.md. Check the current behavior, preserve local edits and test your change. Update the instructions and explain how to undo the change.

## Keep the listener in control

- Use sample text for tests. Leave personal documents, the desktop, clipboard, reader settings and listening notes alone unless the listener asks you to use them.
- Keep speech local. Read only on request. Never turn an empty selection into a document read. Keep the focus, password, size and timeout checks in capture/.
- When changing dependencies, review the model URLs, checksums, package versions and uv.lock together. Keep caches, generated audio, the comparison page and build files out of Git.
- Leave machine details and local paths out of public reports. Ask before changing system settings, adding startup tasks or services, or publishing anything.

## Writing

Use everyday words. Lead with what the reader wants to do. Give the steps, say what happens and explain how to recover from common problems. Skip sales pitches and rhetorical contrasts. Keep limits specific and put them where they matter.
