# Security

## Reporting a vulnerability

Please do **not** open a public issue. On GitHub, use the "Security" tab, then "Report a vulnerability". Describe what happens, how to reproduce it and which version you run. Never include real passwords, codes or keys. German is fine too.

Only the latest version is supported.

## What is protected

- **On the computer itself** the dashboard is available at `http://localhost:8790`, only after login.
- **In your own network** only encrypted, with its own certificate.
- **From the internet** not at all. Please do not set up port forwarding for it.
- After five wrong attempts a device is locked, first for five minutes, then longer each time.
- The dashboard answers questions by itself only if you allowed it. Then two independent checks have to agree that a command only reads.
- Password and recovery codes are stored only as hashes.
- From version 1.2.0 updates are signed. A dashboard refuses a file without our signature, even if it comes from this project's release page.
- If a request changes after its review, it cannot be approved until it has been reviewed again.

## What is not protected

- Malware on your computer or phone
- Someone in your network who knows your password, if you switched off the second factor
- Mistakes made by the AI. Read requests before you approve them
- The color of a risky command is a careful estimate, not a guarantee
- The first installation. The signature protects updates, so download only from the release page of this project

## Never share these files

`login.json`, `approval-code.json`, `approval-token`, `request-history.json`, `certificate/key.pem`, and `.env` and `auth.json` from Hermes.
