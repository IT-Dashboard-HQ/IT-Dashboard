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

1. Look under **Releases** and download the ZIP file. Leave it in **Downloads**.
2. Open the ZIP file and double-click `Install.cmd`, just like the first time.
3. In the browser, press `Ctrl + F5`.

The program checks the file first and backs up everything it replaces. Your settings, login, reports and team stay as they are. If the new version does not start, the old one comes back by itself.

**Back to the old version:** run `"Update dashboard.cmd" --undo` in a command prompt.

**Do you decide in Telegram?** Restart Hermes too after an update.

## For developers: publishing a version

1. While working, add every change to the changelog under "Unreleased" right away.
2. Pick the number: bug fixed → last number. New feature → middle number. Something existing works differently or data has to be migrated → first number.
3. Set `VERSION` in `dashboard.py` and rename "Unreleased" to `## [number] - YYYY-MM-DD`.
4. Run all tests.
5. Check for personal data: names, addresses, logs, keys. Put your own patterns into `tests/privat.txt`, one per line, and `test_paket_a.py` searches for them.
6. Run `python3 tools/release.py`. It builds the ZIP file in `release/`.
7. On GitHub, create the tag `vNUMBER` and the release, using the text from the changelog. Attach the ZIP file.

**Rules**
- A published release is never changed. If something is wrong, the last number goes up.
- A new version must be able to read the files of the previous one.
- Security fixes get their own release immediately.
- English comes first. Update the German page in `docs/de` in the same commit.
