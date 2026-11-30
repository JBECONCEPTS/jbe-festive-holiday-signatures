# JBE Concepts email signatures

Festive (and standard) Outlook signatures for every person in `staff.json`, with a front page where staff find their name and copy their signature. Works in new and classic Outlook.

## Publish
1. Upload this folder to a GitHub repo (keep the folder structure).
2. Settings → Pages → Deploy from a branch → `main` / `/docs`.
3. Live at `https://<username>.github.io/<repo>/`. Share that link. Staff search their name, click **Get Signature**, click **Copy Signature**, paste into Outlook (instructions for new and classic Outlook are on the page).

## Add or edit people
Edit `staff.json`, commit. The GitHub Action rebuilds `docs/` automatically.

```json
{"name": "Jane Doe", "title": "Sales Manager", "email": "jane@jbeconcepts.com", "mobile": "+27 82 000 0000"}
```
`mobile` is optional. With a mobile: row 1 = mobile + email, row 2 = office line + info@. Without: row 1 = office line, row 2 = email + info@.

## Festive dates
Edit `config.json` → `festive.dates` and `festive.greeting`, commit.

## Build locally
`python3 build.py` (Python 3, no packages needed).

## Files
`staff.json` people · `config.json` shared details and festive dates · `template.html` + `core.html` layout · `assets/` images · `docs/` built site (do not edit by hand).
