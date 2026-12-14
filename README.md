# FahadBA — Portfolio with Admin Backend

![Python](https://img.shields.io/badge/Python-3-stdlib-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Dependencies](https://img.shields.io/badge/Dependencies-none-brightgreen) ![Self-hosted](https://img.shields.io/badge/Self--hosted-yes-orange)

A personal portfolio page with a full admin backend — no frameworks, no build step, no dependencies. One Python file serves the page, the JSON API, and the control panel.

## Features

- **Editorial design** — Swiss-style layout, marquee, hover-inverting project cards
- **Full CMS** — edit everything from the control panel: name, description, meta fields, links, marquee, footer
- **CRUD sections** — projects (business + technical descriptions), certificates, experience, skills, education, with reordering
- **Secure admin** — first-run account creation, PBKDF2 password hashing, HttpOnly session cookie
- **Zero dependencies** — Python 3 standard library only, data in a single JSON file

## Run

```bash
python3 backend.py   # serves on 127.0.0.1:8101
```

- Portfolio page: `/new`
- Control panel: `/` on the control host (e.g. `control.example.com`)
- Public data API: `/api/data`

Put it behind your reverse proxy / tunnel of choice and route the control subdomain to the same port.

## Files

| File | Purpose |
|---|---|
| `backend.py` | Server, API, and admin UI |
| `fahadba-new.html` | Portfolio page (renders from the API) |
| `data.json` | Content store (created on first run, git-ignored) |
| `admin-config.json` | Admin credentials hash (git-ignored) |

## License

MIT — see [LICENSE](LICENSE).
