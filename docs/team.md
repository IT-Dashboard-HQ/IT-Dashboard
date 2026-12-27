# Team and approvals

[Deutsch](de/team.md)

## Who does what?

| In the office | Role | Looks after | May change things |
|---|---|---|---|
| Leo | Head of IT | hands out work, reports to you | no |
| Piper | PC | your computer | yes, only there |
| Owen | On-prem | servers and devices at home | yes, only there |
| Noah | Network | Wi-Fi, reachability | no, plans and measures |
| Sam | Security | checks every change for weaknesses | no |
| Connie | Compliance | rules, privacy, backups | no |
| Chloe | Cloud | external services, domains, costs | no |
| Daisy | Documentation | log and numbers | only the documentation |

You can rename everyone: **IT department**, click someone, **Rename**. Only the display changes, roles and permissions stay the same.

Whoever reviews does not carry out. Whoever carries out does not sign off.

## The path of a change

`Number` → `Plan` → `Security review` → `Compliance review` → `Approval` → `Execution` → `Sign-off`

In the office you see this as a folder carried from desk to desk. Click the folder to see where it is.

## Who approves?

| Class | Examples | Approval |
|---|---|---|
| Small | easy to undo, no outage | head of IT, if both reviewers agree |
| Normal | updates, configuration, restart | head of IT, if both reviewers agree |
| **Critical** | access, permissions, firewall, deleting, costs | **always you** |

If in doubt, the higher class applies. If a reviewer says no, nothing is carried out.

## Two kinds of questions for you

- **Request:** a planned change. It waits until you have time. You see what happens, what can go wrong and how to undo it.
- **Risky command:** An agent is in the middle of its work and Hermes stops it. Without your answer the command does not run. You have 30 minutes, in Telegram 10. After that you can have it asked again with one click.

**For a risky command, look at the color.** The dashboard reads the command and the script itself:

| Color | Meaning |
|---|---|
| Green | Only reads. You can always allow exactly this command, or allow reading for an hour if you switched that on |
| Yellow | The dashboard cannot tell for sure. **If in doubt, reject it** |
| Red | Can change or delete something. Comes to you every time |

The dashboard counts only commands it explicitly knows as reading. Anything unfamiliar, and anything that looks like credentials, is yellow. For PowerShell commands, the PowerShell on your computer has to agree. Such a check can still be wrong, so look at the command as well. The hour applies to one employee and only to commands that change nothing and create no files.

## What the permissions really block

Hermes enforces these limits itself, whatever an agent is told:

- **Head of IT:** no terminal, no files, no browser
- **Security, Compliance, Cloud:** no terminal, files read-only
- **Documentation:** writes only text files in the folder `knowledge`
- **Network:** files read-only. It has a terminal for measuring. That it changes nothing there is an instruction, not a lock
- **PC and On-prem:** may change things. Hermes asks you before risky commands

**With Hermes 1.0.8 or older**, file tools cannot be limited by folder yet. Security, Compliance, Cloud and Network then work without file tools, and Documentation keeps to its folder by instruction only. `Create team.cmd` tells you if this applies.

## What the team remembers

- **Decisions:** What you have decided is kept in `knowledge/decisions.md`. The team looks there before asking you, so you don't answer the same question twice.
- **Notebooks:** Every employee has one in `knowledge/it-department/notebooks`, with peculiarities of your devices and what has helped.
- Both are plain text. You can read, correct or delete them at any time. No passwords belong there.

## Good jobs

| Instead of | Better |
|---|---|
| "Improve the Wi-Fi" | "The Wi-Fi drops in the bedroom in the evening. Find out why and suggest two solutions." |
| "Clean up the PC" | "Show me what takes up the most space. Don't delete anything yet." |

Say whether the team should only look or also change something.

## Can I make the team bigger?

In 1.0 there are exactly these eight roles. Roles you don't need simply get no work and then cost nothing.
