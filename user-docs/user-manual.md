# Listening on Windows

After [setup](../README.md#first-setup), open **Talk to Me.cmd**. Wait for **Ready** and click **Preview**. Stop playback to change the voice or speed.

Talk to Me adjusts each phrase to keep voices at a similar loudness and limits sharp peaks. If you’re updating from an older version, try **Preview** at a lower volume first.

Use **Volume** while listening or paused. It changes only Talk to Me. Click **Mute** or drag to 0% to silence the reader. Playback continues, so use **Pause** to keep your place. **Unmute** brings back the last level above zero.

## Read a passage

At 1.5×, 1.75× and 2×, the reader speeds up audio generated at 1.25×. It can take a little longer to start while it prepares the next phrase. If you hear gaps on a busy PC, try a lower speed. If you’ve just updated, run **Setup.cmd** once to install PyAV.

Highlight the words you want to hear and press **Ctrl+Alt+R**. If you haven’t selected anything, the reader asks you to highlight a passage.

- **Pause or resume** with **Ctrl+Alt+P**.
- **Stop** with either read shortcut or the Stop button. This works even while the reader is getting the text.
- **Switch passages** by stopping first, then highlighting the new passage and pressing **Ctrl+Alt+R**. If the last passage has finished, just highlight and press once.

## Read a document

Click in the body of the document and press **Ctrl+Alt+D**. The reader starts at the beginning, even if you’ve selected a few words. If you click in a search box or the address bar, you’ll get the text in that box.

Windows gets the text from the app you’re using. Web pages sometimes include menus. Some PDF viewers share just the current page. Scans need a text layer. Talk to Me skips images and reads any captions included in the text.

For long passages, Talk to Me gets the whole selection first. It then speaks one phrase at a time and prepares up to two more as you listen. For selections and documents, Windows capture accepts up to 100,000 UTF-16 units, roughly 100,000 characters of English prose. **Read clipboard** accepts up to 100,000 characters.

## If something goes wrong

| What you see or hear | What to try |
|---|---|
| **Unavailable** next to a shortcut | Close any second copy of Talk to Me. Another app might be using the same keys. |
| A shortcut in another app stops working | Close Talk to Me to release its shortcuts. For example, Outlook also uses Ctrl+Alt+R. |
| **Text capture timed out** | Windows took more than eight seconds to return the text. Keep the same tab and selection, then try once more. Even a short selection can take time on a busy page. |
| Missing words, extra menus or another timeout | Copy just the passage you want and click **Read clipboard**. Check that the copy worked first or you’ll hear the previous clipboard contents. |
| **Too much text** | Select a smaller section. Wait for it to finish or stop playback before starting the next section. |
| **Can’t set playback volume** | Set the reader to 100% or switch audio outputs. Check the device volume before trying Preview again. |
| No sound | Check the reader’s volume and click **Unmute** if it’s muted. Check the default Windows playback device. Restart Talk to Me and try **Preview**. |
| Setup fails or the reader won’t open | Open PowerShell in the project folder and run `.\Setup.cmd` to see the error. Check that Windows can find `uv` and that Python 3.12 includes Tk. |
| Setup reports an incomplete voice pack | Close the reader. Move the named folder out of `.cache/voices` and run setup again. Keep the old copy until Preview works. See [voice pack sources](../THIRD_PARTY.md). |

## What stays on your PC

The reader saves your voice, speed, volume and mute settings in `.cache/preferences.json`. Slow reads and timeouts go in [a small timing log](../capture/README.md#slow-selections) at `.cache/capture.log`. You can delete the log. It contains no selected text, URLs or window titles.

The read shortcuts skip fields that apps mark as passwords. Some apps leave that flag off. **Read clipboard** reads whatever text you copied, including passwords. Check what you’ve selected before playing sensitive text aloud.

## Update or remove Talk to Me

Follow [Update Talk to Me](../README.md#update-talk-to-me) to install a newer version and keep your settings.

Close the reader to release its shortcuts. Export any [listening notes](../README.md#compare-recordings) you want to keep. If you used the ZIP, save your own edits and delete the extracted folder. The voice packs and settings are inside it. Browser notes, uv, its cache and any separate Python installation can remain on your PC.
