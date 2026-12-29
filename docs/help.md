# Help

[Deutsch](de/hilfe.md)

## First aid for almost everything

1. Press `Ctrl + F5` in the browser.
2. Check that Hermes is running. The top of the dashboard says "Hermes service running".
3. Quit the dashboard under **Settings** and start it again.

## Starting and signing in

| Problem | Solution |
|---|---|
| The page does not open | Double-click the shortcut "IT-Dashboard" on the desktop. Look at the last lines of `dashboard.log` |
| Port is in use | Enter another port in `settings.json`, for example 8791 |
| I have to sign in twice | You opened `127.0.0.1`. Use `http://localhost:8790` |
| Forgot the password | Run `New login.cmd` on the computer. Your team and data are kept |
| Lost the phone with the authenticator | "Sign in with recovery code" |
| "Too many failed attempts" | Wait, the time is shown |
| The code is never right | Set the phone's clock to automatic |

## Team

| Problem | Solution |
|---|---|
| Nobody works although something is open | The dashboard notices this after 15 minutes: click **Nothing is moving here** under "Your decisions" and send the prepared message. This happens mostly after a restart |
| The head of IT does not answer | Check your balance with the AI provider, then the Hermes service |
| A question has expired | The command did not run. Click "Ask again" in the bar at the top |
| A request is unclear | Click "Ask back". That is not an approval |
| "Not reviewed again yet" | The request was changed after its review. Click "Ask for a new review" and wait until it is in the change log |
| "Comparison not possible" | The dashboard has lost the earlier version, for example after restoring a backup. A new review solves this too |
| Too expensive | See who uses the most under "AI and costs". Choose a cheaper model in Hermes |

## Devices

| Problem | Solution |
|---|---|
| "Not answering" although it runs | Has the address changed? Is the port right? [Finding the address](devices.md#finding-the-address) |
| Red light all the time | Pause the device if it stays off for longer |

## Phone and Telegram

| Problem | Solution |
|---|---|
| The phone cannot reach the page | Same Wi-Fi? Guest networks and VPNs often separate devices. Windows firewall: allow private networks |
| Warning in the browser | The certificate is not installed yet, or your computer has a new address |
| Nothing arrives in Telegram | Set up? Emergency stop pressed? Check under "Password and login" |
| "This button is no longer valid" | The request has changed or is already decided. Use the new message |

## It stutters

Switch off "Glow and reflections" under **Settings**, then set "Pixels" coarser. Hardware acceleration must be on in the browser.

## Back up, move, remove

- **Back up:** copy the folders `it-dashboard` and `knowledge`. The copy contains credentials, so keep it safe.
- **Remove:** switch off "Start with Windows", quit the dashboard, delete the folder `it-dashboard`. Hermes stays.

## None of this helps?

Click **Settings**, **Report a problem**. Describe it, tick what may be included, and the form on GitHub opens already filled in. If the dashboard does not start: [report a bug](../../../issues/new/choose). Without passwords, codes or addresses, please.
