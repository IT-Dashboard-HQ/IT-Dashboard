# Settings

[Deutsch](de/einstellungen.md)

You don't have to edit a file for any of this.

## The menu (top right)

Display, office life and sound apply to the browser you are using. Everything under "Dashboard" applies to the whole program, and some of it only shows up on this computer.

### Display

| Setting | Effect |
|---|---|
| Pixels | How coarse the picture is drawn. Coarser is faster. Starts very fine and gets coarser once by itself on slow computers |
| Panels | Size of the text panels |
| Transparent panels | The office shows through |
| Glow and reflections | Prettier but more demanding. **If it stutters, switch this off first** |
| Cinema mode | Only the office, leave with `Esc` |
| Reset camera | Back to the starting view |

### Office life

| Setting | Effect |
|---|---|
| Moving office | Switched off, the picture almost stands still and needs hardly any computing power |
| Break-room jokes | Made-up lines in the break room |
| Cat and decoration | The pet and the ornaments |

### Sound and notifications

| Setting | Effect |
|---|---|
| Sound for questions | Rings when someone needs your OK |
| Office sounds | With its own slider, muted at first |
| Windows notification | Also when the window is hidden |

### Approvals and login

| Setting | Effect |
|---|---|
| Allowed without asking | Shows what may run without a question, and lets you withdraw it. Here you can also switch on "For one hour, don't ask again", which is off at first |
| Password and login | Opens its own page, see below |
| Stop approvals in Telegram | Emergency stop. Can be switched on again only on the computer |
| Sign out | Ends the session in this browser |

### Dashboard

| Setting | Effect |
|---|---|
| Report a problem | Collects what helps us find a bug. You tick each item yourself |
| Version, Look for new versions daily | See [Versions and updates](versions.md) |
| Start with Windows | Starts the dashboard when you sign in to Windows |
| Deutsch | Switches the language. The dashboard restarts and you sign in again. Restart Hermes too if you use Telegram approvals |
| Quit dashboard | Turns it off completely |

## Password and login

| Setting | Effect |
|---|---|
| Change password | Signs out all other devices |
| Code at login | Switch the second factor on or off. Needs password and a valid code |
| New phone or other app | Scan a new picture. The old app stays valid until the new one is confirmed |
| Renew recovery codes | Ten new ones, the old ones stop working |
| Approvals in Telegram | Set up or create a new code |
| Risky commands in Telegram | Off at first |
| Connect phone | Picture, instructions and fingerprint |
| Create new certificate | About every two years, or when your computer gets a new address |
| Sign out all other devices | Immediately |

## Elsewhere

| What | Where |
|---|---|
| Devices | Devices |
| Company name | Company, "Rename company" |
| Names of employees | IT department, click someone, "Rename". Leave empty for the original name |
| Radio stations | My office, Radio, "Add station" |
| Your own daily cost limit | AI and costs, "Your own daily limit, if you like". Only a note, nothing is stopped |
| Sound of the bell | Settings, "The bell rings" |
| Camera during celebrations | Settings, "Camera moves to the celebration at the bell". Off at first |
| Credit at Nous | Settings, "Show credit at Nous". Off means: nobody asks for it, and the last amount is deleted |
| Your looks | My office, mirror |
| AI model per agent | in Hermes |

## Advanced

You can change these values in `settings.json`. Restart the dashboard afterwards, and Hermes too for the Telegram value or the port.

| Value | Meaning | Default |
|---|---|---|
| `port` | Port of the dashboard | 8790 |
| `backup` | Folder with your backups, one subfolder `YYYY-MM-DD` per backup. The Devices page then shows the latest | empty |
| `telegram_thema` | Number of the Telegram topic for decisions. `0` means the main chat with the bot | 0 |

The dashboard writes all other values itself.

## What is kept for how long?

| What | How long |
|---|---|
| Readings | 24 hours |
| Device reachability | 7 days |
| Costs | 90 days |
| Office photos for the report | at most 60 |
| Weekly reports | 12 months |

## Outgoing connections

| Destination | When |
|---|---|
| Your AI provider | through Hermes, when the team works |
| 1.1.1.1 | every minute, to check that the internet is there |
| GitHub | once a day, to see whether there is a new version. You can switch that off |
| Nous | every half hour for your credit, through Hermes and with its login. Only if you use Nous, and you can switch it off |
| laut.fm, YouTube | only when you start the radio |
| Telegram | only if you have set it up |

The dashboard sends no usage data to the developers.
