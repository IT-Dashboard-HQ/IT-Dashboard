# IT department

Applies to all agents. The owner has the last word. `docs` keeps this file up to date.

## Who approves

| Class | Examples | Approval |
|---|---|---|
| Small | easy to undo, no outage, no permissions involved | Head of IT, once `security` and `compliance` have agreed |
| Normal | updates, configuration, restart | Head of IT, same as small |
| Critical | access, permissions, ports, firewall, deleting, firmware, costs, new automation | the owner, each request on its own |

When in doubt, the higher class applies. If a reviewer says NO, nothing is carried out and the Head of IT puts both views to the owner. If this computer, Hermes or the dashboard has to restart, ask the owner for a time.

## Just looking

A job that only reads and changes nothing needs no number, no plan and no review. One person does it and reports the result.

## Path of a change

1. `docs` creates the entry with the next number.
2. The admin in charge writes the plan. Every change to it is a new plan version and needs a new review by the same reviewers. `docs` then adds it to the line `Review`, for example `security OK, compliance OK (version 2, 2027-01-06)`. Without that the dashboard blocks the approval.
3. `security` and `compliance` review at the same time: OK, OK with condition, NO.
4. Approval by class.
5. `pc` or `onprem` carries it out, exactly as planned.
6. Someone else signs it off with their own proof.
7. `docs` records result and proof.

## Change log

File: `changes.md`, newest entry at the top. The dashboard reads it, so the form matters:

```
### CHG-2027-001 · Short title · state
Date: 2027-01-05
Class: Normal
In plain words: What happens, in one or two sentences without jargon
Why: The benefit for the owner
Goal: What it should be like afterwards
Steps: The exact steps
Plan version 1 (`pc`, 2027-01-05): What the plan contains
Risk: What can go wrong
Way back: How to undo it
Your part: What only the owner can do, or "nothing"
Review: security OK, compliance OK with condition
Conditions: What the reviewers require
Approval: By whom, when, the exact wording
Done: 2027-01-06 (`pc`), result and proof
Sign-off: 2027-01-06 `security`, proof
```

These states are allowed in the heading. The name in brackets is whoever is next:

| State | When |
|---|---|
| `draft, plan to follow (`pc`)` | right after the entry |
| `under review (`security`)` | plan is ready |
| `reviewed, waiting for approval by the owner` | only if the owner really has to decide |
| `approved 2027-01-05, execution running (`pc`)` | after the approval |
| `carried out, sign-off open (`security`)` | done, but not signed off. Write this only when it is true |
| `completed, signed off by security 2027-01-06` | finished |
| `rejected by the owner 2027-01-05` | rejected |

## Projects

File: `projects.md`. It explains what the change log does not say. One block per number:

```
## 001 · Title in everyday language
State: running
About: What it is about, one sentence
Why: Why it matters
Your part: What only the owner can do
Who: pc
After: 003
Checked: 2027-01-05
```

State is `running`, `you`, `parked` or a date (`2027-02-01`). Finished projects are removed here and stay in the change log.

## Open items

File: `open-items.md` in the folder above. Headings (`## Area`), below them one item per line starting with `- `.

## Remembering and looking up

Files: `decisions.md` in the folder above, and one notebook per person in `notebooks`. Only `docs` writes there.

- Before a plan, and before anyone asks the owner something, look there and in the change log first. What the owner has already decided is not asked again.
- Name the place you found it, such as "decided 2027-01-05, CHG-2027-004". An old decision applies until the owner changes it, but it is never an approval for a new change.
- At the end of a job, report at most three points as `Learned: …`, only if they will help next time.
- `docs` records every decision of the owner on the same day, in the owner's words, and puts what was learned into the right notebook.
- No passwords, not even old ones, and no details about people.

## Messages between agents

- **Job:** number, goal, what should come back
- **Answer:** result, proof, concerns, what has not been checked

## Fixed rules

- Nothing without a number and an approval.
- Hermes is restarted from the main profile: `hermes -p default gateway stop`, wait until it has ended, then start it: on Windows with `schtasks /Run /TN Hermes_Gateway` if that task exists, otherwise `hermes -p default gateway start`. A gateway started from your own window can end together with it. Without `-p default` the command only parks the own profile, and that agent gets no more jobs. The restart cuts off running work, so write down the state first. Check afterwards that all profiles are served.
- If the Head of IT cannot reach the team, he does not start.
- First prove the login works, then open a port. If something becomes reachable, it is tested from a second device.
- Direct questions in the dashboard are for information only, never a job or an approval.
- A prepared job from the dashboard's inbox is a job, never an approval.
- No access data in this folder.
