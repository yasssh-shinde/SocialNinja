# SocialNinja

Marketing website + working web app for planning, writing, scoring and scheduling social media posts, with AI from Hugging Face.

```
SocialNinja/
├── app/                 Node server (no dependencies) + the web app
│   ├── server.js        API, auth, JSON database, scheduler, static hosting
│   ├── public/          The app (served at /app/)
│   ├── test/            End-to-end tests (npm test)
│   ├── .env.example     Copy to .env and add your Hugging Face token
│   └── data/            Created at runtime: db.json + AI images (gitignored)
├── website/             Marketing site (served at /)
│   ├── robots.txt, sitemap.xml, 404.html
│   └── dashboard.html   Static demo dashboard (sample data)
├── build/               One-off Python scripts that generated website/ (see note below)
├── socialninja-website.html            Original single-page site (source for build/)
└── socialninja-90-day-marketing-plan.html
```

## Run it

Needs Node 20.12 or newer.

```bash
cd app
cp .env.example .env      # then put your token in HF_TOKEN
npm start                 # http://localhost:3000  (website)  and  /app/  (the app)
npm run dev               # same, restarts on file changes
npm test                  # end-to-end tests (no token needed, uses a temp data folder)
npm run check             # syntax check of all JavaScript
```

Get a token at https://huggingface.co/settings/tokens (Fine-grained, with "Make calls to Inference Providers"). Without one, everything works except the AI buttons, which explain what is missing.

## How the pieces connect

- `/`: the marketing website. Its **Log in** and **Start free** forms call the real API and send people to `/app/`. The contact form saves messages in `data/db.json` (`contacts`).
- If the website is opened as plain files or hosted without the server, those forms fall back to the old demo behaviour (the sample `dashboard.html`), and the contact form opens the visitor's email app.
- `/app/`: the web app (dashboard, create post, calendar, AI month planner, inbox with mood detection, assistant chat, brands, settings).
- `/api/*`: JSON API. `/api/health` is a health check for hosting.

## Settings (`app/.env`)

| Name | Default | What it does |
| --- | --- | --- |
| `HF_TOKEN` | (empty) | Hugging Face token; turns AI on |
| `PORT` | `3000` | Port to listen on |
| `HF_CHAT_MODEL`, `HF_IMAGE_MODEL`, `HF_SENTIMENT_MODEL` | see `.env.example` | Swap AI models |
| `DATA_DIR` | `data` | Where the database and images are stored |
| `SITE_DIR` | `../website` | Folder served at `/` (if missing, `/` redirects to `/app/`) |
| `TRUST_PROXY` | off | Set `1` behind a reverse proxy (uses `X-Forwarded-For` / `-Proto`) |
| `COOKIE_SECURE` | off | Set `1` when served over HTTPS |

## Going live checklist

- Serve over HTTPS and set `COOKIE_SECURE=1` (and `TRUST_PROXY=1` behind nginx, Caddy or a load balancer).
- Back up `app/data/` regularly. It is a single JSON file, which is fine for one server and a modest number of users; move to a real database before scaling out.
- The website's canonical URLs and sitemap assume the domain **https://socialninja.app**. Change it in every page's `<link rel="canonical">` / `og:url`, in `sitemap.xml` and in `robots.txt` if the domain differs.
- Not built yet: password-reset emails (the forgot-password page is still a demo), Google/Facebook sign-in buttons (demo), auto-publishing to social networks (posts become "Ready to publish" at their time and you post them yourself), and an `og:image` for link previews.

## Note on `build/`

The scripts in `build/` generated `website/` once from `socialninja-website.html`. Several of them append CSS to `website/css/site.css`, and later fixes were made straight in `website/`, so **do not re-run them**: edit the files in `website/` directly.
