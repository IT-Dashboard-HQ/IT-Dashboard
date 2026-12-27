# Building the user interface

    npm install
    node bauen.mjs

This creates `dashboard.js` (English) and `dashboard.de.js` (German). The texts in the code are English. German comes from `../languages/de.json`:

- `texte`: English text → German text. `{}` stands for an inserted value and must appear equally often and in the same order.
- `dateien`: exceptions for a single file.
- `bezeichner`: names of steps and log fields that are used as keys.

A text that is missing in `de.json` stays English. Comments and names in the code are German.
