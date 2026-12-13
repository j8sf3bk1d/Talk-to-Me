# Working on Talk to Me

Start with README.md and CUSTOMIZE.md. The reader works as shipped. Choose the smallest path that matches the request.

1. **Listen.** Check Windows x64, uv, Python with Tk and the .NET Framework compiler. Explain setup downloads. Use Setup.cmd and Talk to Me.cmd. Walk through Preview and the three-line check. Stop there for a setup request. Voice and speed are built-in settings.
2. **Diagnose.** Separate setup, capture, synthesis and playback. Check the relevant guide and reproduce with synthetic text. A remote or headless session cannot verify desktop focus or speaker output. Say which checks remain.
3. **Adapt.** For a requested change, use the file map in CUSTOMIZE.md. Check the current behavior, preserve local edits and explain verification and rollback.

- Keep document text local. Use explicit actions, never silently widen a selection to a document, and preserve the password, focus, size and timeout checks in capture/.
- Use synthetic input for tests. Do not inspect a person's desktop, clipboard, documents, listening notes or voice preferences to diagnose a problem without their direction.
- Keep the default install reproducible. Review model URLs, digests, pinned dependencies and uv.lock together before changing them. Keep caches, generated WAVs, the comparison page and build products out of Git.
- Prefer one small change with a focused check. Run the relevant tests in CUSTOMIZE.md and update the matching instructions. Keep host details and absolute paths out of public reports. Describe only the compatibility you verified.
- Leave system settings, startup, remote publication and background services alone unless the user requests them.
