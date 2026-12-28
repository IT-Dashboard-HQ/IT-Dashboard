# Claude as your technical partner (optional)

The dashboard works without it. This page is for you if you want someone **outside** the team who writes jobs for you, explains requests and checks results.

Your team runs in Hermes. Claude runs in its own app and sees only the folders you connect. The two meet in the **inbox**: Claude leaves a job there as a text file, you read it in the dashboard, and **only your click sends it**.

![A prepared job in the inbox](images/inbox.jpg)

## Set it up

1. Install the **Claude desktop app** and sign in. The website alone is not enough, because it cannot reach the folders on your computer.
2. Start a new conversation, choose **Add folder** and connect these two:
   - `%LOCALAPPDATA%\hermes\it-dashboard\inbox` (the inbox)
   - `%LOCALAPPDATA%\hermes\knowledge\it-department` (the change log and the notes of your team)
3. Send the text below as your first message.

**Connect only these two.** The folder above them also holds your login. Claude never needs that.

## The first message

> You are my technical partner. My IT team runs in Hermes and is led by the head of IT. You never give orders to the team yourself.
>
> When something has to be done, write a job for the head of IT as a text file (`.txt`, UTF-8, at most 4,000 characters) into the folder `inbox`. The file name is the subject. If the job is about an existing request, put its number into the file name, for example `New package for 052.txt`.
>
> A job says what should happen, why, and how to tell that it worked. The first line says where it comes from, for example `Origin: chat with Claude, 2027-01-05`. It never contains an approval, a password, a code or a key. I approve only in the dashboard.
>
> In the folder `it-department` please only read. `changes.md` is the change log.

✅ **It worked if** you ask for a small test job and it appears in the dashboard under **Your decisions**.

## When a request is overtaken

Sometimes a request is waiting for you while something newer is already on its way. The dashboard then marks it **Better not approve yet** and stops reminding you. That happens when

- a job with the number of the request is in your inbox and you have not sent it yet
- you sent such a job and the team has not updated the request since
- the way back is still open in the request

The window shows the next steps in order, for example: send the newer job first, then wait. The request comes back by itself when it is ready. If you are sure, you can still choose **Approve anyway**.

**One case is different:** if the request was changed after its review, or if the dashboard cannot compare that any more, there is no "Approve anyway". Click **Ask for a new review**. Once the new review is in the change log, you can approve.

The first two need the number in the file name or at the beginning of the text. The third works without an assistant.

**If a job comes after the approval,** the assistant should say so on a line of its own: `When: after the approval`. The request then shows the order instead of the warning: decide first, then send the job.

## Good to know

- **Who wrote a job?** Any program on your computer can put a file into the inbox. The dashboard cannot check the sender, so read the whole text before you send it. A line `Origin: …` at the top is shown to you, but it is only what the text claims.
- **Other assistants** work too, as long as they can write a text file into that folder.
- **Privacy:** What Claude reads in the connected folders is sent to its provider, Anthropic. The change log can contain names and addresses from your home.
- **Cost:** Claude has its own plan and limits, separate from the provider of your team.
