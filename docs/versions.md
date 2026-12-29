# Versions and updates

[Deutsch](de/versionen.md)

## What the numbers mean

`1.4.2` means: major version **1**, feature level **4**, fix **2**.

| Change | Example | What you have to do |
|---|---|---|
| Last number | 1.0.0 → 1.0.1 | Nothing, only bugs fixed |
| Middle number | 1.0.1 → 1.1.0 | Nothing, there is something new |
| First number | 1.9.0 → 2.0.0 | Read "Before you update" in the changelog |

See the [changelog](../CHANGELOG.md) for what is new.

## Getting a new version

**From version 1.1.0:** The dashboard tells you when there is a new version. Click **See what is new**, then **Update now**. After about a minute the page reloads by itself, and you sign in again. This works on the PC the dashboard runs on.

**From version 1.0.0, or if you prefer to do it by hand:**

1. Look under **Releases** and download the ZIP file. Leave it in **Downloads**.
2. Open the ZIP file and double-click `Install.cmd`, just like the first time. It recognises your installation and only replaces the program.
3. In the browser, press `Ctrl + F5`.

Either way the file is checked first and everything that is replaced is backed up. Your settings, login, devices, reports, chats and team stay as they are. If the new version does not start, the old one comes back by itself.

**Is the file really from us?** From version 1.2.0 every release is signed. The dashboard only accepts an update with our signature, no matter where the file came from. The key is not stored on GitHub, so nobody who gets into the project there can push a changed version to you. A completely new installation cannot check this, so always download from this project's release page.

**Instructions of the agents:** Agents that still have the instructions they came with get the new ones, with a backup. If you or your team changed them, they stay as they are, and the dashboard names those agents.

**Looking for new versions:** Once a day the dashboard asks GitHub for the newest version number. Nothing about you is sent, GitHub only sees your internet address, as with any web page. Nothing is downloaded or changed without your click. You can switch it off under **Settings**, **Look for new versions daily**.

**Back to the old version:** run `"Update dashboard.cmd" --undo` in a command prompt.

**Do you decide in Telegram?** Restart Hermes too after an update.

## For developers: publishing a version

1. While working, add every change to the changelog under "Unreleased" right away.
2. Pick the number: bug fixed → last number. New feature → middle number. Something existing works differently or data has to be migrated → first number.
3. Set `VERSION` in `dashboard.py` and rename "Unreleased" to `## [number] - YYYY-MM-DD`.
4. Run all tests.
5. Check for personal data: names, addresses, logs, keys. Put your own patterns into `tests/privat.txt`, one per line, and `test_paket_a.py` searches for them.
6. Run `python3 tools/release.py`. It builds the ZIP file in `release/`.
7. Sign it: `python3 tools/sign.py`. Only the owner of the key can do that. The signature goes into the comment of the ZIP file, the file stays a single one. Without it no dashboard accepts the update.
8. On GitHub, create the tag `vNUMBER` and the release, using the text from the changelog. Attach the ZIP file.

**Rules**
- A published release is never changed. If something is wrong, the last number goes up.
- The signing key never goes to GitHub or into a chat. A second public key can be added in `signature.py` to replace the first one step by step.
- A new version must be able to read the files of the previous one.
- Security fixes get their own release immediately.
- English comes first. Update the German page in `docs/de` in the same commit.
