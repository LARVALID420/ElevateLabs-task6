# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Single-file Flask portfolio site. All routes, data, and logic live in `app.py` — there is no blueprint/package structure. Personal info, skills, and projects are hardcoded in the `personal_info` dict at the top of `app.py` and passed into Jinja2 templates as `info`. That content is sourced from Kishan's resume (`../Kishan_J_Resume_DEShaw.docx`, one level above this repo) — keep them in sync if either changes.

## Run

```bash
venv\Scripts\activate   # venv/ already exists at repo root
python app.py
```

There is no `flask run` entrypoint — always run via `python app.py`. Debug mode is controlled by the `FLASK_DEBUG` env var (defaults to on). `SECRET_KEY` is optional (falls back to a random key generated at startup, so sessions/flash messages won't survive a restart unless it's set explicitly).

## Behavior notes

- `/about` and `/projects` redirect to `#about` / `#projects` on the home page — there are no separate templates for them.
- Contact form submissions are validated server-side (required fields + email regex), CSRF-protected via Flask-WTF, and appended as JSON lines to `messages.jsonl` at the repo root (gitignored, created on first submission).
- `index.html`'s project cards read `project.title` / `project.description` — match these field names if you add projects to `personal_info["projects"]` in `app.py`.

## Branches

`main` has the dark-editorial gold theme (Playfair Display + DM Sans). There is also a
`Terminal` branch on the `origin` remote with a full retro CRT phosphor-green terminal
redesign (different `personal_info` shape, different templates/CSS/JS) — it was rejected
by the user and never merged. Don't pull styling or data-model ideas from it into `main`
without being asked; treat it as an archived alternative, not work-in-progress.

## Testing / linting

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

`tests/test_app.py` covers the routes and the contact form's validation/persistence. CI (`.github/workflows/ci.yml`) runs both on push/PR.
