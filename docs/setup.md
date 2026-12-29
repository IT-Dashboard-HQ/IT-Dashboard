# Setup, step by step

[Deutsch](de/einrichtung.md)

Allow about 30 minutes. You need no prior knowledge. Each step ends with how to tell that it worked.

**Contents:** [1 Install](#1-install) · [2 Login](#2-create-your-login) · [3 First talk](#3-the-first-talk) · [4 Devices](#4-add-your-devices) · [5 First job](#5-your-first-job) · [6 Phone](#6-connect-your-phone-optional) · [7 Telegram](#7-approvals-in-telegram-optional) · [8 Claude](#8-claude-as-your-technical-partner-optional)

## 1. Install

1. On GitHub, open **Releases** on the right and download the file `it-dashboard-….zip`, not "Source code". Leave it in **Downloads**.
2. Open the ZIP file and double-click **`Install.cmd`**. You don't have to unpack or copy anything.
3. Answer the questions. Enter always means yes.

| Question | When it appears |
|---|---|
| Language | the first time |
| Install Hermes Agent? | only if it is missing. The dashboard needs this free program, it comes from its maker |
| Connect an AI provider? | only if none is connected yet. The team cannot work without one, setup continues once it answers |
| Start now? | always. You see beforehand what will happen |

The rest runs by itself: check and copy the files, start the Hermes service, create the team, start the dashboard, put a shortcut on the desktop.

- **Windows warns about an unknown program?** Click "More info", then "Run anyway". The program is not signed.
- **Your main Hermes agent becomes the head of IT.** It then works without terminal, files and browser, because the team does that. Its files are backed up first. Agents you already have stay as they are.
- **Something went wrong?** Run `Install.cmd` again. It continues where it stopped.
- **Costs:** Set a **monthly spending limit** with your AI provider. Eight agents use more than a single chat.
- **Windows asks about the firewall?** Allow **private networks** only.
- **Bookmark** `http://localhost:8790`, not `127.0.0.1`.
- **Changed your mind?** Run `"Create team.cmd" --undo` in the folder `it-dashboard` in a command prompt. Your main agent is then as before.

✅ **It worked if** the browser opens and shows "Set up your login".

## 2. Create your login

1. Choose a password with at least ten characters.
2. Decide whether signing in also needs a code:
   - **With code (recommended):** Scan the picture with Microsoft or Google Authenticator and enter the code.
   - **Without code:** Click "Continue without code". The password is then enough, for approvals too. You can change this at any time.
3. With a code you get ten **recovery codes**. Print them or keep them in your password manager. They are shown only once.

✅ **It worked if** you see the office.

## 3. The first talk

On first start a bar appears: **Leo would like to get to know you**. Click **Start**. He asks five short questions, such as what the team should look after, which devices matter to you and what it must never touch. You can skip any of them.

Then he shows you a summary. **Nothing is saved until you confirm it.** You can repeat the talk at any time: write "Let's do the first talk again".

✅ **It worked if** the summary is right and you have confirmed it.

## 4. Add your devices

Internet, router and your computer are already there. The router is found automatically. Add everything else under **Devices**, **Add device**:

![Add device](images/add-device.jpg)

1. Enter name and address.
2. Click **Test connection**.
3. Click **Add**.

Don't know the address? Here is how to find it: [Devices](devices.md#finding-the-address)

✅ **It worked if** the device shows a green "running".

## 5. Your first job

Open **My office** and give the head of IT something harmless:

> Get an overview of my computer and my devices. Change nothing. Tell me the three most important things you notice.

Watch them under **IT department**. **Timeline** lists every step.

✅ **It worked if** you get a report with three points. **You are done.** The rest is optional.

## 6. Connect your phone (optional)

On the computer: **Settings**, **Password and login**, **Connect phone**. You will find a picture to scan and instructions for Android and iPhone. The browser warns you the first time, which is normal.

**Compare the fingerprint** before you install the certificate. The phone must be in the same Wi-Fi.

✅ **It worked if** the page opens on the phone without a warning.

## 7. Approvals in Telegram (optional)

1. In the Hermes app: **Messaging**, **Telegram**, "Create with QR".
2. Open a command prompt, run `hermes plugins enable telegram-decisions` and restart Hermes. The plugin came with the download.
3. On the computer: **Settings**, **Password and login**, **Approvals in Telegram**, **Set up**. Scan the picture. Your app gets a new entry for approvals.
4. Try it with a test request: reject it, and send a wrong code on purpose first.
5. Switch on **Risky commands in Telegram** only after that.

Secure your Telegram account too: turn on two-step verification and the passcode lock.

✅ **It worked if** the wrong code is refused and the right one accepted.

## 8. Claude as your technical partner (optional)

Someone outside the team who writes jobs for you and explains requests: [Claude as your technical partner](assistant.md)

---

Stuck? [Help](help.md)
