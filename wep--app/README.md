# SocialNinja web app

Plan, write, score and schedule social media posts with Google Gemini (free tier), connected to the SocialNinja website.

## Start it (nothing to set up)

**Windows:** double-click `start.bat`. **Mac/Linux:** run `./start.sh`.

The first start takes about a minute (it installs what it needs, once). Then your browser opens:

| Address | What it is |
| --- | --- |
| http://localhost:8000/ | The SocialNinja website (from `../website`) |
| http://localhost:8000/app/ | The web app |

- **Sign up or log in on the website** and you land in the app, already logged in. The website header then shows **Open app** instead of Log in.
- **Website contact form** messages are saved in the database. See them with `python manage.py contacts`.
- **AI:** in the app open **Settings**, paste a free Gemini key (from Google AI Studio, 1 minute) and save. No config files.
- The only thing needed on the computer is Python 3.10+ (python.org). Node is only needed if you change the React code.

### The database

You don't install or run a database server. The app keeps everything in one SQLite file, `data/socialninja.db`, and looks after it:

- Tables for users, brands, posts, AI jobs and website contact messages, with relations enforced (deleting a brand keeps its posts; deleting a user removes their data).
- Safe for many users at once (WAL mode), with versioned schema changes that apply themselves on start-up (`schema_migrations` table).
- A copy is saved to `data/backups/` every day; the last 14 days are kept. `python manage.py backup` makes one now.
- `python manage.py stats` / `users` / `contacts` show what's inside.

Back up the `data/` folder if you move computers. The key that keeps people logged in is created once and stored in the database itself, so there is nothing else to keep.

## Put it online with the website (Vercel)

The `../deploy` folder you already host on Vercel now carries the app too:

| Address on your Vercel site | What it is |
| --- | --- |
| `/` | The 90-day plan (unchanged) |
| `/website/` | The website, with working sign-up, log-in and contact form |
| `/app/` | The web app |
| `/api/...` | The Flask API, run by Vercel as a Python function (from `deploy/api/index.py`) |

Deploy `deploy/` exactly as before. After changing the app, run `python sync_deploy.py` to copy it into `deploy/` again.

**Keep accounts with one click:** Vercel wipes a function's disk at any time, so in the Vercel dashboard open your project → **Storage** → **Create database** (Neon Postgres, free) → connect it, then redeploy. The app finds the database address by itself (`DATABASE_URL` or `POSTGRES_URL`) and creates its tables. Until then the app works but shows a "Test mode" note, because accounts can disappear.

On Vercel there are no background workers, so each AI request runs inside the request (up to 60 seconds, one quick retry). Due posts become "Ready to post" whenever the posts or dashboard are opened.

## Sign in with Google

The **Google** buttons on the website's log-in and sign-up pages, and **Continue with Google** in the app, open Google's account chooser. SocialNinja then receives the person's **name, email and profile photo** (nothing else) and logs them in, creates their account, or links Google to an existing account with the same verified email. The server checks with Google that every sign-in was issued to your app.

Google only allows this with your own free **Client ID**. One-time, about 5 minutes:

1. Open https://console.cloud.google.com/apis/credentials (sign in with the Google account that should own it; create a project if asked).
2. **OAuth consent screen**: app name "SocialNinja", your support email, audience **External**, then publish it (**In production**) so anyone can sign in.
3. **Credentials → Create credentials → OAuth client ID → Web application.**
4. Under **Authorised JavaScript origins** add `http://localhost:8000` and your Vercel address (e.g. `https://your-site.vercel.app`). No redirect URIs are needed.
5. Copy the **Client ID** (ends in `.apps.googleusercontent.com`). No client secret is used.
6. Put it in:
   - **Local:** a file `wep--app/.env` with the line `GOOGLE_CLIENT_ID=...`, then restart `start.bat`.
   - **Vercel:** Project → Settings → Environment Variables → `GOOGLE_CLIENT_ID`, then redeploy.

Until a Client ID is set, the Google button says "Google sign-in is not switched on for this site yet" (and on a copy of the website with no server, it keeps the old demo behaviour). Accounts made with Google have no password; the email log-in form tells them to use the Google button.

### Background jobs without Redis

With no `REDIS_URL` set, AI requests run on a built-in background queue inside the server (same retries as Celery), and a built-in scheduler does Celery beat's work: due posts become "Ready to post", old jobs are cleaned, the database is backed up. With `REDIS_URL` set (Docker, Heroku), Celery workers and Redis take over, and nothing else changes.

## How it fits together

```
 Browser (React)
     │  REST /api/*  (JWT login)
     ▼
 api  (Flask, gunicorn) ──── PostgreSQL: users, brands, posts, jobs
     │  1. saves a Job row (queued)
     │  2. puts its id on the queue
     ▼
 Redis (Celery broker)
     ▼
 worker (Celery) ──── 3. calls the AI service ───► ai (Flask) ───► Gemini API
     │  4. writes the result into the Job row (done / failed), retries quota errors with back-off
 beat (Celery beat): every minute moves due "scheduled" posts to "ready"; cleans old jobs

 The browser polls GET /api/jobs/<id> until the job is done, and shows Queued → AI writing → Done.
 Every service writes JSON logs to stdout, and to Papertrail / Coralogix when their keys are set.
 One X-Request-ID follows a request from the API through the worker to the AI service.
```

| Folder | What it is |
| --- | --- |
| `frontend/` | React app: login, dashboard, create post (AI captions, hashtags, score), posts calendar, AI month planner, brands |
| `backend/` | Flask API (`wsgi.py`) and Celery worker and beat (`worker.py`); both use the same models |
| `ai-service/` | Internal Flask microservice that turns requests into Gemini prompts and returns clean JSON |
| `Dockerfile` | Builds the React app and the backend into one image (web, worker and beat use it) |
| `docker-compose.yml` | The whole stack locally: api, worker, beat, ai, redis, postgres |
| `heroku.yml` | Heroku deploy for the main app |

## Run it with Docker (Postgres + Redis + separate services)

The image includes the website, so Docker builds from the SocialNinja folder (one level up); `docker-compose.yml` already does this.

```bash
cp .env.example .env         # optional: a GEMINI_API_KEY here switches AI on for every user
docker compose up --build    # open http://localhost:5000
```

## Run it as separate services (development)

Needs Python 3.12+, Node 20+ and Redis. On Windows, run Redis with Docker (`docker run -p 6379:6379 redis:7-alpine`) or Memurai.

```bash
python -m venv .venv && .venv/Scripts/activate           # macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements-dev.txt -r ai-service/requirements.txt

# 4 terminals (each needs the .env values; on Windows add --pool=solo to the worker)
cd ai-service && python app.py                            # AI service on :5001
cd backend && python wsgi.py                              # API on :5000
cd backend && celery -A worker.celery worker -B --loglevel=INFO
cd frontend && npm install && npm run dev                 # UI on :5173 (forwards /api to :5000)
```

No Redis at all? Set `CELERY_EAGER=1` and skip the worker: AI jobs then run inside the API process. That is for local tries only.

## Tests

```bash
cd backend && python -m pytest       # 31 tests: auth, Google sign-in, brands, posts, AI jobs, retries, rate limits, website routes,
                                     # settings, contact form, built-in and in-request queues, database upkeep
cd ai-service && python -m pytest    # 10 tests: Gemini request shape and error handling (Gemini is mocked)
cd frontend && npm run build
```

## Deploy to Heroku

Not needed for local use or Vercel, and not tested yet. The Docker image now builds from the SocialNinja folder (it includes the website), so deploy from there.

Two Heroku apps: the main app (UI + API + worker) and the AI service. Nothing is free on Heroku: count on 2 Eco/Basic dynos for the main app, 1 for the AI service, plus Postgres and Redis add-ons.

```bash
# main app
heroku create socialninja-app --stack container
heroku config:set APP_ENV=production SECRET_KEY=$(openssl rand -hex 32) AI_SERVICE_TOKEN=<long random> \
  AI_SERVICE_URL=https://socialninja-ai.herokuapp.com CORS_ORIGINS=https://socialninja-app.herokuapp.com -a socialninja-app
git push heroku main                         # heroku.yml builds the image and adds Postgres + Redis
heroku ps:scale web=1 worker=1 -a socialninja-app

# AI service
heroku create socialninja-ai
heroku config:set APP_ENV=production GEMINI_API_KEY=<key> AI_SERVICE_TOKEN=<same value> -a socialninja-ai
cd ai-service && heroku container:push web -a socialninja-ai && heroku container:release web -a socialninja-ai
```

`heroku.yml` runs Celery beat inside the single worker (`-B`). If you scale to more than one worker dyno, remove `-B` and add a separate `beat` process, or due posts get processed twice.

## Logging

| Where | How to turn it on |
| --- | --- |
| stdout (JSON, one line per event) | Always on. `heroku logs --tail`, `docker compose logs -f` |
| Papertrail | `PAPERTRAIL_HOST` + `PAPERTRAIL_PORT` (syslog over UDP). On Heroku you can instead add the Papertrail add-on, which reads stdout. |
| Coralogix | `CORALOGIX_PRIVATE_KEY`, `CORALOGIX_DOMAIN` (your account's region, e.g. `eu2.coralogix.com`), `CORALOGIX_APP`. Logs are sent in batches every 2 seconds from a background thread. |

Each line carries `service` (api / worker / ai-service), and where known `request_id`, `user_id`, `job_id`, `kind`, `status` and `ms`, so you can follow one AI request across all three services.

## API

All routes are under `/api`. Send `Authorization: Bearer <token>` except for health, config, signup and login.

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Database and queue status (503 if one is down) |
| POST | `/auth/signup`, `/auth/login` | Returns `{token, user}` |
| POST | `/auth/google` | `{accessToken}` from Google's popup; returns `{token, user, isNew}` |
| GET | `/auth/me` | Current user (`aiReady` says if AI can run) |
| GET, PUT | `/settings` | Name and the user's own Gemini key (never sent back, only its last 4 characters) |
| POST | `/contact` | Website contact form (no login) |
| GET, POST, PUT, DELETE | `/brands`, `/brands/<id>` | Brand voice: name, industry, audience, tone, location |
| GET, POST, PUT, DELETE | `/posts`, `/posts/<id>` | Posts; `status` is draft, scheduled, ready or published |
| GET | `/stats` | Counts and average score |
| POST | `/ai/captions`, `/ai/hashtags`, `/ai/score`, `/ai/plan` | Starts a background job, answers `202` with the job |
| GET | `/jobs/<id>`, `/jobs` | Job status and result |

## Limits and what is not built yet

- Posts are not published to social networks automatically: at their time they become **Ready to post**, and the user copies them and marks them published. Real auto-posting needs each network's API approval.
- The Gemini free tier has low per-minute limits. Quota errors are retried 3 times (5 s, 10 s, 20 s), then the job fails with a clear message.
- The default model is `gemini-2.5-flash`; change it with `GEMINI_MODEL` if Google retires it.
- No password reset emails yet: the website's forgot-password page is still a demo.
- Gemini keys are stored as plain text in the database (never shown in the app or the API). Fine on your own computer; encrypt them before hosting for many customers.
