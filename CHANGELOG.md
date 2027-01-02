# Changelog

Deutsch: [CHANGELOG.de.md](CHANGELOG.de.md)

All changes since the first public version, newest first.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Numbers: [Semantic Versioning](https://semver.org/). What the numbers mean for you: [Versions and updates](docs/versions.md).

## [Unreleased]

## [1.3.1] - 2027-01-02

### Fixed
- If a request changes after the review, you now see it at once: what was there before is red and struck through, what is new is green and bold, both as large as the rest
- Bold text and code in jobs look right again, and so does the version number under "Settings"

## [1.3.0] - 2026-12-31

### Added
- Close, stop or push a project with one click under "Projects". The message goes straight to the head of IT, and for a few seconds you can take it back. It is never an approval, those still only happen in the folder
- You see whether somebody is really working on a project right now. What is finished and only needs your look is listed under "Waiting for you"
- "Credit at Nous" under "AI and costs", for everyone who uses Nous: how much is left and how long it lasts, measured by what Nous really charges. You get a note below 5 dollars or when it lasts less than 3 days. Hermes asks with the login it already has, at most 48 times a day. You can switch it off
- The bell can be muted under "Settings"

### Changed
- When the team celebrates at the bell, your view stays where it is. If you like to watch, switch the camera on under "Settings"
- "Nothing is moving here" now also speaks up for changes the head of IT approved, and one click gets the work going again
- Prepared jobs take only one line in the chat. A click shows the whole text
- The team celebrates less often: several finished projects are one celebration, and after that the bell is quiet for three hours

### Fixed
- "Closed" in the change log now counts as finished
- Snow-covered trees no longer have a green ring at the top

## [1.2.0] - 2026-12-30

### Security
- Updates are signed. From this version on the dashboard only accepts an update that carries our signature, also a file you downloaded yourself. The key is not on GitHub
- If a request changes after Security and Compliance have reviewed it, you see word for word what is different, and it cannot be approved until it has been reviewed again. It does not reach Telegram until then. Thanks to the first user on Discord for the idea
- In Telegram a request needs a complete short version (In plain words, Risk, Way back, Your part), otherwise it can only be approved in the dashboard. The same goes for a command without `# What:` and `# Why:`

### Added
- "Nothing is moving here": a note if work you approved stands still, for example after a restart of Hermes, or if an agent is parked. One click prepares the message to the head of IT
- "Today compared" under "AI and costs": the dashboard learns what a normal day costs and tells you when today gets much more expensive. Nothing to set up. Your own daily limit is optional. It only warns, it stops nothing
- "Report a problem" under "Settings": you tick what may be included, see exactly what goes out, and the form on GitHub opens already filled in. What becomes public stands right above the buttons
- Jobs show where they come from if the text says so (`Origin: …`), and bold text is shown bold
- A note if your projects say something is waiting for you, but there is no request
- "Copy" on every message of the head of IT
- A live demo on the website: the real dashboard with invented data, right in the browser

### Changed
- Messages in Telegram are short and easy to read: the important points at the top in bold, the whole request or command folded in below. Questions you answered in the dashboard disappear silently
- The head of IT structures longer messages with short titles. Long paragraphs are shown sentence by sentence
- Setup asks only for the AI provider and the model, no longer for everything else in Hermes. It says clearly that the team needs a provider, asks again if you skipped it in Hermes and ends calmly if you have none yet
- Setup shows the whole company at night, seen from above like in the dashboard. The offices light up one after the other, and when everything is ready, it gets light
- "View" at the top right is now called "Settings" and sorted by topic
- "Warning" in red only for real warnings, no longer for words inside a command

### Fixed
- Results that arrive late are still passed on correctly after a second restart
- A closed browser window no longer leaves a long error in the log
- On a phone all pages and the settings can be reached again. Before, they stuck out of the screen on the right

## [1.1.2] - 2026-12-28

Please update soon. In some cases a request was shown to you incomplete.

### Security
- "Whole request" now shows every line of a request. Points in bold, such as a risk, sentences without a heading and text blocks were missing. In Telegram they were always there
- If any line of a request changes while you are reading it, your approval no longer counts and you see the new text first. Before, changes in the missing lines went unnoticed

### Fixed
- A request also shows up when the team adds something after "waiting for approval" in its heading, for example "Plan version 2"

### Changed
- "Better not approve yet" now shows the next steps in order. "Open the job" stands out, "Reject" and "Approve anyway" step back
- A job can say that it comes after the approval: put `When: after the approval` on a line of its own. The request then shows the right order instead of a warning
- "Allowed without asking" shows since when a command is allowed
- "Stop approvals in Telegram" needs two clicks, so one wrong click no longer switches it off
- Everything the dashboard writes to the Head of IT by itself now starts with "Not an approval, not a decision"
- After the first start, only results that are finished from then on are passed on

## [1.1.1] - 2026-12-27

Please update soon. Thanks to @W4-NERF for finding and closing the gaps.

### Security
- The check that decides whether a risky command only reads is stricter. Several ways of writing a command that changes something no longer pass as read-only. This matters if you let the dashboard answer read-only checks for an hour: such commands now come to you again
- A command for PowerShell is now read exactly the way the shell hands it over, also when quotation marks stand in the middle of a word
- On Linux and macOS only your own account can read the file with your sign-in data
- Second check: if the dashboard thinks a PowerShell command only reads, the PowerShell on your computer now has to agree. It only takes the command apart and runs nothing. If the two disagree, or PowerShell does not answer, the question comes to you
- "For one hour, don't ask again" is off unless you switch it on, under "View", "Allowed without asking"
- If Hermes is missing, the installer gets it from the address Nous Research names in its own guide

## [1.1.0] - 2026-12-27

### Added
- Update with one click: the dashboard tells you when there is a new version, shows what is new, backs everything up, updates and restarts. If the new version does not start, the old one comes back by itself
- After an update, agents that still have the instructions they came with get the new ones. Instructions you changed yourself stay as they are
- Under "View": your version, look for a new one, and a switch for the daily look at GitHub

### Fixed
- Installer: if the internet is not ready yet, it waits and tries again. If the AI provider does not answer, it says why right away

## [1.0.0] - 2026-12-27

First public version.

### Added
- Team of eight agents with fixed duties and permissions
- Decide on requests and risky commands, in the dashboard and in Telegram
- Explains risky commands in plain language and checks itself whether they only read
- Pages for devices, AI and costs, projects and timeline
- Add, test, pause and remove your own devices, name and address are enough, router found automatically
- Installer that sets up everything, from Hermes to the shortcut, and asks only what you have to decide. While it works you see the offices light up one by one
- The team remembers: your decisions and a notebook per employee, checked before anyone asks you again
- Login with password, optional second factor, recovery codes
- Encrypted access from your phone in your own network
- 3D company with grounds, IT department and your own office
- List of the commands Hermes allowed by itself, with program and length, never with credentials
- Requests that have been overtaken or are not finished say so and stop reminding you
- Guide for Claude as an optional technical partner who prepares jobs in the inbox
- Program that creates the team, with a preview and a way back
- Update program with backup and a way back
- Get-to-know talk with the head of IT during setup
- Weekly report as PDF, 30 achievements in the observatory, radio
- English and German, switchable at any time
- Rename every employee
- A garden that grows with finished projects and achievements

### Known limits
- Windows only
- The team has exactly eight fixed roles
- At most 200 devices, one checked service each

<!-- Template for new versions. Leave out empty sections. Write every line so that a user understands it without background knowledge.

## [X.Y.Z] - YYYY-MM-DD

### Before you update
Only if the user has to do something. In German: ### Vor dem Update

### Added
### Changed
### Fixed
### Security
### Removed
-->

[Unreleased]: ../../compare/v1.3.1...HEAD
[1.3.1]: ../../releases/tag/v1.3.1
[1.3.0]: ../../releases/tag/v1.3.0
[1.2.0]: ../../releases/tag/v1.2.0
[1.1.2]: ../../releases/tag/v1.1.2
[1.1.1]: ../../releases/tag/v1.1.1
[1.1.0]: ../../releases/tag/v1.1.0
[1.0.0]: ../../releases/tag/v1.0.0
